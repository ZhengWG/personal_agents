import re
import sys
import tempfile
import unittest
from email import policy
from email.parser import BytesParser
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from send_mail import build_message


class SendMailTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.report = self.directory / "2026-11-29.md"
        self.env = {"MAIL_FROM": "from@example.org", "MAIL_TO": "to@example.org"}

    def test_diagram_caption_and_svg_attachment(self):
        self.report.write_text(
            "# 📋 日报\n\n⚡ 今日 TL;DR\n1) **共享状态** 改善可用性\n\n"
            "🔬 技术深读\n● [原方案](https://example.org/spec)\n"
            "  ↳ ![采样节点 < 训练节点](./2026-11-29-01.svg)\n\n"
            "## 📎 其他动态\n📊 采集说明\n",
            encoding="utf-8",
        )
        svg = b'<svg xmlns="http://www.w3.org/2000/svg"></svg>'
        (self.directory / "2026-11-29-01.svg").write_bytes(svg)

        message = build_message(self.report, self.env)
        plain = message.get_body(preferencelist=("plain",)).get_content()
        html = message.get_body(preferencelist=("html",)).get_content()
        [attachment] = list(message.iter_attachments())

        self.assertEqual(message["Subject"], "📋 日报")
        self.assertIn("采样节点 < 训练节点（SVG 附件 2026-11-29-01.svg）", plain)
        self.assertNotIn("![", plain)
        self.assertIn("<strong>共享状态</strong>", html)
        self.assertIn("原方案</a><br/>", html)
        self.assertIn("采样节点 &lt; 训练节点", html)
        for heading in ("⚡ 今日 TL;DR", "🔬 技术深读", "📎 其他动态", "📊 采集说明"):
            self.assertIn(f"{heading}</h2>", html)
        self.assertEqual(attachment.get_filename(), "2026-11-29-01.svg")
        self.assertEqual(attachment.get_content_type(), "image/svg+xml")
        self.assertEqual(attachment.get_payload(decode=True), svg)

    def test_diagram_attachments_are_unique_and_confined(self):
        self.report.write_text(
            "📋 日报\n🔬 技术深读\n● 方案\n"
            "  ↳ ![缺图的流程说明](./2026-11-29-00.svg)\n"
            "  ↳ ![当前架构](./2026-11-29-01.svg)\n"
            "  ↳ ![当前流程](./2026-11-29-01.svg)\n"
            "  ↳ ![昨日架构](./2026-11-28-01.svg)\n"
            "  ↳ ![上层架构](../2026-11-29-01.svg)\n"
            "  ↳ ![链接架构](./2026-11-29-02.svg)\n",
            encoding="utf-8",
        )
        svg = self.directory / "2026-11-29-01.svg"
        svg.write_text("<svg/>", encoding="utf-8")
        svg.with_name("2026-11-28-01.svg").write_text("<svg/>", encoding="utf-8")
        svg.with_name("2026-11-29-02.svg").symlink_to(svg)

        message = build_message(self.report, self.env)
        attachments = [part.get_filename() for part in message.iter_attachments()]
        self.assertEqual(attachments, ["2026-11-29-01.svg"])
        self.assertIn("缺图的流程说明", message.get_body(preferencelist=("plain",)).get_content())

    def test_focused_report_formats_deep_dives_and_embeds_a_preview(self):
        self.report.write_text(
            "# 📋 AI Infra 日报 — 2026-11-29\n\n## ⚡ 今日要点\n1) **共享状态** 改善可用性\n\n"
            "## 🔬 技术深读\n● **快速恢复** — 恢复从新位置开始。 [原方案](https://example.org/spec)\n"
            "  ↳ ![采样节点等待训练节点](./2026-11-29-01.svg)\n"
            "  ↳ **恢复机制** 从 `position` 重启，只读取 [max(0, L-W+1), h) 内的 KV。 "
            "[读取边界](https://example.org/limits)\n\n## 📎 其他动态\n● 端侧消息\n",
            encoding="utf-8",
        )
        svg = b'<svg xmlns="http://www.w3.org/2000/svg"></svg>'
        (self.directory / "2026-11-29-01.svg").write_bytes(svg)
        png = b"\x89PNG\r\n\x1a\nexample"
        with mock.patch("send_mail.diagram_png", return_value=png) as make_preview:
            message = build_message(self.report, self.env)
        make_preview.assert_called_once_with(svg)

        [preview] = [part for part in message.walk() if part.get_content_type() == "image/png"]
        self.assertEqual(preview.get_content_disposition(), "inline")
        self.assertEqual(preview.get_payload(decode=True), png)
        html = message.get_body(preferencelist=("html",)).get_content()
        self.assertIn(f'src="cid:{preview["Content-ID"][1:-1]}"', html)
        self.assertRegex(html, r"<h3[^>]*>快速恢复</h3>")
        self.assertIn("恢复机制", html)
        self.assertIn("采样节点等待训练节点", html)
        self.assertIn('[max(0, L-W+1), h) 内的 KV。 <a href="https://example.org/limits"', html)
        for marker in ("**", "↳", "!["):
            self.assertNotIn(marker, html)
        [attachment] = list(message.iter_attachments())
        self.assertEqual(attachment.get_payload(decode=True), svg)

        with mock.patch("send_mail.diagram_png", return_value=None):
            fallback = build_message(self.report, self.env)
        fallback_html = fallback.get_body(preferencelist=("html",)).get_content()
        self.assertNotIn("cid:", fallback_html)
        self.assertIn("采样节点等待训练节点", fallback_html)
        self.assertIn("2026-11-29-01.svg", fallback_html)

    def test_focused_report_with_pdf_keeps_clickable_sources_and_inline_diagrams(self):
        self.report.write_text(
            "# AI Infra 日报\n\n"
            "## ⚡ 今日要点\n1) **模型发布** [权重页](https://example.org/model)\n\n"
            "## 🔬 技术深读\n"
            "● **缓存复用** — 复用上一轮 KV。[实现](https://example.org/cache?rev=1&view=diff)\n"
            "  ↳ ![缓存流程](./2026-11-29-01.svg)\n"
            "● **分块选择** — 根据批量选核。[基准](https://example.org/benchmark)\n"
            "  ↳ ![分块流程](./2026-11-29-02.svg)\n\n"
            "## 📎 其他动态\n● 端侧消息\n\n"
            "## 📊 采集说明\n近两日更新\n",
            encoding="utf-8",
        )
        for index in (1, 2):
            (self.directory / f"2026-11-29-{index:02}.svg").write_bytes(b"<svg/>")
        pdf = self.directory / "2026-11-29-mobile.pdf"
        pdf.write_bytes(b"%PDF-1.7\n")
        with mock.patch("send_mail.diagram_png", return_value=b"\x89PNG\r\n\x1a\nexample"):
            message = build_message(self.report, self.env, pdf_path=pdf)
        parsed = BytesParser(policy=policy.default).parsebytes(message.as_bytes(policy=policy.SMTP))
        html = parsed.get_body(preferencelist=("html",)).get_content()
        plain = parsed.get_body(preferencelist=("plain",)).get_content()

        self.assertNotIn("今日要点", html)
        sections = [html.index(text) for text in ("技术深读", "其他动态", "模型发布", "采集说明")]
        self.assertEqual(sections, sorted(sections))
        for href, label in (
            ("https://example.org/cache?rev=1&amp;view=diff", "实现"),
            ("https://example.org/benchmark", "基准"),
            ("https://example.org/model", "权重页"),
        ):
            self.assertRegex(html, rf'<a href="{re.escape(href)}"[^>]*>{label}</a>')
        self.assertIn("复用上一轮 KV。", html)
        self.assertIn("复用上一轮 KV。", plain)
        self.assertIn("缓存流程", plain)
        previews = [part for part in parsed.walk() if part.get_content_type() == "image/png"]
        self.assertEqual(len(previews), 2)
        self.assertEqual(len({part["Content-ID"] for part in previews}), 2)
        for preview in previews:
            cid = preview["Content-ID"][1:-1]
            self.assertIn(f'src="cid:{cid}"', html)
            self.assertEqual(preview.get_content_disposition(), "inline")
        [attachment] = parsed.iter_attachments()
        self.assertEqual(attachment.get_content_type(), "application/pdf")
        self.assertEqual(attachment.get_filename(), pdf.name)
        self.assertEqual(attachment.get_payload(decode=True), pdf.read_bytes())


if __name__ == "__main__":
    unittest.main()
