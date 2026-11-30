#!/usr/bin/env python3
"""量报告的阅读量 —— 给 skill 做自检，避免日报越写越长。

只算**真正要读的字**：markdown 链接只算锚文本（URL 不读）、代码/标记不算、
`● ` 之类的项目符号不算。中文按字计，英文按词计（1 词 ≈ 2.5 字的阅读耗时）。

阅读速度取 400 字/分钟（中文技术内容的常见区间是 300–500，取中位偏保守）。

Usage:
    python3 ai-infra-agent/agent.py stats ai-infra-agent/reports/2026-08-08.md
    python3 ai-infra-agent/agent.py stats <报告> --budget 20     # 超预算时退出码 1
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

CJK = re.compile(r"[㐀-鿿぀-ヿ]")
WORD = re.compile(r"[A-Za-z][A-Za-z0-9_.+#-]*")
CPM = 400  # 字/分钟
SECTION = re.compile(r"^(?:#{1,3}[ \t]*)?([📋📌⚡🔬📎📊🔧🚀🤗📄📰💬🆕⭐📈])[^\n]*", re.M)
DEEP_READ = re.compile(r"^● [^\n]*(?:\n(?!● ).*)*", re.M)
DIAGRAM_LINE = re.compile(
    r"^ {2,}↳ !\[[^\]\n]+\]\(\./([0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{2}\.svg)\)[ \t]*$", re.M,
)


def readable_text(md: str) -> str:
    md = re.sub(r"```.*?```", " ", md, flags=re.S)          # 代码块不读
    md = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md)        # 链接只留锚文本
    md = re.sub(r"<!--.*?-->", " ", md, flags=re.S)         # 注释
    md = re.sub(r"^[#>\-*●↳|]+\s*", "", md, flags=re.M)     # 行首标记
    md = re.sub(r"[*`_~|]", "", md)                          # 行内标记
    return md


def measure(md: str) -> dict:
    text = readable_text(md)
    cjk = len(CJK.findall(text))
    words = len(WORD.findall(text))
    # 英文一个词的阅读耗时约等于 2.5 个汉字
    effective = cjk + words * 2.5
    return {
        "cjk": cjk, "words": words, "effective": int(effective),
        "minutes": round(effective / CPM, 1),
        "bullets": len(re.findall(r"^●\s", md, re.M)),
        "links": len(re.findall(r"(?<!!)\[[^\]]+\]\(https?://", md)),
        # 标题两种写法都要认：`## 📌 …` 和裸 `📌 …`（骨架模板用的是后者）
        "sections": len(SECTION.findall(md)),
    }


def check_deep_read_diagrams(md: str, report: Path) -> None:
    sections = list(SECTION.finditer(md))
    for heading, next_heading in zip(sections, [*sections[1:], None]):
        if heading[1] != "🔬":
            continue
        end = next_heading.start() if next_heading else len(md)
        body = md[heading.end():end].strip()
        if not body or body == "（生成中…）":
            continue
        if not body.startswith("● "):
            raise ValueError("技术深读须用 ● 起头，再引用对应的 SVG 架构图或原理图")
        for entry in DEEP_READ.findall(body):
            filenames = DIAGRAM_LINE.findall(entry)
            if not filenames:
                raise ValueError(f"技术深读缺少 SVG 架构图或原理图：{entry.splitlines()[0][:80]}")
            for name in filenames:
                path = report.with_name(name)
                try:
                    if (name.rsplit("-", 1)[0] != report.stem or path.is_symlink()
                            or ET.parse(path).getroot().tag != "{http://www.w3.org/2000/svg}svg"):
                        raise ValueError
                except (OSError, ET.ParseError, ValueError):
                    raise ValueError(f"技术深读的 SVG 不可用：{name}（须与日报同目录、同日期）") from None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("report")
    ap.add_argument("--budget", type=float, default=None,
                    help="阅读时间预算（分钟）；超了退出码 1")
    args = ap.parse_args()

    p = Path(args.report)
    if not p.is_file():
        sys.exit(f"报告不存在: {p}")
    md = p.read_text(encoding="utf-8")
    try:
        check_deep_read_diagrams(md, p)
    except ValueError as error:
        sys.exit(str(error))
    m = measure(md)

    print(f"分类 {m['sections']} 节 ｜ 条目 {m['bullets']} 条 ｜ 链接 {m['links']} 个")
    print(f"正文 {m['cjk']} 汉字 + {m['words']} 英文词 → 折合 {m['effective']} 字")
    print(f"预计阅读时间：{m['minutes']} 分钟（按 {CPM} 字/分钟）")

    if args.budget is not None:
        if m["effective"] > args.budget * CPM:
            over = m["effective"] / CPM - args.budget
            print(f"\n⚠️ 超出预算 {over:.1f} 分钟 —— 需要砍掉约 "
                  f"{int(over * CPM)} 字（≈ {int(over * CPM / 60)} 个条目）", file=sys.stderr)
            sys.exit(1)
        print(f"✅ 在 {args.budget} 分钟预算内（余 {args.budget - m['minutes']:.1f} 分钟）")


if __name__ == "__main__":
    main()
