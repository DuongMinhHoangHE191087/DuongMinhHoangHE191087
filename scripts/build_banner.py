"""Render the animated profile banner as self-contained SVGs (text converted to paths).

GitHub serves README images through a proxy that cannot load web fonts, so every
glyph is drawn as a path. The result looks identical on every OS, in both themes.
Motion is plain CSS @keyframes inside the SVG (no script, no external files) and sits
entirely inside @media (prefers-reduced-motion: no-preference): with reduced motion the
banner is the static card. Effects: gradient sweep over the name, the role line typed
with a blinking caret, floating accent shapes.

Usage:  pip install fonttools uharfbuzz && python scripts/build_banner.py
Edit TEXT below, run again, commit assets/banner-*.svg.
"""

from pathlib import Path
from urllib.request import urlretrieve
from xml.sax.saxutils import escape

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "fonts"
FONT_BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl"
FONTS = {
    "bold": f"{FONT_BASE}/bevietnampro/BeVietnamPro-Bold.ttf",
    "medium": f"{FONT_BASE}/bevietnampro/BeVietnamPro-Medium.ttf",
    "mono": f"{FONT_BASE}/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
}

TEXT = {
    "name": "Dương Minh Hoàng",
    "role": "AI Builder · Mobile & Full-stack Developer",
    "meta": "FPT University · Software Engineering · 2027",
}

THEMES = {
    "dark": {"bg": "#0d1117", "border": "#30363d", "fg": "#f0f6fc", "muted": "#9198a1",
             "accent": "#34d399", "dot": "#30363d"},
    "light": {"bg": "#ffffff", "border": "#d0d7de", "fg": "#1f2328", "muted": "#59636e",
              "accent": "#047857", "dot": "#d0d7de"},
}

W, H = 1280, 320


