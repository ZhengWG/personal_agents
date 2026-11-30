import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pipeline import stats
from pipeline.diagram import render


class DiagramTests(unittest.TestCase):
    def test_renders_branch_and_treats_labels_as_text(self):
        spec = {
            "title": "缓存 <查询> & 复用",
            "nodes": ["路由", "读取 Store", "继续 prefill"],
            "edges": [[0, 1, "跨节点命中"], [1, 2], [0, 2, "本地命中"]],
        }
        xml = render(spec)
        ns = {"s": "http://www.w3.org/2000/svg"}
        svg = ET.fromstring(xml)
        self.assertEqual(svg.findtext("s:title", namespaces=ns), spec["title"])
        self.assertEqual(len(svg.findall("s:path[@marker-end='url(#arrow)']", ns)), 3)
        self.assertIn("本地命中", [node.text for node in svg.findall("s:text", ns)])
        self.assertIn("&lt;查询&gt; &amp;", xml)

    def test_rejects_an_edge_that_has_no_target(self):
        with self.assertRaisesRegex(ValueError, "edge indices"):
            render({"title": "缓存", "nodes": ["Prefill", "Decode"], "edges": [[0, 2]]})

    def test_each_deep_read_needs_its_own_svg_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "2026-11-29.md"
            svg = render({"title": "缓存", "nodes": ["Prefill", "Decode"], "edges": [[0, 1]]})
            first = "● 第一篇\n  ↳ ![状态沿网络传递](./2026-11-29-01.svg)\n"
            second = "● 第二篇\n  ↳ ![回传状态](./2026-11-29-02.svg)\n"
            heading = "## 🔬 技术深读\n\n"
            report.with_name("2026-11-29-01.svg").write_text(svg, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "缺少.*第二篇"):
                stats.check_deep_read_diagrams(heading + first + "\n● 第二篇", report)
            with self.assertRaisesRegex(ValueError, "SVG 不可用.*-02.svg"):
                stats.check_deep_read_diagrams(heading + first + second, report)
            report.with_name("2026-11-29-02.svg").write_text(svg, encoding="utf-8")
            stats.check_deep_read_diagrams(heading + first + second, report)
            stats.check_deep_read_diagrams("## ⚡ 今日要点\n1) 要点", report)
