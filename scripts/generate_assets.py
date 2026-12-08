#!/usr/bin/env python3
"""Generate the SVG display type used by the GitHub profile README.

GitHub strips CSS and web fonts from a README, so the masthead and the section
markers are drawn here and saved as outlines, each in a light and a dark
variant. Body text stays markdown.

    pip install -r scripts/requirements.txt
    python3 scripts/generate_assets.py

Set in Inter Display Bold (fonts/InterDisplay-Bold.otf, SIL Open Font License,
see fonts/OFL.txt).
"""

from __future__ import annotations

from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
FONT_PATH = ROOT / "fonts" / "InterDisplay-Bold.otf"

WIDTH = 1200  # the masthead measure; README.md shows section markers at the same scale
RED = "#E4002B"
THEMES = {"light": "#111111", "dark": "#F0F6FC"}

SECTIONS = ["Building", "Recent", "Security", "Investing", "Elsewhere"]
STATEMENT = ["Builds local-first", "AI tools. Invests in", "decentralized AI."]


class Face:
    """One font file: shapes text with HarfBuzz and returns SVG path data."""

    def __init__(self, path: Path) -> None:
        font = TTFont(path)
        self.glyphs = font.getGlyphSet()
        self.order = font.getGlyphOrder()
        self.hb_font = hb.Font(hb.Face(path.read_bytes()))
        self.upem = self.hb_font.face.upem

    def outline(self, text: str, x: float, y: float, size: float, tracking: float = 0.0) -> tuple[str, float]:
        """Return (path data, x after the last glyph) for text with its baseline at (x, y).

        tracking is in ems, added after every glyph.
        """
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf)

        scale = size / self.upem
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            origin = (x + pos.x_offset * scale, y - pos.y_offset * scale)
            self.glyphs[self.order[info.codepoint]].draw(TransformPen(pen, (scale, 0, 0, -scale, *origin)))
            x += pos.x_advance * scale + tracking * size
        return pen.getCommands(), x - tracking * size


def svg(height: int, title: str, body: list[str], width: int = WIDTH) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{title}">'
        f"<title>{title}</title>{''.join(body)}</svg>\n"
    )


def path(d: str, fill: str) -> str:
    return f'<path fill="{fill}" d="{d}"/>'


def rect(x: float, y: float, w: float, h: float, fill: str) -> str:
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"/>'


def render_masthead(bold: Face, ink: str) -> str:
    body = [rect(0, 0, WIDTH, 10, ink)]

    # The name, flush left, two lines, set tight. A red square closes it.
    first, _ = bold.outline("Daniel", -12, 206, 232, -0.035)
    last, end = bold.outline("Luca", -12, 408, 232, -0.035)
    body += [path(first + last, ink), rect(end + 14, 366, 42, 42, RED)]

    # The statement, on the right-hand column, sharing the name's last baseline.
    for i, line in enumerate(STATEMENT):
        d, end = bold.outline(line, 790, 302 + i * 53, 46, -0.015)
        if end > WIDTH:
            raise ValueError(f"{line!r} overruns the measure")
        body.append(path(d, ink))

    return svg(460, f"Daniel Luca. {' '.join(STATEMENT)}", body)


def render_section(bold: Face, number: int, name: str, ink: str) -> str:
    """A section marker, cropped to its own width so it renders at one size on every screen."""
    num, _ = bold.outline(f"{number:02d}", -2, 52, 52, -0.02)
    label, end = bold.outline(name, 98, 52, 52, -0.02)
    return svg(64, f"{number:02d} {name}", [path(num, RED), path(label, ink)], width=round(end) + 4)


def generate_all(output_dir: Path = ASSETS_DIR) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    bold = Face(FONT_PATH)
    written: list[Path] = []
    for theme, ink in THEMES.items():
        files = {f"masthead-{theme}.svg": render_masthead(bold, ink)}
        for number, name in enumerate(SECTIONS, start=1):
            files[f"{number:02d}-{name.lower()}-{theme}.svg"] = render_section(bold, number, name, ink)
        for filename, content in files.items():
            target = output_dir / filename
            target.write_text(content, encoding="utf-8")
            written.append(target)
    return written


if __name__ == "__main__":
    for p in generate_all():
        print(p.relative_to(ROOT))
