"""Render the project icon set as self-contained SVGs (no fonts, no third-party logos).

One shape for every icon: 128x128 rounded square, 32 px padding, a soft vertical
gradient built from the project's accent colour, and a simple geometric glyph drawn
with round strokes. App accents come from LandingPageApp content/apps/<slug>/app.ts
(brand.accent); the other accents are picked once here.

Usage:  python scripts/build_icons.py
Edit ICONS below, run again, commit assets/icons/*.svg.
"""

from math import cos, pi, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "icons"

SIZE = 128
RADIUS = 30
GLYPH = 64  # glyph box, centred with 32 px padding on every side
PAD = (SIZE - GLYPH) // 2


def heart(cx: float, cy: float, s: float, extra: str = "") -> str:
    """Filled heart centred near (cx, cy); s scales a ~24 px wide base heart."""
    return (
        f'<path transform="translate({cx} {cy}) scale({s})" '
        f'd="M0 8 C-14 -2 -10 -14 0 -7 C10 -14 14 -2 0 8 Z" fill="#fff" {extra}/>'
    )


def aperture() -> str:
    """Six-blade aperture: a ring plus six blade edges."""
    cx = cy = 32
    parts = ['<circle cx="32" cy="32" r="14"/>']
    for k in range(6):
        a = k * pi / 3
        x1, y1 = cx + 14 * cos(a), cy + 14 * sin(a)
        x2, y2 = cx + 6 * cos(a + pi / 3), cy + 6 * sin(a + pi / 3)
        parts.append(f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}"/>')
    return "".join(parts)


# id -> (accent, title, glyph markup in a 64x64 box; stroke styles are set on the group)
ICONS = {
    # --- the five apps (accent = brand.accent in content/apps/<slug>/app.ts) ---
    "yokai": (
        "#25327A",
        "Yokai Cards: torii gate and lantern",
        '<path d="M6 14 Q32 8 58 14"/><path d="M12 24 H52"/><path d="M18 24 V56"/><path d="M46 24 V56"/>'
        '<path d="M32 14 V24"/><path d="M32 24 V30"/>'
        '<rect x="26" y="30" width="12" height="15" rx="4" fill="#fff" stroke="none"/>'
        '<path d="M29 48 H35" />',
    ),
    "posecam": (
        "#F48B94",
        "PoseCam: viewfinder and aperture",
        '<path d="M6 18 V6 H18"/><path d="M46 6 H58 V18"/><path d="M58 46 V58 H46"/><path d="M18 58 H6 V46"/>'
        + aperture(),
    ),
    "momcare": (
        "#A43073",
        "MomCare: crescent cradle and lotus heart",
        '<path d="M8 38 C12 58 52 58 56 38"/>'
        '<path d="M32 36 C22 36 14 30 11 20 C21 19 28 25 32 36 Z" fill="#fff" fill-opacity="0.55" stroke="none"/>'
        '<path d="M32 36 C42 36 50 30 53 20 C43 19 36 25 32 36 Z" fill="#fff" fill-opacity="0.55" stroke="none"/>'
        + heart(32, 25, 1.15),
    ),
    "veraread": (
        "#0EA5E9",
        "VeraRead: open book and sound wave",
        '<path d="M16 10 V16"/><path d="M24 4 V22"/><path d="M32 8 V18"/><path d="M40 4 V22"/><path d="M48 10 V16"/>'
        '<path d="M32 30 C24 26 14 26 6 29 V55 C14 52 24 52 32 56 Z"/>'
        '<path d="M32 30 C40 26 50 26 58 29 V55 C50 52 40 52 32 56"/>',
    ),
    "inlove": (
        "#E91E63",
        "InLove: calendar with two hearts",
        '<rect x="6" y="10" width="52" height="46" rx="9"/><path d="M6 24 H58"/>'
        '<path d="M20 4 V16"/><path d="M44 4 V16"/>'
        + heart(25, 40, 0.8)
        + heart(40, 38, 0.65, 'fill-opacity="0.75"'),
    ),
    # --- other projects (accents chosen here) ---
    "thingsboard-mobile": (
        "#0D9488",
        "ThingsBoard mobile: connected nodes",
        '<path d="M32 32 L10 12"/><path d="M32 32 L54 12"/><path d="M32 32 L32 56"/><path d="M32 32 L10 50"/>'
        '<circle cx="32" cy="32" r="8" fill="#fff" stroke="none"/>'
        '<circle cx="10" cy="12" r="5" fill="#fff" stroke="none"/><circle cx="54" cy="12" r="5" fill="#fff" stroke="none"/>'
        '<circle cx="32" cy="56" r="4" fill="#fff" stroke="none"/><circle cx="10" cy="50" r="4" fill="#fff" stroke="none"/>',
    ),
    "bocbang-backend": (
        "#7C3AED",
        "BocBang backend: chip with sound wave",
        '<rect x="14" y="14" width="36" height="36" rx="7"/>'
        '<path d="M24 6 V14"/><path d="M40 6 V14"/><path d="M24 50 V58"/><path d="M40 50 V58"/>'
        '<path d="M6 24 H14"/><path d="M6 40 H14"/><path d="M50 24 H58"/><path d="M50 40 H58"/>'
        '<path d="M23 32 V32"/><path d="M28 26 V38"/><path d="M33 22 V42"/><path d="M38 27 V37"/><path d="M42 32 V32"/>',
    ),
    "android-datalogger": (
        "#B45309",
        "Android DataLogger: sensor chart",
        '<path d="M8 6 V56 H58"/><path d="M16 44 L27 29 L37 38 L53 14"/>'
        '<circle cx="16" cy="44" r="3" fill="#fff" stroke="none"/><circle cx="27" cy="29" r="3" fill="#fff" stroke="none"/>'
        '<circle cx="37" cy="38" r="3" fill="#fff" stroke="none"/><circle cx="53" cy="14" r="3" fill="#fff" stroke="none"/>',
    ),
    "hoi-net": (
        "#9A3412",
        "Hoi Net: restored photo with sparkle",
        '<rect x="6" y="12" width="52" height="42" rx="7"/><path d="M6 46 L22 31 L34 43 L42 35 L58 49"/>'
        '<circle cx="46" cy="24" r="4"/>'
        '<path d="M20 18 L22 23 L27 25 L22 27 L20 32 L18 27 L13 25 L18 23 Z" fill="#fff" stroke="none"/>',
    ),
    "ai-box-notes": (
        "#4F46E5",
        "AI box meeting notes: page with microphone",
        '<rect x="12" y="6" width="40" height="52" rx="7"/><path d="M21 17 H43"/><path d="M21 24 H36"/>'
        '<rect x="27" y="32" width="10" height="13" rx="5"/><path d="M22 41 C22 52 42 52 42 41"/>',
    ),
    "ban-hoa-qua-online": (
        "#15803D",
        "MetaFruit: fruit basket",
        '<path d="M8 32 H56 L50 57 H14 Z"/><path d="M22 32 L25 57"/><path d="M42 32 L39 57"/><path d="M10 44 H54"/>'
        '<circle cx="32" cy="21" r="11" fill="#fff" stroke="none"/>'
        '<path d="M32 10 C34 5 40 5 43 7 C41 12 36 13 32 10 Z" fill="#fff" stroke="none"/>',
    ),
    "selling-ticket": (
        "#DC2626",
        "Ticketbox: event ticket",
        '<path d="M6 14 H58 V27 A5 5 0 0 0 58 37 V50 H6 V37 A5 5 0 0 0 6 27 Z"/>'
        '<path d="M40 14 V50" stroke-dasharray="3 4"/><path d="M15 26 H31"/><path d="M15 34 H27"/>',
    ),
    "speaker-cleaner": (
        "#0284C7",
        "Speaker Cleaner: speaker cone, sound arcs and water drop",
        '<path d="M5 28 H15 L29 16 V52 L15 40 H5 Z"/>'
        '<path d="M37 34 C41 38 41 42 37 46"/><path d="M43 29 C50 37 50 43 43 51"/>'
        '<path transform="translate(48 15) scale(0.95)" d="M0 -11 C-8 -2 -9 3 -9 6 A9 9 0 0 0 9 6 C9 3 8 -2 0 -11 Z" fill="#fff" stroke="none"/>',
    ),
    "landingpageapp": (
        "#334155",
        "LandingPageApp: browser page with hero",
        '<rect x="5" y="8" width="54" height="48" rx="8"/><path d="M5 20 H59"/>'
        '<circle cx="12" cy="14" r="1.5" fill="#fff" stroke="none"/><circle cx="18" cy="14" r="1.5" fill="#fff" stroke="none"/>'
        '<path d="M14 30 H40"/><path d="M14 37 H32"/><rect x="14" y="44" width="14" height="6" rx="3" fill="#fff" stroke="none"/>'
        '<rect x="44" y="28" width="9" height="22" rx="3"/>',
    ),
}