class Face:
    def __init__(self, path: Path):
        blob = hb.Blob.from_file_path(str(path))
        self.hb_font = hb.Font(hb.Face(blob))
        self.tt = TTFont(path)
        self.glyphs = self.tt.getGlyphSet()
        self.upem = self.tt["head"].unitsPerEm

    def path(self, text: str, x: float, y: float, size: float, tracking: float = 0) -> tuple[str, float]:
        """Return (svg path data, advance width) for text with its baseline at (x, y)."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf, {"kern": True, "liga": True})
        scale = size / self.upem
        order = self.tt.getGlyphOrder()
        pen = SVGPathPen(self.glyphs)
        cursor = 0.0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            gx = x + (cursor + pos.x_offset) * scale
            gy = y - pos.y_offset * scale
            # Font units are y-up; SVG is y-down.
            self.glyphs[order[info.codepoint]].draw(TransformPen(pen, (scale, 0, 0, -scale, gx, gy)))
            cursor += pos.x_advance + tracking * self.upem
        return pen.getCommands(), cursor * scale


def load_fonts() -> dict[str, Face]:
    CACHE.mkdir(parents=True, exist_ok=True)
    faces = {}
    for key, url in FONTS.items():
        target = CACHE / f"{key}.ttf"
        if not target.exists():
            urlretrieve(url, target)
        faces[key] = Face(target)
    return faces


def dot_grid(color: str) -> str:
    """Dot pattern on the right, faded in from the left by a gradient mask."""
    dots = []
    for row in range(0, H // 20 + 1):
        for col in range(0, 30):
            cx = W - 24 - col * 20
            cy = 16 + row * 20
            if cy < H - 8:
                dots.append(f'<circle cx="{cx}" cy="{cy}" r="1.6"/>')
    return f'<g fill="{color}" mask="url(#fade)">{"".join(dots)}</g>'


def floaters(color: str) -> str:
    """Soft accent shapes on the right; they drift only when motion is allowed."""
    return (
        f'<g fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round">'
        '<g class="fl a"><circle cx="1120" cy="92" r="26" stroke-opacity="0.55"/></g>'
        '<g class="fl b"><rect x="968" y="206" width="44" height="44" rx="11" stroke-opacity="0.4"/></g>'
        '<g class="fl c"><path d="M1196 168 v28 M1182 182 h28" stroke-opacity="0.6"/></g>'
        '</g>'
        f'<g fill="{color}"><g class="fl d"><circle cx="1210" cy="262" r="7" fill-opacity="0.5"/></g>'
        '<g class="fl e"><circle cx="880" cy="70" r="5" fill-opacity="0.45"/></g></g>'
    )


def render(theme: dict[str, str], f: dict[str, Face]) -> str:
    x = 72
    name, name_w = f["bold"].path(TEXT["name"], x, 140, 68, tracking=-0.02)
    role, role_w = f["medium"].path(TEXT["role"], x, 200, 30, tracking=-0.01)
    meta, _ = f["medium"].path(TEXT["meta"], x, 268, 20)
    title = escape(f'{TEXT["name"]}. {TEXT["role"]}. {TEXT["meta"]}.', {'"': "&quot;"})
    accent = theme["accent"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">
<title>{title}</title>
<style>
.caret,.sweep{{opacity:0}}
@media (prefers-reduced-motion: no-preference){{
.fl{{animation:float 7s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
.fl.b{{animation-duration:9s;animation-delay:-3s;animation-name:spin}}
.fl.c{{animation-duration:8s;animation-delay:-2s}}
.fl.d{{animation-duration:6s;animation-delay:-4s}}
.fl.e{{animation-duration:10s;animation-delay:-5s}}
.sweep{{opacity:1;animation:sweep 5.5s ease-in-out 1.2s infinite}}
.type{{transform-box:fill-box;transform-origin:left center;animation:type 1.6s steps(42,end) .4s backwards}}
.caret{{opacity:1;animation:caretmove 1.6s steps(42,end) .4s backwards,blink 1s step-end 2s infinite}}
.meta{{animation:rise .9s ease-out 1.8s backwards}}
.bar{{transform-box:fill-box;transform-origin:left center;animation:grow .7s ease-out backwards}}
}}
@keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-12px)}}}}
@keyframes spin{{0%,100%{{transform:translateY(0) rotate(0)}}50%{{transform:translateY(-10px) rotate(25deg)}}}}
@keyframes sweep{{0%{{transform:translateX(-340px)}}45%,100%{{transform:translateX({name_w + 60:.0f}px)}}}}
@keyframes type{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes caretmove{{from{{transform:translateX(0)}}to{{transform:translateX({role_w:.1f}px)}}}}
@keyframes blink{{0%,100%{{opacity:1}}50%{{opacity:0}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
</style>
<defs>
<linearGradient id="g" x1="0" x2="1" y1="0" y2="0">
<stop offset="0.35" stop-color="#fff" stop-opacity="0"/>
<stop offset="1" stop-color="#fff" stop-opacity="1"/>
</linearGradient>
<linearGradient id="sw" x1="0" x2="1" y1="0" y2="0">
<stop offset="0" stop-color="{accent}" stop-opacity="0"/>
<stop offset="0.5" stop-color="{accent}" stop-opacity="1"/>
<stop offset="1" stop-color="{accent}" stop-opacity="0"/>
</linearGradient>
<mask id="fade"><rect width="{W}" height="{H}" fill="url(#g)"/></mask>
<mask id="nm"><path d="{name}" fill="#fff"/></mask>
<clipPath id="card"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16"/></clipPath>
<clipPath id="rl"><rect class="type" x="{x - 4}" y="166" width="{role_w + 12:.1f}" height="44"/></clipPath>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="{theme["bg"]}" stroke="{theme["border"]}" stroke-width="2"/>
<g clip-path="url(#card)">{dot_grid(theme["dot"])}{floaters(accent)}</g>
<rect class="bar" x="{x}" y="52" width="40" height="4" rx="2" fill="{accent}"/>
<path d="{name}" fill="{theme["fg"]}"/>
<g mask="url(#nm)"><rect class="sweep" x="{x - 40}" y="70" width="220" height="90" fill="url(#sw)"/></g>
<g clip-path="url(#rl)"><path d="{role}" fill="{accent}"/></g>
<rect class="caret" x="{x + 2}" y="174" width="3" height="32" rx="1.5" fill="{theme["fg"]}"/>
<path class="meta" d="{meta}" fill="{theme["muted"]}"/>
</svg>
"""


def main() -> None:
    faces = load_fonts()
    out = ROOT / "assets"
    out.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (out / f"banner-{name}.svg").write_text(render(theme, faces), encoding="utf-8")
        print(f"wrote assets/banner-{name}.svg")


if __name__ == "__main__":
    main()
