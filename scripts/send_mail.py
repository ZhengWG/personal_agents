#!/usr/bin/env python3
"""Send a Markdown report as an HTML email over SMTP.

Usage:
    python3 send_mail.py <path/to/report.md> [--pdf <path/to/report.pdf>]

Reads SMTP credentials from ~/.config/ai-infra-agent/mail.env:
    SMTP_HOST=smtp.gmail.com
    SMTP_PORT=465
    SMTP_USER=yourname@gmail.com
    SMTP_PASS=xxxxxxxxxxxxxxxx       # Gmail app password (16 chars, no spaces)
    MAIL_TO=recipient@example.com
    MAIL_FROM=optional-display <yourname@gmail.com>   # defaults to SMTP_USER
"""

from __future__ import annotations

import argparse
import os
import re
import smtplib
import ssl
import subprocess
import sys
import tempfile
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from html import escape
from pathlib import Path


ENV_PATH = Path.home() / ".config" / "ai-infra-agent" / "mail.env"
FOCUSED_REPORT = re.compile(r"^(?:#{1,3}[ \t]+)?⚡[ \t]+今日要点[ \t]*$", re.M)
DIAGRAM_LINE = re.compile(
    r"^ {2,}↳ !\[([^\]\n]+)\]\(\./([0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{2}\.svg)\)[ \t]*$",
    re.M,
)
FOCUSED_HEADING = re.compile(r"^(?:#{1,6}\s+)?([⚡🔬📎📊]\s+.+)$")
FOCUSED_SUBHEADING = re.compile(r"^\*\*([^*]+)\*\*\s*(?:[—–-]\s*)?")
FOCUSED_INLINE = re.compile(
    r"\[(?P<link_text>[^\[\]\n]+)\]\((?P<link>https?://[^\s)<>\"']+)\)"
    r"|\*\*(?P<strong>[^*\n]+)\*\*|`(?P<code>[^`\n]+)`"
)


def load_env(path: Path) -> dict[str, str]:
    if not path.is_file():
        sys.exit(f"MAIL FAILED: env file not found at {path}")
    env: dict[str, str] = {}
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    required = ["SMTP_USER", "SMTP_PASS", "MAIL_TO"]
    missing = [k for k in required if not env.get(k)]
    if missing:
        sys.exit(f"MAIL FAILED: missing keys {missing} in {path}")
    env.setdefault("SMTP_HOST", "smtp.gmail.com")
    env.setdefault("SMTP_PORT", "465")
    env.setdefault("MAIL_FROM", env["SMTP_USER"])
    return env