def _rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _mix(hex_color: str, other: tuple[int, int, int], t: float) -> str:
    r, g, b = _rgb(hex_color)
    return "#{:02x}{:02x}{:02x}".format(
        round(r + (other[0] - r) * t), round(g + (other[1] - g) * t), round(b + (other[2] - b) * t)
    )


def _luma(hex_color: str) -> float:
    r, g, b = _rgb(hex_color)
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255


def render(icon_id: str, accent: str, title: str, glyph: str) -> str:
    # Light accents (PoseCam pink) get a deeper bottom stop so the white glyph keeps contrast.
    top = _mix(accent, (255, 255, 255), 0.08)
    bottom = _mix(accent, (0, 0, 0), 0.38 if _luma(accent) > 0.5 else 0.24)
    gid = f"g-{icon_id}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}" role="img" aria-label="{title}">
<title>{title}</title>
<defs>
<linearGradient id="{gid}" x1="0" x2="0" y1="0" y2="1">
<stop offset="0" stop-color="{top}"/>
<stop offset="1" stop-color="{bottom}"/>
</linearGradient>
</defs>
<rect x="1" y="1" width="{SIZE - 2}" height="{SIZE - 2}" rx="{RADIUS}" fill="url(#{gid})"/>
<rect x="1.5" y="1.5" width="{SIZE - 3}" height="{SIZE - 3}" rx="{RADIUS - 0.5}" fill="none" stroke="#fff" stroke-opacity="0.18"/>
<g transform="translate({PAD} {PAD})" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">{glyph}</g>
</svg>
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for icon_id, (accent, title, glyph) in ICONS.items():
        (OUT / f"{icon_id}.svg").write_text(render(icon_id, accent, title, glyph), encoding="utf-8")
        print(f"wrote assets/icons/{icon_id}.svg")


if __name__ == "__main__":
    main()
