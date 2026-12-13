"""Render the animated profile banner as self-contained SVGs (text converted to paths).

GitHub serves README images through a proxy that cannot load web fonts, so every
glyph is drawn as a path. The result looks identical on every OS, in both themes.
The right side holds the Codex-generated hero art (base64 data URI, soft radial mask,
slow float, accent glow). Motion is plain CSS @keyframes inside the SVG (no script, no external files) and sits
entirely inside @media (prefers-reduced-motion: no-preference): with reduced motion the
banner is the static card. Effects: gradient sweep over the name, the role line typed
with a blinking caret, floating hero art.

Usage:  pip install fonttools uharfbuzz && python scripts/build_banner.py
Edit TEXT below, run again, commit assets/banner-*.svg.
"""

import base64
import re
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

W, H = 1280, 360
DY = 20  # text block offset: the taller card keeps the copy vertically centred
HERO = 300  # hero art size in px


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
        return re.sub(r"-?\d+\.\d+", lambda m: f"{float(m.group()):.1f}".rstrip("0").rstrip("."), pen.getCommands()), cursor * scale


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


def hero_uri(theme_name: str) -> str:
    """Codex-generated hero art (assets/art/hero-<theme>.webp) as a data URI."""
    data = (ROOT / "assets" / "art" / f"hero-{theme_name}.webp").read_bytes()
    return "data:image/webp;base64," + base64.b64encode(data).decode("ascii")


def render(theme_name: str, theme: dict[str, str], f: dict[str, Face]) -> str:
    x = 72
    name, name_w = f["bold"].path(TEXT["name"], x, 140 + DY, 68, tracking=-0.02)
    role, role_w = f["medium"].path(TEXT["role"], x, 200 + DY, 30, tracking=-0.01)
    meta, _ = f["medium"].path(TEXT["meta"], x, 268 + DY, 20)
    title = escape(f'{TEXT["name"]}. {TEXT["role"]}. {TEXT["meta"]}.', {'"': "&quot;"})
    accent = theme["accent"]
    hx, hy = W - HERO - 80, (H - HERO) // 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">
<title>{title}</title>
<style>
.caret,.sweep{{opacity:0}}
@media (prefers-reduced-motion: no-preference){{
.hero{{animation:float 6s ease-in-out infinite}}
.glow{{animation:glow 6s ease-in-out infinite}}
.sweep{{opacity:1;animation:sweep 5.5s ease-in-out 1.2s infinite}}
.type{{transform-box:fill-box;transform-origin:left center;animation:type 1.6s steps(42,end) .4s backwards}}
.caret{{opacity:1;animation:caretmove 1.6s steps(42,end) .4s both,blink 1s step-end 2s infinite}}
.meta{{animation:rise .9s ease-out 1.8s backwards}}
.bar{{transform-box:fill-box;transform-origin:left center;animation:grow .7s ease-out backwards}}
}}
@keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-6px)}}}}
@keyframes glow{{0%,100%{{opacity:.8}}50%{{opacity:1}}}}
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
<radialGradient id="gl" cx="0.5" cy="0.5" r="0.5">
<stop offset="0" stop-color="{accent}" stop-opacity="0.30"/>
<stop offset="1" stop-color="{accent}" stop-opacity="0"/>
</radialGradient>
<radialGradient id="hm" cx="0.5" cy="0.5" r="0.5">
<stop offset="0" stop-color="#fff"/>
<stop offset="0.62" stop-color="#fff"/>
<stop offset="1" stop-color="#000"/>
</radialGradient>
<mask id="heromask"><rect x="{hx}" y="{hy}" width="{HERO}" height="{HERO}" fill="url(#hm)"/></mask>
<mask id="fade"><rect width="{W}" height="{H}" fill="url(#g)"/></mask>
<mask id="nm"><path d="{name}" fill="#fff"/></mask>
<clipPath id="card"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16"/></clipPath>
<clipPath id="rl"><rect class="type" x="{x - 4}" y="{166 + DY}" width="{role_w + 12:.1f}" height="44"/></clipPath>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="{theme["bg"]}" stroke="{theme["border"]}" stroke-width="2"/>
<g clip-path="url(#card)">{dot_grid(theme["dot"])}
<circle class="glow" cx="{hx + HERO // 2}" cy="{hy + HERO // 2}" r="{HERO * 0.62:.0f}" fill="url(#gl)"/>
<g class="hero"><image href="{hero_uri(theme_name)}" x="{hx}" y="{hy}" width="{HERO}" height="{HERO}" mask="url(#heromask)"/></g></g>
<rect class="bar" x="{x}" y="{52 + DY}" width="40" height="4" rx="2" fill="{accent}"/>
<path d="{name}" fill="{theme["fg"]}"/>
<g mask="url(#nm)"><rect class="sweep" x="{x - 40}" y="{70 + DY}" width="220" height="90" fill="url(#sw)"/></g>
<g clip-path="url(#rl)"><path d="{role}" fill="{accent}"/></g>
<rect class="caret" x="{x + 2}" y="{174 + DY}" width="3" height="32" rx="1.5" fill="{theme["fg"]}"/>
<path class="meta" d="{meta}" fill="{theme["muted"]}"/>
</svg>
"""


def main() -> None:
    faces = load_fonts()
    out = ROOT / "assets"
    out.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (out / f"banner-{name}.svg").write_text(render(name, theme, faces), encoding="utf-8")
        print(f"wrote assets/banner-{name}.svg")


if __name__ == "__main__":
    main()
