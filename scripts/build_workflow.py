"""Render the "How I build with AI" pipeline as animated, self-contained SVGs.

Reuses the font pipeline and palettes of build_banner.py (text drawn as glyph paths).
A highlight dot travels along the connecting line; under prefers-reduced-motion it is
hidden and the diagram is static. Writes assets/workflow-{light,dark}.svg (English) and
assets/workflow-vi-{light,dark}.svg (Vietnamese).

Usage:  python scripts/build_workflow.py   (needs the same pip packages as build_banner.py)
"""

from build_banner import ROOT, THEMES, Face, load_fonts

W, H = 1280, 200
NODE_W, NODE_H, NODE_Y = 160, 150, 25
MARGIN = 40
GAP = (W - 2 * MARGIN - 6 * NODE_W) / 5

LABELS = {
    "en": [("Spec",), ("Codex plan", "review"), ("Tests first",), ("Subagents",), ("Codex diff", "review"), ("Verify", "and ship")],
    "vi": [("Spec",), ("Codex rà soát", "kế hoạch"), ("Test trước",), ("Subagent",), ("Codex rà soát", "diff"), ("Kiểm chứng,", "rồi phát hành")],
}
TITLES = {
    "en": "Workflow: spec, Codex plan review, tests first, subagents, Codex diff review, verify and ship.",
    "vi": "Quy trình: spec, Codex rà soát kế hoạch, test trước, subagent, Codex rà soát diff, kiểm chứng rồi phát hành.",
}

# Simple glyphs (about 30 px) centred on (0, 0), stroked in the accent colour.
ICONS = [
    '<rect x="-11" y="-14" width="22" height="28" rx="4"/><path d="M-6 -6 H6 M-6 0 H6 M-6 6 H1"/>',
    '<circle cx="-3" cy="-3" r="10"/><path d="M5 5 L13 13"/>',
    '<rect x="-14" y="-14" width="28" height="28" rx="7"/><path d="M-6 0 L-2 5 L7 -5"/>',
    '<circle cx="0" cy="-9" r="5"/><circle cx="-11" cy="10" r="5"/><circle cx="11" cy="10" r="5"/><path d="M-2 -4 L-9 5 M2 -4 L9 5"/>',
    '<path d="M-12 -6 H-2 M-7 -11 V-1"/><path d="M2 8 H12"/><path d="M-12 10 L12 -10" stroke-opacity="0.45"/>',
    '<circle cx="0" cy="0" r="14"/><path d="M0 8 V-7 M-6 -2 L0 -8 L6 -2"/>',
]


def render(lang: str, theme: dict[str, str], f: dict[str, Face]) -> str:
    accent = theme["accent"]
    nodes = []
    for i, lines in enumerate(LABELS[lang]):
        x0 = MARGIN + i * (NODE_W + GAP)
        cx = x0 + NODE_W / 2
        _, nw = f["mono"].path(f"0{i + 1}", 0, 0, 13)
        num, _ = f["mono"].path(f"0{i + 1}", cx - nw / 2, NODE_Y + 28, 13)
        paths = ""
        for k, line in enumerate(lines):
            _, w = f["bold"].path(line, 0, 0, 17)
            y = NODE_Y + 112 + k * 22 - (11 if len(lines) == 1 else 0)
            p, _ = f["bold"].path(line, cx - w / 2, y, 17)
            paths += f'<path d="{p}" fill="{theme["fg"]}"/>'
        nodes.append(
            f'<g class="node n{i}"><rect x="{x0:.1f}" y="{NODE_Y}" width="{NODE_W}" height="{NODE_H}" rx="18" fill="{theme["bg"]}" stroke="{theme["border"]}" stroke-width="2"/>'
            f'<path d="{num}" fill="{theme["muted"]}"/>'
            f'<g transform="translate({cx:.1f} {NODE_Y + 66})" fill="none" stroke="{accent}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{ICONS[i]}</g>'
            f"{paths}</g>"
        )
    line_y = NODE_Y + 66
    end = W - MARGIN
    title = TITLES[lang]
    delays = "".join(f".n{i}{{animation-delay:{i * 1.5 - 0.6:.1f}s}}" for i in range(6))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">
<title>{title}</title>
<style>
.dot{{opacity:0}}
@media (prefers-reduced-motion: no-preference){{
.dot{{opacity:1;animation:travel 9s linear infinite}}
.node{{animation:pulse 9s ease-in-out infinite}}
{delays}
}}
@keyframes travel{{0%{{transform:translateX({MARGIN}px)}}100%{{transform:translateX({end}px)}}}}
@keyframes pulse{{0%,12%,100%{{opacity:1}}6%{{opacity:.7}}}}
</style>
<defs>
<radialGradient id="halo"><stop offset="0" stop-color="{accent}" stop-opacity="0.55"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="{theme["bg"]}" stroke="{theme["border"]}" stroke-width="2"/>
<path d="M{MARGIN} {line_y} H{end}" stroke="{accent}" stroke-opacity="0.45" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>
{"".join(nodes)}
<g transform="translate(0 {line_y})"><g class="dot"><circle r="16" fill="url(#halo)"/><circle r="5" fill="{accent}"/></g></g>
</svg>
"""


def main() -> None:
    faces = load_fonts()
    out = ROOT / "assets"
    for lang in LABELS:
        for name, theme in THEMES.items():
            stem = "workflow" if lang == "en" else f"workflow-{lang}"
            (out / f"{stem}-{name}.svg").write_text(render(lang, theme, faces), encoding="utf-8")
            print(f"wrote assets/{stem}-{name}.svg")


if __name__ == "__main__":
    main()
