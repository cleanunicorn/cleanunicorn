#!/usr/bin/env python3
"""Generate Swiss-editorial dark and light SVG visuals for the GitHub profile README."""

from __future__ import annotations

from dataclasses import dataclass
from html import escape as xml_escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

SANS_FONT = "'Helvetica Neue', Helvetica, -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif"
MONO_FONT = "'SFMono-Regular', ui-monospace, Consolas, 'Liberation Mono', Menlo, monospace"


@dataclass(frozen=True)
class Theme:
    name: str
    canvas: str
    surface: str
    ink: str
    secondary: str
    muted: str
    rule: str
    rule_subtle: str
    accent: str


DARK = Theme(
    name="dark",
    canvas="#0d1117",
    surface="#161b22",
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
    surface="#f6f8fa",
    ink="#111111",
    secondary="#24292f",
    muted="#57606a",
    rule="#d0d7de",
    rule_subtle="#eaeef2",
    accent="#e04810",
)

SECTIONS = [
    ("section-building", "01", "WHAT I'M BUILDING", "AGENTS & LOCAL INFERENCE"),
    ("section-recent", "02", "RECENTLY ACTIVE", "PUBLIC REPOSITORIES"),
    ("section-security", "03", "FROM THE SECURITY DAYS", "ETHEREUM · DEF CON"),
    ("section-investing", "04", "WHAT I'M INVESTING IN", "DECENTRALIZED AI"),
]

THESIS_PILLARS = [
    ("01", "Verifiable", "Compute"),
    ("02", "ZK Proofs", "Model Auth"),
    ("03", "Proof of", "Inference"),
    ("04", "Agentic", "Payments"),
    ("05", "Local LLM", "Inference"),
]