def md_to_html(md: str) -> str:
    """Convert the daily-report markdown to simple HTML (no external deps)."""
    lines = md.splitlines()
    out: list[str] = []
    in_list = False
    for line in lines:
        stripped = line.rstrip()
        if not stripped:
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append("<br/>")
            continue
        # markdown headers: "## 📌 今日速览" / "### repo（N 条）"
        # 模型写报告时用标准 markdown 标记（而不是模板里的裸 emoji 开头）是常态，
        # 渲染器必须两种都认，否则整篇标题全掉进 fallback 段落。
        m = re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if m:
            if in_list:
                out.append("</ul>")
                in_list = False
            text, level = escape_html(m.group(2)), len(m.group(1))
            if level <= 2:
                out.append(f'<h2 style="color:#0b5394;">{text}</h2>')
            elif level == 3:
                out.append(f'<h3 style="color:#3d85c6;margin-top:16px;">{text}</h3>')
            else:
                out.append(f'<h4 style="color:#555;margin-top:10px;">{text}</h4>')
            continue
        # horizontal rule
        if re.fullmatch(r"-{3,}|\*{3,}", stripped):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append('<hr style="border:none;border-top:1px solid #eee;margin:18px 0;"/>')
            continue
        # section headers: lines starting with emoji + space
        if re.match(r"^[📋🔧📄📰💬⭐⚡🚀📈📌🤗🆕🔬📎📊]", stripped):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f'<h2 style="color:#0b5394;">{escape_html(stripped)}</h2>')
            continue
        # sub-headers (repository names, no bullet)
        if re.match(r"^[A-Za-z].*\(.+\)$", stripped) and not stripped.startswith("● "):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f'<h3 style="color:#3d85c6;margin-top:16px;">{escape_html(stripped)}</h3>')
            continue
        # mini-sub-headers (分类行，如 "MoE / Expert Parallelism")
        if not stripped.startswith("● ") and not stripped.startswith("http") and "●" not in stripped and not stripped.startswith(" "):
            if re.match(r"^[A-Za-z\u4e00-\u9fff].*", stripped):
                if in_list:
                    out.append("</ul>")
                    in_list = False
                out.append(f'<h4 style="color:#555;margin-top:10px;">{escape_html(stripped)}</h4>')
                continue
        # bullet lines
        if stripped.startswith("● "):
            if not in_list:
                out.append('<ul style="margin:4px 0 4px 20px;">')
                in_list = True
            out.append(f"<li>{inline_html(stripped[2:])}</li>")
            continue
        # numbered highlights
        if re.match(r"^\d+\)", stripped):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f'<p><b>{inline_html(stripped)}</b></p>')
            continue
        # indented continuation
        if in_list and stripped.startswith("  "):
            body = out[-1].removesuffix("</li>")
            out[-1] = f'{body}<br/><span style="color:#666;">{inline_html(stripped.strip())}</span></li>'
            continue
        # fallback paragraph
        if in_list:
            out.append("</ul>")
            in_list = False
        out.append(f"<p>{inline_html(stripped)}</p>")
    if in_list:
        out.append("</ul>")
    body = "\n".join(out)
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"></head>
<body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;line-height:1.55;color:#222;max-width:820px;margin:0 auto;padding:16px;">
{body}
<hr style="margin-top:32px;border:none;border-top:1px solid #ddd;"/>
<p style="color:#999;font-size:12px;">🤖 Generated by personal-agents/daily-ai-infra · 数据来源：GitHub、arXiv、HuggingFace、Interconnects、Reddit</p>
</body></html>
"""


def escape_html(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def linkify(s: str) -> str:
    # markdown [text](url) → anchor first
    s = re.sub(
        r"\[([^\]]+)\]\((https?://[^\s)]+)\)",
        r'<a href="\2" style="color:#1155cc;">\1</a>',
        s,
    )
    # then bare urls (skip the ones already inside a just-built href="...")
    s = re.sub(
        r'(?<!href=")(https?://[^\s<>"\']+)',
        r'<a href="\1" style="color:#1155cc;">\1</a>',
        s,
    )
    return s


def inline_html(s: str) -> str:
    parts = re.split(r"(\*\*[^*\n]+\*\*)", escape_html(s))
    return "".join(f"<strong>{linkify(part[2:-2])}</strong>" if i % 2 else linkify(part)
                   for i, part in enumerate(parts))


def focused_inline(text: str) -> str:
    parts = []
    end = 0
    for token in FOCUSED_INLINE.finditer(text):
        parts.append(escape(text[end:token.start()]))
        if token["link"]:
            parts.append(f'<a href="{escape(token["link"])}" style="color:#175b8c;text-decoration:underline;">'
                         f'{focused_inline(token["link_text"])}</a>')
        elif token["strong"]:
            parts.append(f'<strong>{focused_inline(token["strong"])}</strong>')
        else:
            parts.append(f'<code style="font-size:0.92em;">{escape(token["code"])}</code>')
        end = token.end()
    parts.append(escape(text[end:]))
    return "".join(parts)


def focused_report_html(md: str, preview_sources: dict[str, str], *, pdf_attached: bool = False) -> str:
    title, *lines = md.strip().splitlines() or ["AI Infra 日报"]
    title = re.sub(r"^(?:#{1,6}\s+)?(?:📋\s+)?", "", title)
    masthead, _, edition = title.partition(" — ")
    content = [f'<h1 style="margin:0;color:#142d43;font-size:29px;line-height:1.24;">'
               f'{focused_inline(masthead)}</h1>']
    if edition:
        content.append(f'<p style="margin:5px 0 19px;color:#526576;font-size:14px;">{escape(edition)}</p>')

    # Start with the articles and keep the highlights' text and source links among the other updates.
    current: list[str] = []
    sections = [("", current)]
    highlights: list[str] = []
    for line in lines:
        if heading := FOCUSED_HEADING.fullmatch(line.strip()):
            marker, section = heading[1].split(maxsplit=1)
            if (marker, section) == ("⚡", "今日要点"):
                current = highlights
            else:
                current = []
                sections.append((section, current))
        elif line.strip():
            current.append(line)

    if highlights:
        for index, (section, section_lines) in enumerate(sections):
            if section == "其他动态":
                section_lines[:0] = highlights
                break
            if section == "采集说明":
                sections.insert(index, ("其他动态", highlights))
                break
        else:
            sections.append(("其他动态", highlights))

    for section, section_lines in sections:
        if section:
            content.append(f'<h2 style="margin:28px 0 15px;padding-top:10px;border-top:1px solid #cbdbe4;'
                           f'color:#195075;font-size:17px;line-height:1.4;">{escape(section)}</h2>')
        for line in section_lines:
            if diagram := DIAGRAM_LINE.fullmatch(line):
                alt, filename = diagram.groups()
                source = preview_sources.get(filename, "")
                if source.startswith(("cid:", "data:image/")):
                    content.append(f'<img src="{escape(source)}" alt="{escape(alt)}" width="100%" '
                                   'style="display:block;width:100%;max-width:100%;height:auto;'
                                   'box-sizing:border-box;border:1px solid #d8e3ec;background:#fff;">')
                elif filename in preview_sources:
                    alt += "（原图见 PDF 附件）" if pdf_attached else f"（SVG 附件 {filename}）"
                content.append(f'<p style="margin:6px 0 21px;font-size:14px;color:#526576;">{escape(alt)}</p>')
                continue

            text = line.strip()
            if section == "技术深读" and text.startswith(("● ", "↳ ")):
                is_topic = text.startswith("● ")
                if headline := FOCUSED_SUBHEADING.match(text[2:]):
                    tag = "h3" if is_topic else "h4"
                    size = "23px" if is_topic else "17px"
                    top = "28px" if is_topic else "18px"
                    content.append(f'<{tag} style="margin:{top} 0 6px;color:#142d43;font-size:{size};'
                                   f'line-height:1.38;">{focused_inline(headline[1])}</{tag}>')
                    text = text[2 + headline.end():]
            text = re.sub(r"^(?:● |↳ |\d+\)\s+)", "", text)
            if text:
                style = ("margin:0 0 15px;font-size:14px;color:#526576;" if section == "采集说明"
                         else "margin:0 0 15px;")
                content.append(f'<p style="{style}">{focused_inline(text)}</p>')

    if pdf_attached:
        content.append('<p style="margin:21px 0 0;color:#526576;font-size:14px;">随信附 PDF，可放大查看矢量原图。</p>')

    body = "\n".join(content)
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;background:#edf2f6;color:#222f3c;">
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="width:100%;table-layout:fixed;background:#edf2f6;">
<tr><td align="center" style="padding:10px 6px 22px;">
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="width:100%;max-width:620px;table-layout:fixed;background:#ffffff;border-top:4px solid #20627a;">
<tr><td style="padding:18px;text-align:left;font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei',sans-serif;font-size:17px;line-height:1.68;word-wrap:break-word;">
{body}
</td></tr></table>
</td></tr></table>
</body></html>
"""


