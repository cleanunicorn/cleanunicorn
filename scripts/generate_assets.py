#!/usr/bin/env python3
"""Generate Swiss-editorial dark and light SVG assets for the GitHub profile README."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

SANS_FONT = "'Helvetica Neue', Helvetica, -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif"
MONO_FONT = "'SFMono-Regular', ui-monospace, Consolas, 'Liberation Mono', Menlo, monospace"


@dataclass(frozen=True)
class Theme:
    name: str
    canvas: str
    ink: str
    secondary: str
    muted: str
    rule: str
    rule_subtle: str
    accent: str


DARK = Theme(
    name="dark",
    canvas="#0d1117",
    ink="#f0f6fc",
    secondary="#c9d1d9",
    muted="#8b949e",
    rule="#30363d",
    rule_subtle="#21262d",
    accent="#ff5a1f",
)

LIGHT = Theme(
    name="light",
    canvas="#ffffff",
    ink="#111111",
    secondary="#24292f",
    muted="#57606a",
    rule="#d0d7de",
    rule_subtle="#eaeef2",
    accent="#e04810",
)


def render_hero(theme: Theme) -> str:
    top_rule_color = theme.rule if theme.name == "dark" else theme.ink
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="196" viewBox="0 0 860 196" role="img" aria-label="Daniel Luca — Local-first AI tools and decentralized AI">
  <!-- Native GitHub canvas -->
  <rect x="0" y="0" width="860" height="196" fill="{theme.canvas}"/>

  <!-- Top architectural rule + warm orange registration mark -->
  <rect x="2" y="2" width="856" height="1.5" fill="{top_rule_color}"/>
  <rect x="2" y="1" width="48" height="3.5" fill="{theme.accent}"/>

  <!-- Metadata strip -->
  <rect x="2" y="20" width="7" height="7" fill="{theme.accent}"/>
  <text x="17" y="27" font-family="{MONO_FONT}" font-size="10.5" font-weight="600" letter-spacing="1.8" fill="{theme.muted}">CLEANUNICORN</text>
  <text x="576" y="27" font-family="{MONO_FONT}" font-size="10.5" font-weight="500" letter-spacing="1.2" fill="{theme.muted}">EDEN BLOCK</text>
  <text x="856" y="27" text-anchor="end" font-family="{MONO_FONT}" font-size="10.5" font-weight="500" letter-spacing="1.2" fill="{theme.muted}">EST. 2017</text>

  <!-- Primary horizontal & vertical Swiss grid rules -->
  <line x1="2" y1="42" x2="858" y2="42" stroke="{theme.rule}" stroke-width="1"/>
  <line x1="556" y1="42" x2="556" y2="190" stroke="{theme.rule}" stroke-width="1"/>

  <!-- Left 2/3: Typographic masthead -->
  <text x="2" y="116" font-family="{SANS_FONT}" font-size="54" font-weight="700" letter-spacing="-1.8" fill="{theme.ink}">Daniel Luca</text>
  <text x="4" y="148" font-family="{SANS_FONT}" font-size="16" font-weight="500" fill="{theme.secondary}">Local-first AI tools &amp; decentralized AI.</text>
  <text x="4" y="171" font-family="{SANS_FONT}" font-size="13" font-weight="400" fill="{theme.muted}">Tech Partner at Eden Block · Technical diligence &amp; sourcing for deep-tech</text>

  <!-- Right 1/3: Colophon metadata -->
  <text x="576" y="65" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="1.8" fill="{theme.accent}">FOCUS</text>
  <text x="576" y="82" font-family="{SANS_FONT}" font-size="12.5" font-weight="500" fill="{theme.ink}">Agents · Local LLMs · Verifiable AI</text>
  <line x1="576" y1="94" x2="858" y2="94" stroke="{theme.rule_subtle}" stroke-width="1"/>

  <text x="576" y="114" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="1.8" fill="{theme.accent}">STACK</text>
  <text x="576" y="131" font-family="{SANS_FONT}" font-size="12.5" font-weight="500" fill="{theme.ink}">Python · Go · TypeScript</text>
  <line x1="576" y1="143" x2="858" y2="143" stroke="{theme.rule_subtle}" stroke-width="1"/>

  <text x="576" y="163" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="1.8" fill="{theme.accent}">ROOTS</text>
  <text x="576" y="180" font-family="{SANS_FONT}" font-size="12.5" font-weight="500" fill="{theme.ink}">Ethereum Security · Since 2017</text>

  <!-- Bottom rule -->
  <line x1="2" y1="190" x2="858" y2="190" stroke="{theme.rule}" stroke-width="1"/>
</svg>
"""


def render_divider(theme: Theme) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="8" viewBox="0 0 860 8" role="presentation" aria-hidden="true">
  <line x1="0" y1="4" x2="860" y2="4" stroke="{theme.rule}" stroke-width="1"/>
  <rect x="0" y="3" width="24" height="2" fill="{theme.accent}"/>
</svg>
"""


def generate_all(output_dir: Path = ASSETS_DIR) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = [
        (output_dir / "hero-dark.svg", render_hero(DARK)),
        (output_dir / "hero-light.svg", render_hero(LIGHT)),
        (output_dir / "divider-dark.svg", render_divider(DARK)),
        (output_dir / "divider-light.svg", render_divider(LIGHT)),
    ]
    written: list[Path] = []
    for path, content in outputs:
        path.write_text(content, encoding="utf-8")
        written.append(path)
    return written


if __name__ == "__main__":
    for p in generate_all():
        print(f"wrote {p.relative_to(ROOT)}")
