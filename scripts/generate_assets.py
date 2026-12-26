#!/usr/bin/env python3
"""Generate the SVG display type used by the GitHub profile README.

GitHub strips CSS and web fonts from a README, so the masthead and the section
markers are saved as outlines in light and dark variants. The link tiles work
in both themes. Body text stays in Markdown.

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

WIDTH = 1200
RED = "#E4002B"
WHITE = "#FFFFFF"

THEMES = {"light": "#111111", "dark": "#F0F6FC"}
SECTIONS = ["Building", "Background"]
LINKS = {"blog": "Blog", "x": "X", "twitch": "Twitch"}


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


def circle(cx: float, cy: float, r: float, fill: str) -> str:
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{fill}"/>'


def render_masthead(bold: Face, ink: str) -> str:
    # Fit the name and geometric marks on one line, even at phone widths.
    name, end = bold.outline("Daniel Luca", -8, 151, 148, -0.035)
    body = [
        rect(0, 0, WIDTH, 9, ink),
        path(name, ink),
        rect(end + 10, 124, 27, 27, RED),
        circle(891, 99, 52, RED),
        path("M967 151V47A104 104 0 0 1 1071 151Z", ink),
        rect(1096, 47, 104, 104, ink),
    ]
    return svg(166, "Daniel Luca", body)


def render_section(bold: Face, number: int, name: str, ink: str) -> str:
    """A section marker, cropped to its own width so it renders at one size on every screen."""
    num, _ = bold.outline(f"{number:02d}", -1.5, 52, 52, -0.02)
    label, end = bold.outline(name, 98, 52, 52, -0.02)
    return svg(64, f"{number:02d} {name}", [path(num, RED), path(label, ink)], width=round(end) + 4)


def render_link(bold: Face, label: str) -> str:
    """A link tile: a red block carrying an arrow and the destination's name in white.

    GitHub lifts a themed <picture> out of an enclosing link, so a tile is one
    image that reads on both the light and the dark page.
    """
    arrow, _ = bold.outline("↗", 14, 47, 40)
    text, end = bold.outline(label, 66, 46, 40, -0.02)
    block = round(end) + 22
    # The spare width and height are the gaps between tiles when they wrap.
    return svg(78, label, [rect(0, 0, block, 64, RED), path(arrow + text, WHITE)], width=block + 14)


def generate_all(output_dir: Path = ASSETS_DIR) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    bold = Face(FONT_PATH)
    written: list[Path] = []
    files = {f"link-{slug}.svg": render_link(bold, label) for slug, label in LINKS.items()}
    for theme, ink in THEMES.items():
        files[f"masthead-{theme}.svg"] = render_masthead(bold, ink)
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
