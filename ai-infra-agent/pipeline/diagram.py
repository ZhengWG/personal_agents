"""Render a small report diagram from labels and directed connections."""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path
from xml.etree import ElementTree as ET

WIDTH = 600
CARD_X = 156
CARD_WIDTH = 288
CARD_HEIGHT = 66
STEP = 114
BACKGROUND = "#f1f5f9"
INK = "#15263d"
EDGE = "#2563a5"
FONT = "system-ui, PingFang SC, Noto Sans CJK SC, sans-serif"


def label(value: object, limit: int) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("diagram labels must be non-empty strings")
    normalized = " ".join(value.split())
    if len(normalized) > limit or any(unicodedata.category(c) == "Cc" for c in normalized):
        raise ValueError(f"diagram labels must fit in {limit} characters")
    return normalized


def wrapped(value: str, width: int) -> list[str]:
    lines = []
    line, used = "", 0
    for token in re.findall(r"[!-~]+|.", value):
        for start in range(0, len(token), width):
            part = token[start:start + width]
            size = sum(2 if unicodedata.east_asian_width(c) in {"F", "W"} else 1 for c in part)
            if line and used + size > width:
                lines.append(line.rstrip())
                line, used = "", 0
            if line or not part.isspace():
                line += part
                used += size
    if line.rstrip():
        lines.append(line.rstrip())
    return lines


def render(spec: dict) -> str:
    if not isinstance(spec, dict):
        raise ValueError("diagram must be a JSON object")
    title = label(spec.get("title"), 60)
    raw_nodes, raw_edges = spec.get("nodes"), spec.get("edges")
    if not isinstance(raw_nodes, list) or not 2 <= len(raw_nodes) <= 6:
        raise ValueError("diagram needs 2–6 node labels")
    nodes = [wrapped(label(node, 42), 27) for node in raw_nodes]
    if any(len(lines) > 2 for lines in nodes):
        raise ValueError("shorten node labels to fit two lines")
    if not isinstance(raw_edges, list) or not 1 <= len(raw_edges) <= 8:
        raise ValueError("diagram needs 1–8 directed edges")
    edges = {}
    for edge in raw_edges:
        if not isinstance(edge, list) or len(edge) not in (2, 3):
            raise ValueError("edges must be [source, target] or [source, target, label]")
        source, target = edge[:2]
        if not all(type(i) is int and 0 <= i < len(nodes) for i in (source, target)):
            raise ValueError("edge indices must reference nodes, starting at zero")
        if source == target or (source, target) in edges:
            raise ValueError("duplicate and self-linking edges are unsupported")
        caption_width = 26 if target == source + 1 else 15
        edges[source, target] = wrapped(label(edge[2], 24), caption_width) if len(edge) == 3 else []
        if len(edges[source, target]) > 2:
            raise ValueError("shorten edge labels to fit two lines")

    title_lines = wrapped(title, 46)
    first_top = 65 + 26 * (len(title_lines) - 1)
    height = first_top + (len(nodes) - 1) * STEP + CARD_HEIGHT + 24
    svg = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg",
                            "viewBox": f"0 0 {WIDTH} {height}",
                            "role": "img", "aria-labelledby": "diagram-title"})
    ET.SubElement(svg, "title", {"id": "diagram-title"}).text = title

    def add(tag: str, **attrs) -> ET.Element:
        return ET.SubElement(svg, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})

    def write_lines(lines: list[str], x: int, y: int, size: int,
                    color: str = INK, weight: int = 600, anchor: str = "middle", outline: bool = False) -> None:
        for i, line in enumerate(lines):
            attrs = {"stroke": BACKGROUND, "stroke_width": 5, "stroke_linejoin": "round",
                     "paint_order": "stroke"} if outline else {}
            add("text", x=x, y=y + i * (size + 4), text_anchor=anchor, font_family=FONT,
                font_size=size, font_weight=weight, fill=color, **attrs).text = line

    marker = ET.SubElement(ET.SubElement(svg, "defs"), "marker", {
        "id": "arrow", "viewBox": "0 0 10 10", "refX": "9", "refY": "5",
        "markerWidth": "7", "markerHeight": "7", "orient": "auto",
    })
    ET.SubElement(marker, "path", {"d": "M 0 0 L 10 5 L 0 10 Z", "fill": EDGE})
    add("rect", x=0, y=0, width=WIDTH, height=height, rx=16, fill=BACKGROUND)
    write_lines(title_lines, WIDTH // 2, 35, 22)

    routed = []
    for source, target in edges:
        top = first_top + source * STEP
        end = first_top + target * STEP
        if target == source + 1:
            route = f"M 300 {top + CARD_HEIGHT} V {end - 2}"
            caption = (314, top + CARD_HEIGHT + 23, "start")
        else:
            side = 1 if target > source else -1
            route_group = [pair for pair in edges if (pair[1] > pair[0]) == (side > 0)
                           and pair[1] != pair[0] + 1]
            lane = route_group.index((source, target))
            x = WIDTH // 2 + side * (CARD_WIDTH // 2)
            outer = x + side * (20 + 92 * lane // len(route_group))
            offset = 4 * lane - 2 * (len(route_group) - 1)
            y1, y2 = top + CARD_HEIGHT // 2 + offset, end + CARD_HEIGHT // 2 + offset
            route = f"M {x} {y1} H {outer} V {y2} H {x + 2 * side}"
            caption_x = min(outer + 9, WIDTH - 121) if side > 0 else max(outer - 9, 121)
            caption = (caption_x, (y1 + y2) // 2, "start" if side > 0 else "end")
        add("path", d=route, fill="none", stroke=EDGE, stroke_width=2,
            stroke_linecap="round", stroke_linejoin="round", marker_end="url(#arrow)")
        routed.append((edges[source, target], caption))

    for i, lines in enumerate(nodes):
        y = first_top + i * STEP
        add("rect", x=CARD_X, y=y, width=CARD_WIDTH, height=CARD_HEIGHT, rx=11,
            fill="#e0f2fe" if i in (0, len(nodes) - 1) else "#ffffff", stroke="#8ca8c3")
        write_lines(lines, WIDTH // 2, y + 40 - 11 * (len(lines) - 1), 18)

    for lines, (x, y, anchor) in routed:
        write_lines(lines, x, y, 14, EDGE, 500, anchor, True)
    ET.indent(svg)
    return ET.tostring(svg, encoding="unicode") + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from", dest="source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.out.suffix != ".svg":
            raise ValueError("output path must end in .svg")
        svg = render(json.loads(args.source.read_text(encoding="utf-8")))
        args.out.write_text(svg, encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Diagram failed: {error}\n")