def diagram_png(svg: bytes) -> bytes | None:
    # The macOS launcher provides sips even with a minimal PATH.
    try:
        with tempfile.TemporaryDirectory(prefix="infra-mail-diagram-") as directory:
            source = Path(directory) / "diagram.svg"
            target = source.with_suffix(".png")
            source.write_bytes(svg)
            subprocess.run(
                ["/usr/bin/sips", "-s", "format", "png", "-Z", "1280", str(source), "--out", str(target)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=10,
            )
            png = target.read_bytes()
    except (OSError, subprocess.SubprocessError):
        return None
    return png if png.startswith(b"\x89PNG\r\n\x1a\n") else None


def build_message(report_path: Path, env: dict[str, str], *, pdf_path: Path | None = None) -> EmailMessage:
    md = report_path.read_text(encoding="utf-8")
    pdf = pdf_path.read_bytes() if pdf_path is not None else None
    if pdf is not None and not pdf.startswith(b"%PDF-"):
        raise ValueError(f"Invalid PDF attachment: {pdf_path}")
    # The first non-empty line becomes the subject without Markdown heading markers.
    subject = "AI 推理优化日报"
    for line in md.splitlines():
        s = line.strip()
        if s:
            subject = re.sub(r"^#{1,6}\s+", "", s)
            break

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = env["MAIL_FROM"]
    msg["To"] = env["MAIL_TO"]
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid()
    attachments: dict[str, bytes] = {}
    for _, filename in DIAGRAM_LINE.findall(md):
        date = filename.rsplit("-", 1)[0]
        if date != report_path.stem or filename in attachments:
            continue
        path = report_path.with_name(filename)
        try:
            if not path.is_symlink() and path.is_file():
                attachments[filename] = path.read_bytes()
        except OSError:
            # Keep the report usable if a referenced sidecar disappeared.
            continue

    def caption(match: re.Match[str]) -> str:
        alt, filename = match.groups()
        attachment = ""
        if filename in attachments:
            attachment = "（原图见 PDF 附件）" if pdf is not None else f"（SVG 附件 {filename}）"
        return f"  ↳ {alt}{attachment}"

    mail_md = DIAGRAM_LINE.sub(caption, md)
    msg.set_content(mail_md)
    if FOCUSED_REPORT.search(md):
        previews = dict.fromkeys(attachments, "")
        images = []
        for filename, svg in attachments.items():
            if png := diagram_png(svg):
                content_id = make_msgid(domain="ai-infra.local")
                previews[filename] = f"cid:{content_id[1:-1]}"
                images.append((content_id, png))
        msg.add_alternative(focused_report_html(md, previews, pdf_attached=pdf is not None), subtype="html")
        html_part = msg.get_payload()[-1]
        for content_id, png in images:
            html_part.add_related(png, maintype="image", subtype="png", cid=content_id)
    else:
        msg.add_alternative(md_to_html(mail_md), subtype="html")
    if pdf_path is not None:
        msg.add_attachment(pdf, maintype="application", subtype="pdf", filename=pdf_path.name)
    else:
        for filename, data in attachments.items():
            msg.add_attachment(data, maintype="image", subtype="svg+xml", filename=filename)
    return msg


def send(report_path: Path, env: dict[str, str], *, pdf_path: Path | None = None) -> None:
    host = env["SMTP_HOST"]
    port = int(env["SMTP_PORT"])
    ctx = ssl.create_default_context()
    try:
        msg = build_message(report_path, env, pdf_path=pdf_path)
        if port == 465:
            with smtplib.SMTP_SSL(host, port, context=ctx, timeout=30) as s:
                s.login(env["SMTP_USER"], env["SMTP_PASS"])
                refused = s.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=30) as s:
                s.ehlo()
                s.starttls(context=ctx)
                s.login(env["SMTP_USER"], env["SMTP_PASS"])
                refused = s.send_message(msg)
    except Exception as e:
        sys.exit(f"MAIL FAILED: {e}")
    if refused:
        sys.exit(f"MAIL FAILED: SMTP refused {len(refused)} recipient(s)")

    print(f"MAIL SENT → {env['MAIL_TO']} (subject: {msg['Subject']})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Email a Markdown report as HTML.")
    parser.add_argument("report", type=Path)
    parser.add_argument("--pdf", type=Path, help="Attach the PDF edition of the report.")
    args = parser.parse_args()
    path = args.report.expanduser()
    if not path.is_file():
        sys.exit(f"MAIL FAILED: report not found: {path}")
    env = load_env(Path(os.environ.get("MAIL_ENV_PATH", ENV_PATH)).expanduser())
    send(path, env, pdf_path=args.pdf.expanduser() if args.pdf is not None else None)


if __name__ == "__main__":
    main()