def render_hero(theme: Theme) -> str:
    top_rule_color = theme.rule if theme.name == "dark" else theme.ink
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="226" viewBox="0 0 860 226" role="img" aria-label="Daniel Luca — Local-first AI tools and decentralized AI">
  <defs>
    <clipPath id="art-clip-{theme.name}">
      <rect x="536" y="42" width="322" height="176"/>
    </clipPath>
  </defs>

  <!-- Native GitHub canvas -->
  <rect x="0" y="0" width="860" height="226" fill="{theme.canvas}"/>

  <!-- Top architectural rule + warm orange registration bar -->
  <rect x="2" y="2" width="856" height="1.5" fill="{top_rule_color}"/>
  <rect x="2" y="1" width="52" height="3.5" fill="{theme.accent}"/>

  <!-- Metadata strip -->
  <rect x="2" y="20" width="7" height="7" fill="{theme.accent}"/>
  <text x="17" y="27" font-family="{MONO_FONT}" font-size="10.5" font-weight="600" letter-spacing="1.8" fill="{theme.muted}">CLEANUNICORN</text>
  <text x="556" y="27" font-family="{MONO_FONT}" font-size="10.5" font-weight="500" letter-spacing="1.2" fill="{theme.muted}">EDEN BLOCK</text>
  <text x="856" y="27" text-anchor="end" font-family="{MONO_FONT}" font-size="10.5" font-weight="500" letter-spacing="1.2" fill="{theme.muted}">EST. 2017</text>

  <!-- Primary horizontal & vertical Swiss grid rules -->
  <line x1="2" y1="42" x2="858" y2="42" stroke="{theme.rule}" stroke-width="1"/>
  <line x1="536" y1="42" x2="536" y2="218" stroke="{theme.rule}" stroke-width="1"/>

  <!-- Left column: Typographic masthead -->
  <text x="2" y="114" font-family="{SANS_FONT}" font-size="56" font-weight="700" letter-spacing="-2" fill="{theme.ink}">Daniel Luca</text>
  <text x="4" y="146" font-family="{SANS_FONT}" font-size="16" font-weight="500" fill="{theme.secondary}">Local-first AI tools &amp; decentralized AI.</text>
  <text x="4" y="168" font-family="{SANS_FONT}" font-size="13" font-weight="400" fill="{theme.muted}">Tech Partner at Eden Block · Technical diligence for deep-tech</text>

  <!-- Left bottom architectural metadata strip -->
  <line x1="2" y1="186" x2="516" y2="186" stroke="{theme.rule_subtle}" stroke-width="1"/>
  <text x="4" y="205" font-family="{MONO_FONT}" font-size="10" font-weight="700" letter-spacing="1.4" fill="{theme.accent}">STACK</text>
  <text x="52" y="205" font-family="{MONO_FONT}" font-size="10.5" fill="{theme.secondary}">Python · Go · TypeScript</text>
  <text x="266" y="205" font-family="{MONO_FONT}" font-size="10" font-weight="700" letter-spacing="1.4" fill="{theme.accent}">ROOTS</text>
  <text x="314" y="205" font-family="{MONO_FONT}" font-size="10.5" fill="{theme.secondary}">Ethereum Security (2017)</text>

  <!-- Right column: Swiss geometric poster composition -->
  <g clip-path="url(#art-clip-{theme.name})">
    <!-- Subtle modular background panel -->
    <rect x="537" y="43" width="321" height="174" fill="{theme.surface}" opacity="0.55"/>

    <!-- Swiss grid subdivisions -->
    <line x1="644" y1="42" x2="644" y2="218" stroke="{theme.rule_subtle}" stroke-width="1"/>
    <line x1="751" y1="42" x2="751" y2="218" stroke="{theme.rule_subtle}" stroke-width="1"/>
    <line x1="536" y1="130" x2="858" y2="130" stroke="{theme.rule_subtle}" stroke-width="1"/>

    <!-- Concentric Müller-Brockmann arcs anchored at bottom-right -->
    <circle cx="858" cy="218" r="246" fill="none" stroke="{theme.rule}" stroke-width="1"/>
    <circle cx="858" cy="218" r="196" fill="none" stroke="{theme.rule}" stroke-width="1"/>
    <circle cx="858" cy="218" r="146" fill="none" stroke="{theme.ink}" stroke-width="1.2" opacity="0.35"/>
    <circle cx="858" cy="218" r="96" fill="none" stroke="{theme.accent}" stroke-width="1.5" opacity="0.85"/>

    <!-- Solid geometric accent forms -->
    <circle cx="751" cy="130" r="28" fill="{theme.accent}"/>
    <circle cx="751" cy="130" r="10" fill="{theme.canvas}"/>
    <rect x="556" y="62" width="68" height="8" fill="{theme.ink}"/>
    <rect x="556" y="76" width="44" height="4" fill="{theme.muted}" opacity="0.7"/>
    <rect x="556" y="86" width="26" height="4" fill="{theme.accent}"/>

    <!-- Geometric coordinate block bottom-left of art panel -->
    <rect x="556" y="148" width="10" height="10" fill="none" stroke="{theme.ink}" stroke-width="1.2"/>
    <rect x="572" y="148" width="10" height="10" fill="{theme.accent}"/>
    <rect x="588" y="148" width="10" height="10" fill="none" stroke="{theme.rule}" stroke-width="1.2"/>

    <text x="556" y="182" font-family="{MONO_FONT}" font-size="9" font-weight="600" letter-spacing="1.6" fill="{theme.muted}">LOCAL-FIRST</text>
    <text x="556" y="197" font-family="{MONO_FONT}" font-size="9" font-weight="600" letter-spacing="1.6" fill="{theme.muted}">VERIFIABLE AI</text>
  </g>

  <!-- Bottom rule -->
  <line x1="2" y1="218" x2="858" y2="218" stroke="{theme.rule}" stroke-width="1"/>
</svg>
"""


def render_section_header(theme: Theme, index: str, title: str, subtitle: str) -> str:
    safe_title = xml_escape(title)
    safe_subtitle = xml_escape(subtitle)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="38" viewBox="0 0 860 38" role="img" aria-label="{index} {safe_title}">
  <rect x="0" y="0" width="860" height="38" fill="{theme.canvas}"/>
  <rect x="2" y="11" width="6" height="6" fill="{theme.accent}"/>
  <text x="16" y="18" font-family="{MONO_FONT}" font-size="11.5" font-weight="700" letter-spacing="1.2" fill="{theme.accent}">{index}</text>
  <text x="44" y="18" font-family="{SANS_FONT}" font-size="13.5" font-weight="700" letter-spacing="1.4" fill="{theme.ink}">{safe_title}</text>
  <text x="856" y="18" text-anchor="end" font-family="{MONO_FONT}" font-size="10" font-weight="500" letter-spacing="1.4" fill="{theme.muted}">{safe_subtitle}</text>
  <line x1="2" y1="30" x2="858" y2="30" stroke="{theme.rule}" stroke-width="1"/>
  <rect x="2" y="29" width="32" height="2" fill="{theme.accent}"/>
</svg>
"""


