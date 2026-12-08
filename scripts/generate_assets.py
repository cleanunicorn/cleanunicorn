#!/usr/bin/env python3
"""Generate the SVG display type used by the GitHub profile README.

GitHub strips CSS and web fonts from a README, so the masthead and the section
markers, the investing index and the link tiles are drawn here and saved as
outlines, each in a light and a dark variant. Body text stays markdown.

    pip install -r scripts/requirements.txt
    python3 scripts/generate_assets.py

Set in Inter Display Bold (fonts/InterDisplay-Bold.otf, SIL Open Font License,
see fonts/OFL.txt).
"""

from __future__ import annotations

from dataclasses import dataclass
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
WHITE = "#FFFFFF"


@dataclass(frozen=True)
class Theme:
    name: str
    ink: str
    rule: str  # hairlines between rows


THEMES = [Theme("light", "#111111", "#D0D7DE"), Theme("dark", "#F0F6FC", "#30363D")]

SECTIONS = ["Building", "Recent", "Security", "Investing", "Elsewhere"]
STATEMENT = ["Builds local-first", "AI tools. Invests in", "decentralized AI."]
THESES = [
    "Verifiable compute",
    "ZK proofs for model authentication",
    "Proof-of-inference markets",
    "Agentic payment infra",
    "Local LLM inference",
]
LINKS = {"x": "X", "twitch": "Twitch", "edenblock": "Eden Block", "blog": "Blog"}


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


def frame(x: float, y: float, size: float, weight: float, stroke: str) -> str:
    """A square drawn as an outline that stays inside its own bounds."""
    inset, side = weight / 2, size - weight
    return (
        f'<rect x="{x + inset:g}" y="{y + inset:g}" width="{side:g}" height="{side:g}" '
        f'fill="none" stroke="{stroke}" stroke-width="{weight:g}"/>'
    )


def render_masthead(bold: Face, ink: str) -> str:
    body = [rect(0, 0, WIDTH, 10, ink)]

    # Three primitives head the right-hand column: circle, quarter disc, square.
    body += [
        circle(845, 103, 55, RED),
        path("M935 158V48A110 110 0 0 1 1045 158Z", ink),
        rect(1080, 48, 110, 110, ink),
    ]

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


def thesis_mark(index: int, x: float, y: float, theme: Theme) -> list[str]:
    """One 56-unit pictogram per investing thesis, built from squares, circles and bars."""
    ink = theme.ink
    if index == 0:  # verifiable compute: a grid with one cell checked
        cells = [(0, 0, ink), (31, 0, ink), (0, 31, ink), (31, 31, RED)]
        return [rect(x + dx, y + dy, 25, 25, fill) for dx, dy, fill in cells]
    if index == 1:  # zero-knowledge proofs: half the disc is withheld
        ring = f'<circle cx="{x + 28:g}" cy="{y + 28:g}" r="25" fill="none" stroke="{ink}" stroke-width="6"/>'
        return [ring, path(f"M{x + 28:g} {y:g}A28 28 0 0 0 {x + 28:g} {y + 56:g}Z", ink)]
    if index == 2:  # markets: rising bars
        bars = [(0, 20, ink), (21, 38, ink), (42, 56, RED)]
        return [rect(x + dx, y + 56 - h, 14, h, fill) for dx, h, fill in bars]
    if index == 3:  # payments: value moving between two parties
        return [rect(x + 12, y + 25, 32, 6, ink), circle(x + 12, y + 28, 12, ink), circle(x + 44, y + 28, 12, RED)]
    return [frame(x, y, 56, 6, ink), circle(x + 28, y + 28, 10, RED)]  # local inference: the model stays in the box


def render_investing(bold: Face, theme: Theme) -> str:
    """The investing theses as an index: pictogram, statement, hairline."""
    row = 108
    body: list[str] = []
    for i, thesis in enumerate(THESES):
        top = i * row
        body += thesis_mark(i, 0, top + 26, theme)
        d, _ = bold.outline(thesis, 96, top + 72, 50, -0.02)
        body += [path(d, theme.ink), rect(0, top + row - 2, WIDTH, 2, theme.rule)]
    return svg(len(THESES) * row, "Investing in: " + ", ".join(THESES), body)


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
    for theme in THEMES:
        files[f"masthead-{theme.name}.svg"] = render_masthead(bold, theme.ink)
        files[f"investing-{theme.name}.svg"] = render_investing(bold, theme)
        for number, name in enumerate(SECTIONS, start=1):
            files[f"{number:02d}-{name.lower()}-{theme.name}.svg"] = render_section(bold, number, name, theme.ink)
    for filename, content in files.items():
        target = output_dir / filename
        target.write_text(content, encoding="utf-8")
        written.append(target)
    return written


if __name__ == "__main__":
    for p in generate_all():
        print(p.relative_to(ROOT))
