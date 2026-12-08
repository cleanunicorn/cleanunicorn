#!/usr/bin/env python3
"""Generate dark and light theme-aware SVG assets for the GitHub profile README."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

SANS_FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO_FONT = "'SFMono-Regular', ui-monospace, Consolas, 'Liberation Mono', Menlo, monospace"


@dataclass(frozen=True)
class Theme:
    name: str
    bg_start: str
    bg_end: str
    border: str
    glow_primary: str
    glow_primary_opacity: str
    glow_secondary: str
    glow_secondary_opacity: str
    dot_color: str
    dot_opacity: str
    title: str
    subtitle: str
    muted: str
    eyebrow_bg: str
    eyebrow_border: str
    eyebrow_text: str
    status_dot: str
    accent_start: str
    accent_end: str
    chip_bg: str
    chip_border: str
    chip_text: str
    edge_stroke: str
    edge_muted: str
    node_fill: str
    node_stroke: str
    node_core: str
    node_secondary: str
    ring_stroke: str
    label_bg: str
    label_border: str
    label_text: str


DARK = Theme(
    name="dark",
    bg_start="#0f141c",
    bg_end="#0d1117",
    border="#21262d",
    glow_primary="#6366f1",
    glow_primary_opacity="0.18",
    glow_secondary="#14b8a6",
    glow_secondary_opacity="0.11",
    dot_color="#30363d",
    dot_opacity="0.55",
    title="#f0f6fc",
    subtitle="#c9d1d9",
    muted="#8b949e",
    eyebrow_bg="#161b22",
    eyebrow_border="#30363d",
    eyebrow_text="#c9d1d9",
    status_dot="#3fb950",
    accent_start="#818cf8",
    accent_end="#2dd4bf",
    chip_bg="#161b22",
    chip_border="#30363d",
    chip_text="#c9d1d9",
    edge_stroke="#818cf8",
    edge_muted="#30363d",
    node_fill="#161b22",
    node_stroke="#818cf8",
    node_core="#a5b4fc",
    node_secondary="#2dd4bf",
    ring_stroke="#30363d",
    label_bg="#161b22",
    label_border="#30363d",
    label_text="#8b949e",
)

LIGHT = Theme(
    name="light",
    bg_start="#f8fafc",
    bg_end="#ffffff",
    border="#d0d7de",
    glow_primary="#4f46e5",
    glow_primary_opacity="0.09",
    glow_secondary="#0d9488",
    glow_secondary_opacity="0.07",
    dot_color="#d0d7de",
    dot_opacity="0.75",
    title="#1f2328",
    subtitle="#32383f",
    muted="#57606a",
    eyebrow_bg="#ffffff",
    eyebrow_border="#d0d7de",
    eyebrow_text="#24292f",
    status_dot="#1a7f37",
    accent_start="#4f46e5",
    accent_end="#0d9488",
    chip_bg="#ffffff",
    chip_border="#d0d7de",
    chip_text="#24292f",
    edge_stroke="#6366f1",
    edge_muted="#d0d7de",
    node_fill="#ffffff",
    node_stroke="#4f46e5",
    node_core="#4f46e5",
    node_secondary="#0d9488",
    ring_stroke="#d0d7de",
    label_bg="#ffffff",
    label_border="#d0d7de",
    label_text="#57606a",
)


def _render_chips(theme: Theme, labels: list[str], start_x: int, y: int) -> str:
    parts: list[str] = []
    x = start_x
    for label in labels:
        width = len(label) * 7 + 20
        parts.append(
            f'  <rect x="{x}" y="{y}" width="{width}" height="24" rx="6" '
            f'fill="{theme.chip_bg}" stroke="{theme.chip_border}" stroke-width="1"/>'
        )
        parts.append(
            f'  <text x="{x + width / 2:.1f}" y="{y + 15.5:.1f}" text-anchor="middle" '
            f'font-family="{MONO_FONT}" font-size="11" font-weight="500" '
            f'fill="{theme.chip_text}">{label}</text>'
        )
        x += width + 8
    return "\n".join(parts)


def render_hero(theme: Theme) -> str:
    chips = _render_chips(
        theme,
        ["Python", "Go", "TypeScript", "Local LLMs", "Ethereum"],
        start_x=36,
        y=168,
    )

    # Geometric agent/inference lattice coordinates on right panel (x: 560..830, y: 20..200)
    nodes = [
        (688, 108, 10, True),   # central orchestrator node
        (612, 66, 6, False),    # upper-left agent node
        (766, 58, 6, False),    # upper-right verifiable node
        (788, 134, 6, False),   # lower-right inference node
        (626, 158, 6, False),   # lower-left local node
        (712, 174, 4.5, False), # bottom relay
        (706, 40, 4.5, False),  # top relay
    ]
    edges = [
        (0, 1, True),
        (0, 2, True),
        (0, 3, True),
        (0, 4, True),
        (0, 5, False),
        (0, 6, False),
        (1, 6, False),
        (6, 2, False),
        (2, 3, False),
        (3, 5, False),
        (5, 4, False),
        (4, 1, False),
    ]

    edge_svg: list[str] = []
    for a, b, primary in edges:
        x1, y1, _, _ = nodes[a]
        x2, y2, _, _ = nodes[b]
        stroke = f"url(#accent-{theme.name})" if primary else theme.edge_muted
        opacity = "0.75" if primary else "0.65"
        width = "1.5" if primary else "1"
        edge_svg.append(
            f'    <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{stroke}" stroke-width="{width}" stroke-opacity="{opacity}"/>'
        )

    node_svg: list[str] = []
    for idx, (cx, cy, r, is_core) in enumerate(nodes):
        if is_core:
            node_svg.append(
                f'    <circle cx="{cx}" cy="{cy}" r="{r + 7}" fill="none" '
                f'stroke="url(#accent-{theme.name})" stroke-width="1" stroke-dasharray="3 3" opacity="0.7"/>'
            )
            node_svg.append(
                f'    <circle cx="{cx}" cy="{cy}" r="{r}" fill="{theme.node_fill}" '
                f'stroke="url(#accent-{theme.name})" stroke-width="2"/>'
            )
            node_svg.append(
                f'    <circle cx="{cx}" cy="{cy}" r="3.5" fill="{theme.node_core}"/>'
            )
        else:
            dot_fill = theme.node_secondary if idx in (2, 4) else theme.node_core
            node_svg.append(
                f'    <circle cx="{cx}" cy="{cy}" r="{r}" fill="{theme.node_fill}" '
                f'stroke="{theme.node_stroke}" stroke-width="1.25" stroke-opacity="0.8"/>'
            )
            node_svg.append(
                f'    <circle cx="{cx}" cy="{cy}" r="2.2" fill="{dot_fill}"/>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="220" viewBox="0 0 860 220" role="img" aria-label="Daniel Luca — Building local-first AI tools and investing in decentralized AI">
  <defs>
    <linearGradient id="bg-{theme.name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{theme.bg_start}"/>
      <stop offset="100%" stop-color="{theme.bg_end}"/>
    </linearGradient>
    <linearGradient id="accent-{theme.name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{theme.accent_start}"/>
      <stop offset="100%" stop-color="{theme.accent_end}"/>
    </linearGradient>
    <radialGradient id="glow1-{theme.name}" cx="78%" cy="30%" r="42%">
      <stop offset="0%" stop-color="{theme.glow_primary}" stop-opacity="{theme.glow_primary_opacity}"/>
      <stop offset="100%" stop-color="{theme.glow_primary}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glow2-{theme.name}" cx="65%" cy="82%" r="36%">
      <stop offset="0%" stop-color="{theme.glow_secondary}" stop-opacity="{theme.glow_secondary_opacity}"/>
      <stop offset="100%" stop-color="{theme.glow_secondary}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots-{theme.name}" width="18" height="18" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="{theme.dot_color}" fill-opacity="{theme.dot_opacity}"/>
    </pattern>
    <linearGradient id="dot-mask-grad-{theme.name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#000000"/>
      <stop offset="48%" stop-color="#000000"/>
      <stop offset="72%" stop-color="#ffffff"/>
      <stop offset="100%" stop-color="#ffffff"/>
    </linearGradient>
    <mask id="dot-mask-{theme.name}">
      <rect x="0" y="0" width="860" height="220" fill="url(#dot-mask-grad-{theme.name})"/>
    </mask>
    <clipPath id="card-clip-{theme.name}">
      <rect x="0.5" y="0.5" width="859" height="219" rx="16"/>
    </clipPath>
  </defs>

  <g clip-path="url(#card-clip-{theme.name})">
    <rect x="0" y="0" width="860" height="220" fill="url(#bg-{theme.name})"/>
    <rect x="0" y="0" width="860" height="220" fill="url(#glow1-{theme.name})"/>
    <rect x="0" y="0" width="860" height="220" fill="url(#glow2-{theme.name})"/>
    <rect x="0" y="0" width="860" height="220" fill="url(#dots-{theme.name})" mask="url(#dot-mask-{theme.name})"/>

    <!-- Top accent hairline -->
    <rect x="0" y="0" width="860" height="2.5" fill="url(#accent-{theme.name})"/>

    <!-- Right-side orbital rings & agent lattice -->
    <circle cx="688" cy="108" r="76" fill="none" stroke="{theme.ring_stroke}" stroke-width="1" stroke-dasharray="2 5" opacity="0.75"/>
    <circle cx="688" cy="108" r="112" fill="none" stroke="{theme.ring_stroke}" stroke-width="1" opacity="0.4"/>

{chr(10).join(edge_svg)}
{chr(10).join(node_svg)}

    <!-- Subtle lattice annotations -->
    <rect x="544" y="32" width="76" height="19" rx="5" fill="{theme.label_bg}" stroke="{theme.label_border}" stroke-width="1"/>
    <text x="582" y="45" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" fill="{theme.label_text}">local-first</text>

    <rect x="752" y="22" width="84" height="19" rx="5" fill="{theme.label_bg}" stroke="{theme.label_border}" stroke-width="1"/>
    <text x="794" y="35" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" fill="{theme.label_text}">verifiable ai</text>

    <rect x="748" y="168" width="88" height="19" rx="5" fill="{theme.label_bg}" stroke="{theme.label_border}" stroke-width="1"/>
    <text x="792" y="181" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" fill="{theme.label_text}">orchestration</text>
  </g>

  <!-- Outer border -->
  <rect x="0.5" y="0.5" width="859" height="219" rx="16" fill="none" stroke="{theme.border}" stroke-width="1"/>

  <!-- Left content block -->
  <!-- Eyebrow pill -->
  <rect x="36" y="28" width="124" height="24" rx="12" fill="{theme.eyebrow_bg}" stroke="{theme.eyebrow_border}" stroke-width="1"/>
  <circle cx="50" cy="40" r="3.5" fill="{theme.status_dot}"/>
  <text x="61" y="44" font-family="{MONO_FONT}" font-size="11.5" font-weight="500" fill="{theme.eyebrow_text}">@cleanunicorn</text>

  <!-- Name -->
  <text x="36" y="96" font-family="{SANS_FONT}" font-size="36" font-weight="700" letter-spacing="-0.8" fill="{theme.title}">Daniel Luca</text>

  <!-- Primary tagline -->
  <text x="36" y="124" font-family="{SANS_FONT}" font-size="15" font-weight="500" fill="{theme.subtitle}">Local-first AI tools · Decentralized AI · Tech Partner @ Eden Block</text>

  <!-- Secondary line -->
  <text x="36" y="147" font-family="{SANS_FONT}" font-size="13" fill="{theme.muted}">Technical diligence &amp; sourcing for deep-tech · Ethereum security since 2017</text>

  <!-- Stack chips -->
{chips}
</svg>
"""


def render_divider(theme: Theme) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="16" viewBox="0 0 860 16" role="presentation" aria-hidden="true">
  <defs>
    <linearGradient id="div-{theme.name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{theme.border}" stop-opacity="0"/>
      <stop offset="20%" stop-color="{theme.border}" stop-opacity="0.9"/>
      <stop offset="50%" stop-color="{theme.accent_start}" stop-opacity="0.7"/>
      <stop offset="80%" stop-color="{theme.border}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{theme.border}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <line x1="0" y1="8" x2="860" y2="8" stroke="url(#div-{theme.name})" stroke-width="1"/>
  <rect x="427" y="5" width="6" height="6" rx="1" transform="rotate(45 430 8)" fill="{theme.bg_end}" stroke="{theme.accent_start}" stroke-width="1.2"/>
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
