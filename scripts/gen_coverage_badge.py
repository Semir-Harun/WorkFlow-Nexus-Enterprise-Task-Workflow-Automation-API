import os
import math
import xml.etree.ElementTree as ET
from pathlib import Path

# Simple static SVG badge generator for coverage percentage
# Input: coverage.xml produced by pytest-cov/coverage.py
# Output: docs/coverage-badge.svg

def read_coverage_percent(xml_path: Path) -> int:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    # coverage.py schema: <coverage line-rate="0.87" ...>
    line_rate = root.attrib.get("line-rate")
    if line_rate is not None:
        pct = float(line_rate) * 100.0
    else:
        # Fallback: compute from lines-covered / lines-valid if present
        totals = root.find("totals")
        if totals is not None and totals.attrib.get("lines-valid") and totals.attrib.get("lines-covered"):
            valid = float(totals.attrib["lines-valid"])
            covered = float(totals.attrib["lines-covered"])
            pct = 0.0 if valid == 0 else (covered / valid) * 100.0
        else:
            pct = 0.0
    return int(round(pct))


def color_for(pct: int) -> str:
    if pct >= 90:
        return "#2ebc4f"  # brightgreen-ish
    if pct >= 75:
        return "#97CA00"  # green
    if pct >= 60:
        return "#dfb317"  # yellow
    if pct >= 40:
        return "#fe7d37"  # orange
    return "#e05d44"      # red


def make_svg(pct: int) -> str:
    # Very simple badge without dynamic width calc; pad text area as needed
    label = "coverage"
    value = f"{pct}%"
    # widths estimated to fit text
    label_w = 78
    value_w = 54 if pct < 100 else 64
    total_w = label_w + value_w
    value_color = color_for(pct)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="20" role="img" aria-label="{label}: {value}">
  <linearGradient id="s" x2="0" y2="100%">
    <stop offset="0" stop-color="#bbb" stop-opacity=".1"/>
    <stop offset="1" stop-opacity=".1"/>
  </linearGradient>
  <mask id="m">
    <rect width="{total_w}" height="20" rx="3" fill="#fff"/>
  </mask>
  <g mask="url(#m)">
    <rect width="{label_w}" height="20" fill="#555"/>
    <rect x="{label_w}" width="{value_w}" height="20" fill="{value_color}"/>
    <rect width="{total_w}" height="20" fill="url(#s)"/>
  </g>
  <g fill="#fff" text-anchor="middle" font-family="Verdana,DejaVu Sans,sans-serif" font-size="11">
    <text x="{label_w/2:.0f}" y="15" fill="#010101" fill-opacity=".3">{label}</text>
    <text x="{label_w/2:.0f}" y="14">{label}</text>
    <text x="{label_w + value_w/2:.0f}" y="15" fill="#010101" fill-opacity=".3">{value}</text>
    <text x="{label_w + value_w/2:.0f}" y="14">{value}</text>
  </g>
</svg>'''


def main():
    repo = Path(__file__).resolve().parents[1]
    xml_path = repo / "coverage.xml"
    out_path = repo / "docs" / "coverage-badge.svg"

    if not xml_path.exists():
        raise SystemExit("coverage.xml not found. Run tests with coverage first.")

    pct = read_coverage_percent(xml_path)
    svg = make_svg(pct)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_path} ({pct}%)")


if __name__ == "__main__":
    main()