def _pillar_glyph(idx: int, x: int, y: int, theme: Theme) -> str:
    if idx == 0:
        return (
            f'  <rect x="{x}" y="{y}" width="14" height="14" fill="none" stroke="{theme.ink}" stroke-width="1.2"/>\n'
            f'  <rect x="{x + 4}" y="{y + 4}" width="6" height="6" fill="{theme.accent}"/>'
        )
    if idx == 1:
        return (
            f'  <circle cx="{x + 7}" cy="{y + 7}" r="7" fill="none" stroke="{theme.ink}" stroke-width="1.2"/>\n'
            f'  <circle cx="{x + 7}" cy="{y + 7}" r="2.8" fill="{theme.accent}"/>'
        )
    if idx == 2:
        return (
            f'  <rect x="{x}" y="{y + 8}" width="3.5" height="6" fill="{theme.muted}"/>\n'
            f'  <rect x="{x + 5.2}" y="{y + 4}" width="3.5" height="10" fill="{theme.ink}"/>\n'
            f'  <rect x="{x + 10.4}" y="{y}" width="3.5" height="14" fill="{theme.accent}"/>'
        )
    if idx == 3:
        return (
            f'  <circle cx="{x + 5}" cy="{y + 7}" r="5.5" fill="none" stroke="{theme.ink}" stroke-width="1.2"/>\n'
            f'  <circle cx="{x + 10}" cy="{y + 7}" r="5.5" fill="none" stroke="{theme.accent}" stroke-width="1.2"/>'
        )
    return (
        f'  <polygon points="{x + 7},{y} {x + 14},{y + 14} {x},{y + 14}" fill="none" stroke="{theme.ink}" stroke-width="1.2"/>\n'
        f'  <circle cx="{x + 7}" cy="{y + 10}" r="2" fill="{theme.accent}"/>'
    )


def render_thesis(theme: Theme) -> str:
    col_w = 856 / len(THESIS_PILLARS)
    cells: list[str] = []
    for idx, (num, line1, line2) in enumerate(THESIS_PILLARS):
        x0 = 2 + idx * col_w
        pad_x = x0 + 16
        if idx > 0:
            cells.append(
                f'  <line x1="{x0:.1f}" y1="12" x2="{x0:.1f}" y2="96" stroke="{theme.rule}" stroke-width="1"/>'
            )
        cells.append(
            f'  <text x="{pad_x:.1f}" y="30" font-family="{MONO_FONT}" font-size="10" font-weight="700" '
            f'letter-spacing="1.4" fill="{theme.accent}">{num}</text>'
        )
        cells.append(_pillar_glyph(idx, int(x0 + col_w - 30), 19, theme))
        cells.append(
            f'  <text x="{pad_x:.1f}" y="64" font-family="{SANS_FONT}" font-size="15" font-weight="700" '
            f'fill="{theme.ink}">{line1}</text>'
        )
        cells.append(
            f'  <text x="{pad_x:.1f}" y="84" font-family="{SANS_FONT}" font-size="13" font-weight="400" '
            f'fill="{theme.muted}">{line2}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="108" viewBox="0 0 860 108" role="img" aria-label="Investing thesis: Verifiable compute, ZK proofs for model authentication, proof-of-inference markets, agentic payment infra, and local LLM inference">
  <rect x="0" y="0" width="860" height="108" fill="{theme.canvas}"/>
  <rect x="2" y="8" width="856" height="92" fill="{theme.surface}" opacity="0.55"/>
  <line x1="2" y1="8" x2="858" y2="8" stroke="{theme.rule}" stroke-width="1"/>
  <line x1="2" y1="100" x2="858" y2="100" stroke="{theme.rule}" stroke-width="1"/>
{chr(10).join(cells)}
</svg>
"""


def render_divider(theme: Theme) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="12" viewBox="0 0 860 12" role="presentation" aria-hidden="true">
  <line x1="2" y1="6" x2="858" y2="6" stroke="{theme.rule}" stroke-width="1"/>
  <rect x="2" y="5" width="28" height="2" fill="{theme.accent}"/>
  <rect x="852" y="3" width="6" height="6" fill="{theme.accent}"/>
</svg>
"""


def generate_all(output_dir: Path = ASSETS_DIR) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs: list[tuple[Path, str]] = []
    for theme in (DARK, LIGHT):
        outputs.append((output_dir / f"hero-{theme.name}.svg", render_hero(theme)))
        outputs.append((output_dir / f"thesis-{theme.name}.svg", render_thesis(theme)))
        outputs.append((output_dir / f"divider-{theme.name}.svg", render_divider(theme)))
        for slug, index, title, subtitle in SECTIONS:
            outputs.append(
                (
                    output_dir / f"{slug}-{theme.name}.svg",
                    render_section_header(theme, index, title, subtitle),
                )
            )

    written: list[Path] = []
    for path, content in outputs:
        path.write_text(content, encoding="utf-8")
        written.append(path)
    return written


if __name__ == "__main__":
    for p in generate_all():
        print(f"wrote {p.relative_to(ROOT)}")
