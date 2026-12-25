#!/usr/bin/env python3
"""
Static site generator for Lena Stanski's author website.
Reads data/site.json and renders plain HTML pages ready for GitHub Pages.
Uses relative asset/page paths so both user sites (owner.github.io) and
project sites (owner.github.io/repo) work without reconfiguration.
"""

from __future__ import annotations

import html
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None  # type: ignore[assignment]

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data" / "site.json"


def is_book_released(book: dict[str, Any], today_override: str | None = None) -> bool:
    """Return True if book is released on/after releaseDate in its timezone (Europe/Berlin)."""
    override = book.get("releaseOverride")
    if override == "released":
        return True
    if override == "preorder":
        return False
    release_date = book.get("releaseDate")
    if not release_date:
        return True
    if today_override:
        today_iso = today_override
    else:
        tz_name = book.get("releaseTimezone", "Europe/Berlin")
        try:
            tz = ZoneInfo(tz_name) if ZoneInfo else timezone(timedelta(hours=1))
        except Exception:
            tz = timezone(timedelta(hours=1))
        today_iso = datetime.now(tz).strftime("%Y-%m-%d")
    return today_iso >= release_date

# ============================================================================
# Inline SVG Icons (stroke-width 1.7, aria-hidden; zero Unicode arrows/emojis)
# ============================================================================

ICON_ARROW_UP_RIGHT = (
    '<svg class="icon icon-xs" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M7 17 17 7"/><path d="M8 7h9v9"/></svg>'
)

ICON_ARROW_LEFT = (
    '<svg class="icon icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M19 12H5"/><path d="m12 19-7-7 7-7"/></svg>'
)

ICON_ARROW_DOWN = (
    '<svg class="icon icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/></svg>'
)

ICON_CHEVRON_LEFT = (
    '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="m15 18-6-6 6-6"/></svg>'
)

ICON_CHEVRON_RIGHT = (
    '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="m9 18 6-6-6-6"/></svg>'
)

ICON_CLOSE = (
    '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg>'
)

ICON_INSTAGRAM = (
    '<svg class="icon icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect width="20" height="20" x="2" y="2" rx="5" ry="5"/>'
    '<path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/>'
    '<line x1="17.5" x2="17.51" y1="6.5" y2="6.5"/></svg>'
)

ICON_INSTAGRAM_NAV = (
    '<svg class="icon icon-sm nav-ig-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect width="20" height="20" x="2" y="2" rx="5" ry="5"/>'
    '<path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/>'
    '<line x1="17.5" x2="17.51" y1="6.5" y2="6.5"/></svg>'
)

ICON_SPOTIFY = (
    '<svg class="icon icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="12" cy="12" r="10"/>'
    '<path d="M7.5 10.2c3-1 6.5-.8 9.2.6"/>'
    '<path d="M8.5 13.4c2.4-.7 5.2-.5 7.4.5"/>'
    '<path d="M9.5 16.4c1.8-.5 3.9-.3 5.5.4"/></svg>'
)

ICON_BOOK = (
    '<svg class="icon icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/></svg>'
)

ICON_MAIL = (
    '<svg class="icon icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect width="20" height="16" x="2" y="4" rx="2"/>'
    '<path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>'
)

ICON_VIDEO = (
    '<svg class="icon icon-xs" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="m16 13 5.223 3.482a.5.5 0 0 0 .777-.416V7.87a.5.5 0 0 0-.752-.432L16 10.5"/>'
    '<rect x="2" y="6" width="14" height="12" rx="2"/></svg>'
)

ICON_PLAY = (
    '<svg class="icon" viewBox="0 0 24 24" fill="currentColor" stroke="none" aria-hidden="true">'
    '<polygon points="8 5 19 12 8 19 8 5"/></svg>'
)

ICON_PLAY_XS = (
    '<svg class="icon icon-xs" viewBox="0 0 24 24" fill="currentColor" stroke="none" aria-hidden="true">'
    '<polygon points="7 4 19 12 7 20 7 4"/></svg>'
)

ICON_EXPAND = (
    '<svg class="icon icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M15 3h6v6"/><path d="M9 21H3v-6"/><path d="M21 3l-7 7"/><path d="M3 21l7-7"/></svg>'
)

ICON_LAYERS = (
    '<svg class="icon icon-xs" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect width="14" height="14" x="8" y="8" rx="2"/>'
    '<path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></svg>'
)

WAVEFORM_SVG = (
    '<svg class="pod-waveform" viewBox="0 0 148 28" fill="none" aria-hidden="true">'
    '<g stroke="#F2D99B" stroke-width="2.2" stroke-linecap="round">'
    '<line x1="4" y1="11" x2="4" y2="17"/><line x1="11" y1="7" x2="11" y2="21"/>'
    '<line x1="18" y1="4" x2="18" y2="24"/><line x1="25" y1="9" x2="25" y2="19"/>'
    '<line x1="32" y1="6" x2="32" y2="22"/><line x1="39" y1="10" x2="39" y2="18"/>'
    '<line x1="46" y1="3" x2="46" y2="25"/><line x1="53" y1="8" x2="53" y2="20"/>'
    '<line x1="60" y1="11" x2="60" y2="17"/><line x1="67" y1="5" x2="67" y2="23"/>'
    '</g>'
    '<g stroke="#FCF9F2" stroke-opacity="0.38" stroke-width="2.2" stroke-linecap="round">'
    '<line x1="74" y1="9" x2="74" y2="19"/><line x1="81" y1="6" x2="81" y2="22"/>'
    '<line x1="88" y1="4" x2="88" y2="24"/><line x1="95" y1="10" x2="95" y2="18"/>'
    '<line x1="102" y1="7" x2="102" y2="21"/><line x1="109" y1="11" x2="109" y2="17"/>'
    '<line x1="116" y1="8" x2="116" y2="20"/><line x1="123" y1="5" x2="123" y2="23"/>'
    '<line x1="130" y1="10" x2="130" y2="18"/><line x1="137" y1="12" x2="137" y2="16"/>'
    '<line x1="144" y1="11" x2="144" y2="17"/>'
    '</g></svg>'
)

# ============================================================================
# Exact SVG Horizons (Section 5)
# ============================================================================

HOME_MID_TREES = [
    (18, 30, 12), (34, 24, 10), (50, 34, 13), (68, 28, 11), (86, 22, 10),
    (104, 29, 12), (126, 20, 9), (1068, 22, 10), (1088, 30, 12), (1108, 25, 10),
    (1126, 36, 14), (1148, 28, 11), (1166, 32, 13), (1184, 24, 10),
]

HOME_FG_TREES = [
    (10, 38, 14), (26, 46, 16), (44, 34, 13), (60, 42, 15), (78, 30, 12),
    (94, 36, 13), (112, 24, 10), (132, 28, 11), (154, 18, 9), (1038, 20, 9),
    (1058, 28, 11), (1076, 35, 13), (1096, 28, 11), (1114, 44, 15),
    (1134, 36, 13), (1152, 48, 16), (1172, 38, 14), (1190, 32, 12),
]

BOOK_SIDE_TREES = [
    (12, 42, 15), (30, 52, 17), (48, 38, 14), (66, 46, 16), (86, 32, 12),
    (106, 40, 14), (128, 28, 11), (150, 34, 12), (176, 22, 10), (204, 26, 10),
]

BOOK_FLANK_TREES = [
    (26, 16, 7), (40, 22, 8.5), (54, 18, 7.5), (66, 26, 9), (79, 19, 7.5),
    (221, 19, 7.5), (234, 27, 9), (247, 18, 7.5), (260, 23, 8.5), (274, 15, 7),
]


def _fmt(num: float) -> str:
    if abs(num - round(num)) < 1e-6:
        return str(int(round(num)))
    return f"{num:.2f}".rstrip("0").rstrip(".")


def spruce(x: float, h: float, w: float, base: float) -> str:
    pts = [
        (x, base - h),
        (x - w * 0.36, base - h * 0.62),
        (x - w * 0.18, base - h * 0.64),
        (x - w * 0.56, base - h * 0.3),
        (x - w * 0.32, base - h * 0.32),
        (x - w * 0.78, base),
        (x + w * 0.78, base),
        (x + w * 0.32, base - h * 0.32),
        (x + w * 0.56, base - h * 0.3),
        (x + w * 0.18, base - h * 0.64),
        (x + w * 0.36, base - h * 0.62),
    ]
    pts_str = " ".join(f"{_fmt(px)},{_fmt(py)}" for px, py in pts)
    return f'<polygon points="{pts_str}"/>'


def home_treeline_svg() -> str:
    mid = "".join(spruce(x, h, w, 62) for x, h, w in HOME_MID_TREES)
    fg = "".join(spruce(x, h, w, 70) for x, h, w in HOME_FG_TREES)
    return (
        '<svg class="home-treeline" viewBox="0 0 1200 84" '
        'preserveAspectRatio="none" aria-hidden="true">'
        '<path d="M0 36 C160 12, 310 46, 510 28 C700 12, 870 42, '
        '1060 22 C1120 16, 1165 20, 1200 26 L1200 84 L0 84 Z" '
        'fill="#7E9684" opacity="0.24"/>'
        '<path d="M0 48 C190 28, 360 58, 590 40 C790 24, 960 52, '
        '1200 34 L1200 84 L0 84 Z" fill="#7E9684" opacity="0.48"/>'
        f'<g fill="#4B6555" opacity="0.62">{mid}'
        '<path d="M0 60 C170 44, 380 68, 640 50 C860 36, 1030 60, '
        '1200 48 L1200 84 L0 84 Z"/></g>'
        f'<g fill="#435C4C">{fg}</g>'
        '<path d="M0 68 C240 54, 460 74, 740 58 C950 46, 1080 64, '
        '1200 58 L1200 84 L0 84 Z" fill="#435C4C"/>'
        '</svg>'
    )


def book_horizon_html() -> str:
    all_side = list(BOOK_SIDE_TREES) + [(1200 - x, h, w) for x, h, w in BOOK_SIDE_TREES]
    side = "".join(spruce(x, h, w, 74) for x, h, w in all_side)
    flank = "".join(spruce(x, h, w, 64) for x, h, w in BOOK_FLANK_TREES)
    return f"""<div class="book-horizon" aria-hidden="true">
  <svg class="book-horizon-layer" viewBox="0 0 1200 86" preserveAspectRatio="none">
    <path d="M0 38 C200 14, 380 46, 600 24 C820 12, 980 44, 1200 24 L1200 86 L0 86 Z" fill="#9FB4A1" opacity="0.34"/>
  </svg>
  <div class="book-horizon-mid">
    <svg class="book-horizon-layer" viewBox="0 0 1200 86" preserveAspectRatio="none">
      <g fill="#263B2D">{side}<path d="M0 58 C240 38, 460 66, 720 46 C940 30, 1080 56, 1200 44 L1200 86 L0 86 Z"/></g>
    </svg>
    <svg class="book-academy" viewBox="0 0 300 86" preserveAspectRatio="xMidYMax meet">
      <g fill="#263B2D">
        {flank}
        <polygon points="87,49 91,45 111,45 111,78 87,78"/>
        <polygon points="189,45 209,45 213,49 213,78 189,78"/>
        <rect x="109" y="38" width="12" height="40"/>
        <rect x="109" y="35.8" width="2.6" height="2.4"/>
        <rect x="113.7" y="35.8" width="2.6" height="2.4"/>
        <rect x="118.4" y="35.8" width="2.6" height="2.4"/>
        <rect x="179" y="38" width="12" height="40"/>
        <rect x="179" y="35.8" width="2.6" height="2.4"/>
        <rect x="183.7" y="35.8" width="2.6" height="2.4"/>
        <rect x="188.4" y="35.8" width="2.6" height="2.4"/>
        <rect x="120.5" y="40.5" width="19" height="37.5"/>
        <rect x="160.5" y="40.5" width="19" height="37.5"/>
        <rect x="128.5" y="37.8" width="2.2" height="3"/>
        <rect x="169.3" y="37.8" width="2.2" height="3"/>
        <rect x="139" y="30" width="22" height="48"/>
        <rect x="137.4" y="28.2" width="25.2" height="2.4"/>
        <rect x="137.4" y="25.6" width="3.4" height="2.8"/>
        <rect x="144.2" y="25.6" width="3.2" height="2.8"/>
        <rect x="152.6" y="25.6" width="3.2" height="2.8"/>
        <rect x="159.2" y="25.6" width="3.4" height="2.8"/>
        <rect x="149.4" y="14.5" width="1.2" height="14.5"/>
        <path d="M150.4 15.2 Q154.5 14 158.6 15.8 L157.8 19 Q154.2 17.8 150.4 18.8 Z"/>
      </g>
    </svg>
  </div>
  <svg class="book-academy" viewBox="0 0 300 86" preserveAspectRatio="xMidYMax meet">
    <g fill="#F2D99B" opacity="0.48">
      <circle cx="150" cy="34.8" r="1.4"/>
      <rect x="145.6" y="40.5" width="1.5" height="3.2" rx="0.7"/>
      <rect x="152.9" y="40.5" width="1.5" height="3.2" rx="0.7"/>
      <rect x="126" y="45" width="1.4" height="2.6" rx="0.4"/>
      <rect x="132.5" y="45" width="1.4" height="2.6" rx="0.4" opacity="0.65"/>
      <rect x="166.1" y="45" width="1.4" height="2.6" rx="0.4"/>
      <rect x="172.6" y="45" width="1.4" height="2.6" rx="0.4" opacity="0.65"/>
      <rect x="114.3" y="42.5" width="1.3" height="2.8" rx="0.5" opacity="0.7"/>
      <rect x="184.4" y="42.5" width="1.3" height="2.8" rx="0.5" opacity="0.7"/>
    </g>
  </svg>
  <svg class="book-horizon-layer" viewBox="0 0 1200 86" preserveAspectRatio="none">
    <path d="M0 70 C260 56, 480 76, 760 60 C960 48, 1090 66, 1200 60 L1200 86 L0 86 Z" fill="#F6F3EA"/>
  </svg>
</div>"""


# ============================================================================
# Shared Layout Helpers
# ============================================================================

def esc(text: str) -> str:
    return html.escape(text, quote=True)


def today_berlin_iso() -> str:
    try:
        tz = ZoneInfo("Europe/Berlin") if ZoneInfo else timezone(timedelta(hours=1))
    except Exception:
        tz = timezone(timedelta(hours=1))
    return datetime.now(tz).strftime("%Y-%m-%d")


def render_head(
    *,
    title: str,
    description: str,
    canonical_url: str,
    root: str,
    site_name: str,
    og_type: str = "website",
    og_image: str = "",
    og_image_alt: str = "",
    json_ld: dict[str, Any] | None = None,
    google_verification: str = "",
    goatcounter_url: str = "",
    extra_css: list[str] | None = None,
    noindex: bool = False,
) -> str:
    css_links = [
        f'<link rel="stylesheet" href="{root}assets/css/tokens.css">',
        f'<link rel="stylesheet" href="{root}assets/css/site.css">',
    ]
    for href in extra_css or []:
        css_links.append(f'<link rel="stylesheet" href="{root}{href}">')
    robots_tag = '\n  <meta name="robots" content="noindex">' if noindex else ""
    verify_tag = (
        f'\n  <meta name="google-site-verification" content="{esc(google_verification)}">'
        if google_verification
        else ""
    )
    og_image_tags = ""
    twitter_image_tag = ""
    if og_image:
        og_image_tags = f'\n  <meta property="og:image" content="{esc(og_image)}">'
        if og_image_alt:
            og_image_tags += f'\n  <meta property="og:image:alt" content="{esc(og_image_alt)}">'
        twitter_image_tag = f'\n  <meta name="twitter:image" content="{esc(og_image)}">'
    ld_block = ""
    if json_ld:
        ld_json = json.dumps(json_ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        ld_block = f'\n  <script type="application/ld+json">{ld_json}</script>'
    gc_block = (
        f'\n  <script data-goatcounter="{esc(goatcounter_url)}" async src="https://gc.zgo.at/count.js"></script>'
        if goatcounter_url
        else ""
    )
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">{robots_tag}{verify_tag}
  <link rel="canonical" href="{esc(canonical_url)}">
  <meta property="og:type" content="{esc(og_type)}">
  <meta property="og:locale" content="de_DE">
  <meta property="og:site_name" content="{esc(site_name)}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(canonical_url)}">{og_image_tags}
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">{twitter_image_tag}
  <link rel="icon" type="image/svg+xml" href="{root}assets/img/favicon.svg">
  {chr(10).join("  " + line for line in css_links).strip()}
  <script src="{root}assets/js/main.js" defer></script>{gc_block}{ld_block}
</head>"""


def render_header(data: dict[str, Any], *, root: str, active: str = "") -> str:
    author = data["author"]
    multi_books = len(data["books"]) > 1
    book_label = "Bücher" if multi_books else "Buch"
    home_prefix = "" if root == "./" else root
    home_href = "./" if root == "./" else root
    book_active_cls = " is-active" if active == "book" else ""
    book_aria = ' aria-current="page"' if active == "book" else ""
    return f"""  <a class="skip-link" href="#main">Zum Inhalt springen</a>
  <header class="header">
    <div class="container header-inner">
      <a class="brand" href="{home_href}">
        <span class="brand-name">{esc(author["name"])}</span>
        <span class="brand-sub">{esc(author["subtitle"])}</span>
      </a>
      <nav class="nav" aria-label="Hauptnavigation">
        <a class="nav-link" href="{home_prefix}#ueber-mich"><span class="nav-label-full">Über mich</span><span class="nav-label-short">Über</span></a>
        <a class="nav-link{book_active_cls}" href="{home_prefix}#buch"{book_aria}>{book_label}</a>
        <a class="nav-link" href="{home_prefix}#instagram">{ICON_INSTAGRAM_NAV}<span class="nav-label-full">Instagram</span><span class="nav-label-short">Insta</span></a>
        <a class="nav-link" href="{home_prefix}#podcast">Podcast</a>
      </nav>
    </div>
  </header>"""


def render_footer(data: dict[str, Any], *, root: str) -> str:
    author = data["author"]
    podcast = data["podcast"]
    return f"""  <footer class="footer on-dark">
    <div class="container footer-inner">
      <p class="footer-left">{esc(author["footerLeft"])}</p>
      <div class="footer-links">
        <a href="{esc(author["igUrl"])}" target="_blank" rel="noopener">Instagram</a>
        <a href="{esc(podcast["spotifyUrl"])}" target="_blank" rel="noopener">Spotify-Podcast</a>
        <a href="{root}impressum/">Impressum &amp; Datenschutz</a>
      </div>
    </div>
  </footer>"""


DEFAULT_BOOK_THEME = {
    "heroBg": "#435C4C",
    "heroTop": "#395041",
    "bodyBg": "#F6F3EA",
    "accent": "#E4C580",
}


def book_theme_style(book: dict[str, Any]) -> str:
    """Return an inline CSS variable override string when a book overrides the default theme."""
    theme = book.get("theme") or {}
    mapping = [
        ("heroBg", "--fg-main"),
        ("heroTop", "--fg-book-top"),
        ("bodyBg", "--book-cream"),
        ("accent", "--gold-cta"),
        ("darkTag", "--fg-dark"),
        ("darkTag", "--fg-book-tag"),
        ("shopDark", "--fg-book-shop"),
    ]
    decls = []
    for key, var_name in mapping:
        val = (theme.get(key) or "").strip()
        if not val:
            continue
        if key in DEFAULT_BOOK_THEME and val.upper() == DEFAULT_BOOK_THEME[key].upper():
            continue
        decls.append(f"{var_name}: {esc(val)}")
    return f' style="{"; ".join(decls)}"' if decls else ""


def book_spec_value(book: dict[str, Any], dt_name: str) -> str:
    for spec in book.get("specs") or []:
        if (spec.get("dt") or "").strip().lower() == dt_name.lower():
            return (spec.get("dd") or "").strip()
    return ""


def book_genre(book: dict[str, Any]) -> str:
    return (book.get("genre") or book_spec_value(book, "Genre") or "Romance").strip()


def book_pages(book: dict[str, Any]) -> int | None:
    if isinstance(book.get("numberOfPages"), int):
        return book["numberOfPages"]
    raw = book_spec_value(book, "Umfang")
    m = re.search(r"(\d{2,4})", raw)
    return int(m.group(1)) if m else None


def book_publisher_url(book: dict[str, Any]) -> str:
    if book.get("publisherUrl"):
        return str(book["publisherUrl"]).strip()
    buy_links = book.get("buyLinks") or []
    if buy_links and buy_links[0].get("url"):
        parts = urlsplit(buy_links[0]["url"])
        if parts.scheme and parts.netloc:
            return f"{parts.scheme}://{parts.netloc}/"
    return ""


def format_release_phrase(book: dict[str, Any]) -> str:
    """Turn 'Ab 12.01.2027' or ISO '2027-01-12' into 'ab 12.01.2027' for modal copy."""
    badge = (book.get("releaseBadge") or "").strip()
    if badge.lower().startswith("ab "):
        return "ab " + badge[3:].strip()
    rel = (book.get("releaseDate") or "").strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", rel):
        y, m, d = rel.split("-")
        return f"ab {d}.{m}.{y}"
    return badge


def render_preorder_modal(book: dict[str, Any], modal_id: str = "preorder-modal", *, released: bool = False) -> str:
    buy_links = book.get("buyLinks") or []
    if not buy_links:
        return ""
    release_override = book.get("releaseOverride") or ""
    rows = []
    for link in buy_links:
        detail_rel = link.get("detailReleased", link["detail"])
        tag_rel = link.get("tagReleased", link["tag"])
        detail_cur = detail_rel if released else link["detail"]
        tag_cur = tag_rel if released else link["tag"]
        rows.append(
            f'<a class="modal-link-row" href="{esc(link["url"])}" target="_blank" rel="noopener">'
            f'<span class="modal-link-main">'
            f'<span class="modal-link-store">{esc(link["store"])}</span>'
            f'<span class="modal-link-detail" data-text-preorder="{esc(link["detail"])}" data-text-released="{esc(detail_rel)}">{esc(detail_cur)}</span>'
            f'</span>'
            f'<span class="modal-link-tag"><span data-text-preorder="{esc(link["tag"])}" data-text-released="{esc(tag_rel)}">{esc(tag_cur)}</span>{ICON_ARROW_UP_RIGHT}</span>'
            f'</a>'
        )
    price_note = (book.get("priceNote") or "").strip()
    footnote_html = (
        f'\n      <p class="dialog-footnote">{esc(price_note)}</p>'
        if price_note
        else ""
    )
    title_cur = "Jetzt kaufen" if released else "Jetzt vorbestellen"
    rel_phrase = format_release_phrase(book)
    rel_paren = f" ({rel_phrase})" if rel_phrase else ""
    intro_pre = f'{book["title"]}{rel_paren} beim {book["publisher"]} vorbestellen:'
    intro_rel = f'{book["title"]} beim {book["publisher"]} bestellen:'
    intro_cur = esc(intro_rel) if released else f'<strong>{esc(book["title"])}</strong>{esc(rel_paren)} beim {esc(book["publisher"])} vorbestellen:'
    return f"""  <dialog id="{esc(modal_id)}" class="site-dialog" role="dialog" aria-modal="true" aria-labelledby="{esc(modal_id)}-title" data-release-date="{esc(book.get("releaseDate", ""))}" data-release-override="{esc(release_override)}">
    <div class="dialog-inner">
      <div class="dialog-head">
        <h2 id="{esc(modal_id)}-title" class="dialog-title" data-text-preorder="Jetzt vorbestellen" data-text-released="Jetzt kaufen">{title_cur}</h2>
        <button type="button" class="dialog-close" data-close-dialog aria-label="Dialog schließen">{ICON_CLOSE}</button>
      </div>
      <p class="dialog-intro" data-text-preorder="{esc(intro_pre)}" data-text-released="{esc(intro_rel)}">{intro_cur}</p>
      <div class="modal-link-list">
        {chr(10).join("        " + r for r in rows).strip()}
      </div>{footnote_html}
    </div>
  </dialog>"""


def render_contact_modal(data: dict[str, Any]) -> str:
    author = data["author"]
    podcast = data["podcast"]
    contact = data["contactModal"]
    if author.get("email"):
        email_row = (
            f'<a class="modal-link-row" href="mailto:{esc(author["email"])}">'
            f'<span class="modal-link-main">'
            f'<span class="modal-link-store">E-Mail</span>'
            f'<span class="modal-link-detail">{esc(author["email"])}</span>'
            f'</span>'
            f'<span class="modal-link-tag">Schreiben{ICON_ARROW_UP_RIGHT}</span>'
            f'</a>'
        )
    else:
        email_row = (
            '<div class="modal-link-row">'
            '<span class="modal-link-main">'
            '<span class="modal-link-store">E-Mail</span>'
            f'<span class="modal-link-detail">{esc(contact["emailPlaceholder"])}</span>'
            '</span>'
            '<span class="modal-link-tag modal-link-tag-muted">Platzhalter</span>'
            '</div>'
        )
    intro_html = esc(contact["intro"]).replace(
        "Sunlight on the Trigger", "<em>Sunlight on the Trigger</em>"
    )
    return f"""  <dialog id="contact-modal" class="site-dialog" role="dialog" aria-modal="true" aria-labelledby="contact-modal-title">
    <div class="dialog-inner">
      <div class="dialog-head">
        <h2 id="contact-modal-title" class="dialog-title">{esc(contact["title"])}</h2>
        <button type="button" class="dialog-close" data-close-dialog aria-label="Dialog schließen">{ICON_CLOSE}</button>
      </div>
      <p class="dialog-intro">{intro_html}</p>
      <div class="modal-link-list">
        <a class="modal-link-row" href="{esc(author["igUrl"])}" target="_blank" rel="noopener">
          <span class="modal-link-main">
            <span class="modal-link-store">Instagram (Autorin)</span>
            <span class="modal-link-detail">{esc(author["handle"])}</span>
          </span>
          <span class="modal-link-tag">Öffnen{ICON_ARROW_UP_RIGHT}</span>
        </a>
        <a class="modal-link-row" href="{esc(podcast["igUrl"])}" target="_blank" rel="noopener">
          <span class="modal-link-main">
            <span class="modal-link-store">Instagram (Podcast)</span>
            <span class="modal-link-detail">{esc(podcast["igHandle"])}</span>
          </span>
          <span class="modal-link-tag">Öffnen{ICON_ARROW_UP_RIGHT}</span>
        </a>
        {email_row}
      </div>
    </div>
  </dialog>"""


# ============================================================================
# Page Builders
# ============================================================================

def build_home_page(data: dict[str, Any], *, today_override: str | None = None) -> str:
    root = "./"
    site = data["site"]
    author = data["author"]
    ig = data["instagramSection"]
    books = data["books"]
    featured = books[0]
    featured_released = is_book_released(featured, today_override)
    podcast = data["podcast"]
    episodes = podcast["episodes"]
    first_ep = episodes[0]
    multi_books = len(books) > 1

    facts_html = "\n".join(
        f'              <div class="hero-fact"><dt>{esc(f["dt"])}</dt><dd>{esc(f["dd"])}</dd></div>'
        for f in author["facts"]
    )
    hero_book_cta = "Zu meinen Büchern" if multi_books else "Zum Buch"

    trope_pills_html = "\n".join(
        f'              <li class="pill pill-dark">{esc(t)}</li>'
        for t in featured["homeTropes"]
    )

    ig_tags_html = "\n".join(
        f'              <li class="pill">{esc(t)}</li>'
        for t in ig["tags"]
    )

    episode_tabs_html = "\n".join(
        f"""              <button type="button" class="pod-ep-btn" role="tab" aria-selected="{"true" if idx == 0 else "false"}" tabindex="{"0" if idx == 0 else "-1"}" data-episode-index="{idx}">
                <span class="pod-ep-play-dot" aria-hidden="true">{ICON_PLAY_XS}</span>
                <span class="pod-ep-btn-main">
                  <span class="pod-ep-btn-title">{esc(ep["title"])}</span>
                  <span class="pod-ep-btn-meta">{esc(ep["date"])} · {esc(ep["tag"])}</span>
                </span>
                <span class="pod-ep-btn-dur">{esc(ep["duration"])}</span>
              </button>"""
        for idx, ep in enumerate(episodes)
    )

    # Expandable book shelf (hidden while books.length === 1; matches Figure 8)
    shelf_html = ""
    extra_modals = []
    if multi_books:
        plinths = ["#EFEAD9", "#E6EBE2", "#EAE4D3", "#E3E9E5"]
        cards = []
        for idx, b in enumerate(books):
            plinth = plinths[idx % len(plinths)]
            m_id = "preorder-modal" if idx == 0 else f"preorder-modal-{b['id']}"
            b_released = is_book_released(b, today_override)
            b_has_buy = bool(b.get("buyLinks"))
            if idx > 0 and b_has_buy:
                extra_modals.append(render_preorder_modal(b, modal_id=m_id, released=b_released))
            rel_override = b.get("releaseOverride") or ""
            date_dot = (b.get("releaseBadge") or "").replace("Ab ", "").strip()
            meta_parts = [p for p in (date_dot, b.get("publisher", "")) if p]
            shelf_btn_cur = "Kaufen" if b_released else "Vorbestellen"
            shelf_badge_hidden = " hidden" if b_released else ""
            buy_btn_html = (
                f'<button type="button" class="btn btn-gold btn-sm" data-open-dialog="{esc(m_id)}" data-text-preorder="Vorbestellen" data-text-released="Kaufen">{shelf_btn_cur}</button>'
                if b_has_buy
                else ""
            )
            cover_w = b.get("coverWidth", 1080)
            cover_h = b.get("coverHeight", 1529)
            cards.append(
                f"""          <article class="shelf-card" data-release-date="{esc(b.get("releaseDate", ""))}" data-release-override="{esc(rel_override)}">
            <a class="shelf-plinth" style="--plinth-bg: {plinth};" href="buecher/{esc(b["slug"])}/">
              <span class="shelf-badge" data-preorder-only{shelf_badge_hidden}>Vorbestellung</span>
              <span class="book-obj">
                <img src="{esc(b["coverImage"])}" alt="Buchcover {esc(b["title"])}" width="{cover_w}" height="{cover_h}" loading="lazy">
                <span class="book-spine-sheen" aria-hidden="true"></span>
              </span>
            </a>
            <div class="shelf-card-body">
              <span class="shelf-card-meta">{esc(" · ".join(meta_parts))}</span>
              <h3 class="shelf-card-title">{esc(b["title"])}</h3>
              <div class="shelf-card-actions">
                {buy_btn_html}
                <a class="shelf-detail-link" href="buecher/{esc(b["slug"])}/">Details</a>
              </div>
            </div>
          </article>"""
            )
        shelf_html = f"""
      <div class="book-shelf">
        <div class="book-shelf-head">
          <p class="eyebrow">Alle Bücher</p>
          <h3 class="book-shelf-title">Im Bücherregal</h3>
        </div>
        <div class="book-shelf-grid" data-count="{len(books)}">
{chr(10).join(cards)}
        </div>
      </div>"""

    release_override = featured.get("releaseOverride") or ""
    episodes_json = json.dumps(episodes, ensure_ascii=False).replace("</", "<\\/")
    divider_html = (
        home_treeline_svg()
        if featured.get("theme", {}).get("homeDivider", "pine-ridge") == "pine-ridge"
        else ""
    )

    home_desc = (
        site.get("descriptionReleased", site["description"])
        if featured_released
        else site["description"]
    )
    badge_rel = featured.get("releasedBadge", "Jetzt erhältlich")
    badge_cur = badge_rel if featured_released else featured["releaseBadge"]
    eyebrow_rel = featured.get("homeEyebrowReleased", featured["homeEyebrow"])
    eyebrow_cur = eyebrow_rel if featured_released else featured["homeEyebrow"]
    cta_cur = "Jetzt kaufen" if featured_released else "Jetzt vorbestellen"
    bonus_hidden = " hidden" if featured_released else ""

    base_url = site["url"].rstrip("/")
    home_url = base_url + "/"
    home_json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": f"{base_url}/#website",
                "url": home_url,
                "name": author["name"],
                "description": home_desc,
                "inLanguage": "de",
                "publisher": {"@id": f"{base_url}/#person"},
            },
            {
                "@type": "Person",
                "@id": f"{base_url}/#person",
                "name": author["name"],
                "url": home_url,
                "image": f"{base_url}/assets/img/lena-portrait.webp",
                "jobTitle": author["subtitle"],
                "description": author["lead"],
                "sameAs": [
                    author["igUrl"],
                    author["lovelybooksUrl"],
                    podcast["spotifyUrl"],
                    podcast["igUrl"],
                ],
            },
            {
                "@type": "PodcastSeries",
                "@id": f"{base_url}/#podcast",
                "name": podcast["title"],
                "url": podcast["spotifyUrl"],
                "description": podcast["description"],
                "inLanguage": "de",
                "image": f"{base_url}/assets/img/leya-cover.webp",
                "sameAs": [podcast["spotifyUrl"], podcast["igUrl"]],
            },
            *[
                {
                    "@type": "Book",
                    "@id": f'{base_url}/buecher/{b["slug"]}/#book',
                    "name": b["title"],
                    "url": f'{base_url}/buecher/{b["slug"]}/',
                    "image": f'{base_url}/{b["coverImage"]}',
                    "inLanguage": "de",
                    "genre": book_genre(b),
                    **({"datePublished": b["releaseDate"]} if b.get("releaseDate") else {}),
                    "author": {"@id": f"{base_url}/#person"},
                    "publisher": {"@type": "Organization", "name": b["publisher"]},
                }
                for b in books
            ],
        ],
    }

    head = render_head(
        title=author["pageTitle"],
        description=home_desc,
        canonical_url=home_url,
        root=root,
        site_name=author["name"],
        og_type="website",
        og_image=f"{base_url}/assets/img/lena-portrait.webp",
        og_image_alt=f'Porträt von {author["name"]}',
        json_ld=home_json_ld,
        google_verification=(site.get("googleSiteVerification") or "").strip(),
        goatcounter_url=(site.get("goatcounterUrl") or "").strip(),
    )

    featured_theme_style = book_theme_style(featured)
    featured_cover_w = featured.get("coverWidth", 1080)
    featured_cover_h = featured.get("coverHeight", 1529)
    bonus_callout_html = (
        f'\n            <p class="bonus-callout" data-preorder-only{bonus_hidden}><strong>Vorbestellbonus:</strong> {esc(featured["preorderShort"])}</p>'
        if (featured.get("preorderShort") or "").strip()
        else ""
    )
    featured_buy_btn_html = (
        f'<button type="button" class="btn btn-gold" data-open-dialog="preorder-modal" data-text-preorder="Jetzt vorbestellen" data-text-released="Jetzt kaufen">{cta_cur}</button>\n              '
        if featured.get("buyLinks")
        else ""
    )
    featured_tropes_block = (
        f'\n            <ul class="pill-list book-band-tropes" aria-label="Zentrale Tropes">\n{trope_pills_html}\n            </ul>'
        if trope_pills_html
        else ""
    )

    return f"""{head}
<body>
<div class="site-shell">
{render_header(data, root=root)}
  <main id="main">
    <!-- 1. Über mich (Author Hero) -->
    <section id="ueber-mich" class="home-hero">
      <div class="container hero-grid">
        <div class="hero-copy">
          <h1 class="hero-title">{esc(author["greeting"])}</h1>
          <p class="hero-lead">{esc(author["lead"])}</p>
          <p class="hero-bio hero-bio1">{esc(author["bio1"])}</p>
          <p class="hero-bio hero-bio2">{esc(author["bio2"])}</p>
          <dl class="hero-facts">
{facts_html}
          </dl>
          <div class="hero-actions">
            <a class="btn btn-primary" href="#buch">{hero_book_cta}{ICON_ARROW_DOWN}</a>
            <a class="btn btn-soft" href="#instagram">{ICON_INSTAGRAM}<span class="btn-label-full">{esc(author["handle"])}</span><span class="btn-label-short">Instagram</span></a>
          </div>
          <div class="hero-links">
            <a class="quiet-link" href="#podcast">{ICON_SPOTIFY}LeYa-Podcast</a>
            <a class="quiet-link" href="{esc(author["lovelybooksUrl"])}" target="_blank" rel="noopener">{ICON_BOOK}LovelyBooks</a>
            <button type="button" class="quiet-link" data-open-dialog="contact-modal">{ICON_MAIL}Kontakt</button>
          </div>
        </div>
        <div class="hero-portrait-col">
          <div class="portrait-halo">
            <div class="portrait-arch">
              <img src="assets/img/lena-portrait.webp" alt="Porträt von Lena Stanski" width="680" height="966">
            </div>
          </div>
        </div>
      </div>
      {divider_html}
    </section>

    <!-- 2. Buch (Featured Book Band) -->
    <section id="buch" class="book-band on-dark"{featured_theme_style} data-release-date="{esc(featured.get("releaseDate", ""))}" data-release-override="{esc(release_override)}">
      <div class="container">
        <div class="book-band-grid">
          <div class="book-band-visual">
            <a class="book-arch home-book-arch" href="buecher/{esc(featured["slug"])}/" aria-label="Mehr zu {esc(featured["title"])}">
              <span class="release-badge" data-text-preorder="{esc(featured["releaseBadge"])}" data-text-released="{esc(badge_rel)}">{esc(badge_cur)}</span>
              <span class="book-obj book-tilt">
                <img src="{esc(featured["coverImage"])}" alt="Buchcover von {esc(featured["title"])}" width="{featured_cover_w}" height="{featured_cover_h}">
                <span class="book-spine-sheen" aria-hidden="true"></span>
              </span>
            </a>
          </div>
          <div class="book-band-copy">
            <p class="eyebrow" data-text-preorder="{esc(featured["homeEyebrow"])}" data-text-released="{esc(eyebrow_rel)}">{esc(eyebrow_cur)}</p>
            <h2 class="book-band-title">{esc(featured["title"])}</h2>
            <p class="book-band-tagline">{esc(featured["tagline"])}</p>
            <p class="book-band-blurb">{esc(featured["shortBlurb"])}</p>{featured_tropes_block}{bonus_callout_html}
            <div class="book-band-actions">
              {featured_buy_btn_html}<a class="btn btn-outline-light" href="buecher/{esc(featured["slug"])}/">Mehr zum Buch</a>
            </div>
          </div>
        </div>{shelf_html}
      </div>
    </section>

    <!-- 3. Instagram (Follow-focused, zero Meta requests on load) -->
    <section id="instagram" class="ig-band">
      <div class="container ig-grid">
        <div class="ig-copy">
          <p class="eyebrow">{esc(ig["eyebrow"])}</p>
          <h2 class="ig-title">{esc(ig["heading"])}</h2>
          <p class="ig-body">{esc(ig["body"])}</p>
          <ul class="pill-list ig-pills" aria-label="Themen auf Instagram">
{ig_tags_html}
          </ul>
        </div>
        <div class="ig-card-col">
          <div class="ig-card">
            <div class="ig-avatar-ring">
              <img src="assets/img/lena-avatar.webp" alt="Profilbild von Lena Stanski" width="200" height="200" loading="lazy">
            </div>
            <h3 class="ig-card-name">{esc(author["name"])}</h3>
            <p class="ig-card-handle">{esc(author["handle"])}</p>
            <p class="ig-card-sub">{esc(ig["cardSubtitle"])}</p>
            <a class="btn btn-primary btn-full" href="{esc(author["igUrl"])}" target="_blank" rel="noopener">{ICON_INSTAGRAM}{esc(ig["primaryCta"])}{ICON_ARROW_UP_RIGHT}</a>
            <a class="ig-card-reels" href="{esc(author["igReelsUrl"])}" target="_blank" rel="noopener">{ICON_PLAY_XS}{esc(ig["secondaryCta"])}</a>
          </div>
        </div>
      </div>
    </section>

    <!-- 4. Podcast (LeYa – Dein Buchpodcast, 2-click Spotify DSGVO embed) -->
    <section id="podcast" class="pod-band">
      <div class="container pod-grid">
        <div class="pod-head">
          <p class="eyebrow">{esc(podcast["eyebrow"])}</p>
          <h2 class="pod-title">{esc(podcast["title"])}</h2>
          <p class="pod-desc">{esc(podcast["description"])}</p>
        </div>

        <div class="pod-card-wrap">
          <div class="pod-card">
            <div class="pod-screen on-dark">
              <div class="pod-preview" data-pod-preview>
                <div class="pod-screen-badges">
                  <span class="pod-badge">{ICON_VIDEO}Video-Podcast</span>
                  <span class="pod-badge pod-badge-spotify">{ICON_SPOTIFY}Spotify</span>
                </div>
                <div class="pod-screen-main">
                  <div class="pod-cover">
                    <img src="assets/img/leya-cover.webp" alt="Podcast-Cover {esc(podcast["title"])}" width="400" height="400" loading="lazy">
                  </div>
                  <div class="pod-screen-info">
                    <p class="pod-screen-hosts">{esc(podcast["hosts"])}</p>
                    <p class="pod-screen-num" data-pod-screen-num>{esc(first_ep["shortNum"])}</p>
                    <div class="pod-wave-row">
                      <button type="button" class="pod-play-trigger" data-pod-play aria-label="Spotify-Player für diese Folge laden">{ICON_PLAY}</button>
                      {WAVEFORM_SVG}
                    </div>
                  </div>
                </div>
                <div class="pod-progress-row" aria-hidden="true">
                  <span data-pod-progress-tag>{esc(first_ep["tag"])}</span>
                  <span class="pod-progress-track"><span class="pod-progress-fill"></span></span>
                  <span data-pod-progress-dur>{esc(first_ep["duration"])}</span>
                </div>
              </div>
              <div class="pod-embed-slot" data-pod-embed-slot hidden></div>
            </div>

            <div class="pod-card-body">
              <p class="pod-ep-eyebrow" data-pod-eyebrow>{esc(first_ep["date"])} · {esc(first_ep["tag"])}</p>
              <h3 class="pod-ep-title" data-pod-title>{esc(first_ep["title"])}</h3>
              <p class="pod-ep-summary" data-pod-summary>{esc(first_ep["summary"])}</p>
              <div class="pod-card-footer">
                <button type="button" class="btn btn-sage btn-sm" data-pod-toggle aria-pressed="false">{ICON_SPOTIFY}<span data-pod-toggle-label>Spotify-Player laden</span></button>
                <p class="pod-gdpr-note">{esc(podcast["gdprNote"])}</p>
              </div>
            </div>
          </div>
        </div>

        <div class="pod-rest">
          <div class="pod-episodes" role="tablist" aria-label="Ausgewählte Podcast-Folgen">
{episode_tabs_html}
          </div>
          <div class="pod-actions">
            <a class="btn btn-primary btn-md" href="{esc(podcast["spotifyUrl"])}" target="_blank" rel="noopener">{ICON_SPOTIFY}Auf Spotify ansehen &amp; hören{ICON_ARROW_UP_RIGHT}</a>
            <a class="btn btn-soft btn-md" href="{esc(podcast["igUrl"])}" target="_blank" rel="noopener">{ICON_INSTAGRAM}{esc(podcast["igHandle"])}</a>
          </div>
        </div>
      </div>
      <script id="podcast-episodes-data" type="application/json">{episodes_json}</script>
    </section>
  </main>
{render_footer(data, root=root)}
{render_preorder_modal(featured, released=featured_released)}
{chr(10).join(extra_modals)}
{render_contact_modal(data)}
</div>
</body>
</html>
"""


def format_book_title(title: str, italic_part: str | None) -> str:
    if italic_part and italic_part in title:
        before, after = title.split(italic_part, 1)
        italic_nbsp = esc(italic_part).replace(" ", "&nbsp;")
        return f'{esc(before)}<em class="book-title-italic">{italic_nbsp}</em>{esc(after)}'
    return esc(title)


def build_book_page(data: dict[str, Any], book: dict[str, Any], *, today_override: str | None = None) -> str:
    root = "../../"
    site = data["site"]
    author = data["author"]
    release_override = book.get("releaseOverride") or ""
    released = is_book_released(book, today_override)

    hero_location_html = (
        esc(book.get("heroLocation", ""))
        .replace("West Virginia", "West&nbsp;Virginia")
        .replace("Romantic Suspense", "Romantic&nbsp;Suspense")
    )
    price_note = (book.get("priceNote") or "").strip()
    price_note_block = (
        f'\n            <p class="book-price-note">{esc(price_note)}</p>'
        if price_note
        else ""
    )
    title_html = format_book_title(book["title"], book.get("titleItalic"))

    tropes_hero_html = "\n".join(
        f'              <li class="pill pill-dark">{esc(t)}</li>'
        for t in (book.get("homeTropes") or [])
    )
    tropes_hero_block = (
        f'\n            <ul class="pill-list book-hero-tropes" aria-label="Zentrale Tropes">\n{tropes_hero_html}\n            </ul>'
        if tropes_hero_html
        else ""
    )

    shop_buttons_html = []
    for idx, link in enumerate(book.get("buyLinks") or []):
        cls = "shop-btn-print" if idx == 0 else "shop-btn-ebook"
        detail_rel = link.get("detailReleased", link["detail"])
        detail_cur = detail_rel if released else link["detail"]
        shop_buttons_html.append(
            f"""              <a class="shop-btn {cls}" href="{esc(link["url"])}" target="_blank" rel="noopener">
                <span class="shop-btn-text">
                  <span class="shop-btn-label">{esc(link["store"])}</span>
                  <span class="shop-btn-sub" data-text-preorder="{esc(link["detail"])}" data-text-released="{esc(detail_rel)}">{esc(detail_cur)}</span>
                </span>
                {ICON_ARROW_UP_RIGHT}
              </a>"""
        )
    shop_actions_block = (
        f'\n            <div class="shop-actions">\n{chr(10).join(shop_buttons_html)}\n            </div>'
        if shop_buttons_html
        else ""
    )

    synopsis_html = []
    for para in (book.get("fullSynopsis") or [book.get("shortBlurb", "")]):
        if len(para) < 70:
            synopsis_html.append(f'            <p class="synopsis-beat">{esc(para)}</p>')
        else:
            synopsis_html.append(f'            <p>{esc(para)}</p>')

    closing_quote_block = ""
    if (book.get("closingLine") or "").strip():
        cite_html = (
            f'\n              <cite>{esc(book["closingCite"])}</cite>'
            if (book.get("closingCite") or "").strip()
            else ""
        )
        closing_quote_block = (
            f'\n            <blockquote class="closing-quote">\n'
            f'              <p>„{esc(book["closingLine"])}“</p>{cite_html}\n'
            f'            </blockquote>'
        )

    leads_html = []
    for lead in (book.get("leads") or []):
        tone_cls = " lead-card-sage" if lead.get("tone") == "sage" else ""
        leads_html.append(
            f"""            <article class="lead-card{tone_cls}">
              <p class="lead-role">{esc(lead["role"])}</p>
              <h4 class="lead-name">{esc(lead["name"])}</h4>
              <p class="lead-text">{esc(lead["text"])}</p>
            </article>"""
        )
    leads_block = (
        f"""
          <div class="book-block">
            <p class="eyebrow">Dual POV</p>
            <h3 class="book-sub-heading">Zwei Perspektiven</h3>
            <div class="leads-grid">
{chr(10).join(leads_html)}
            </div>
          </div>"""
        if leads_html
        else ""
    )

    trope_groups_html = []
    for grp in (book.get("tropeGroups") or []):
        items = "\n".join(f'                <li class="pill">{esc(it)}</li>' for it in grp["items"])
        trope_groups_html.append(
            f"""            <div class="trope-group-card">
              <h4 class="trope-group-title">{esc(grp["title"])}</h4>
              <ul class="pill-list">
{items}
              </ul>
            </div>"""
        )
    tropes_block = (
        f"""
          <div class="book-block">
            <p class="eyebrow">Auf einen Blick</p>
            <h3 class="book-sub-heading">Tropes &amp; Themen</h3>
            <div class="tropes-groups">
{chr(10).join(trope_groups_html)}
            </div>
          </div>"""
        if trope_groups_html
        else ""
    )

    content_note_block = ""
    if (book.get("contentNote") or "").strip():
        summary_text = book.get("contentNoteSummary") or "Hinweis zu sensiblen Inhalten (aufklappen)"
        content_note_block = f"""
          <div class="book-block">
            <details id="inhaltshinweis" class="content-note">
              <summary>{esc(summary_text)}</summary>
              <p>{esc(book["contentNote"])}</p>
            </details>
          </div>"""

    specs_rows = []
    for s in (book.get("specs") or []):
        dt_rel = s.get("dtReleased")
        if dt_rel:
            dt_cur = dt_rel if released else s["dt"]
            dt_html = f'<dt data-text-preorder="{esc(s["dt"])}" data-text-released="{esc(dt_rel)}">{esc(dt_cur)}</dt>'
        else:
            dt_html = f'<dt>{esc(s["dt"])}</dt>'
        specs_rows.append(f'              <div class="specs-item">{dt_html}<dd>{esc(s["dd"])}</dd></div>')
    specs_html = "\n".join(specs_rows)

    tropes_img = (book.get("tropesImage") or "").strip()
    lb = book.get("tropesLightbox") or {}
    tropes_card_html = ""
    lightbox_html = ""
    if tropes_img and lb:
        slides_json = json.dumps(
            [
                {
                    "src": f"{root}{tropes_img}",
                    "alt": f"Tropes-Grafik zu {book['title']} ({book['publisher']})",
                    "caption": lb.get("caption", ""),
                },
                {
                    "src": f"{root}{book['coverImage']}",
                    "alt": f"Buchcover von {book['title']}",
                    "caption": lb.get("slide2Note", book["title"]),
                },
            ],
            ensure_ascii=False,
        ).replace("</", "<\\/")
        tropes_card_html = f"""
          <button type="button" class="tropes-card-btn" data-open-lightbox="0">
            <span class="tropes-graphic-frame">
              <img src="{root}{esc(tropes_img)}" alt="Tropes-Grafik zu {esc(book["title"])}" width="399" height="501" loading="lazy">
            </span>
            <span class="tropes-card-caption">
              <span>Tropes-Grafik vergrößern</span>
              {ICON_EXPAND}
            </span>
          </button>"""
        lightbox_html = f"""
  <!-- Standalone 2-Slide Tropes Lightbox -->
  <dialog id="tropes-lightbox" class="lightbox-dialog" role="dialog" aria-modal="true" aria-labelledby="lightbox-title">
    <div class="lightbox-inner">
      <div class="lightbox-media">
        <span class="lightbox-counter">{ICON_LAYERS}<span data-lightbox-counter>1 / 2</span></span>
        <div class="lightbox-stage">
          <img src="{root}{esc(tropes_img)}" alt="Tropes-Grafik zu {esc(book["title"])}" data-lightbox-img>
        </div>
        <button type="button" class="lightbox-nav lightbox-prev" data-lightbox-prev aria-label="Vorheriges Bild">{ICON_CHEVRON_LEFT}</button>
        <button type="button" class="lightbox-nav lightbox-next" data-lightbox-next aria-label="Nächstes Bild">{ICON_CHEVRON_RIGHT}</button>
      </div>
      <div class="lightbox-info">
        <div class="lightbox-head">
          <div class="lightbox-author">
            <div class="mini-avatar">
              <img src="{root}assets/img/lena-avatar.webp" alt="Lena Stanski" width="200" height="200">
            </div>
            <div>
              <p class="lightbox-handle">{esc(author["handle"])}</p>
              <p class="lightbox-credit">{esc(lb.get("credit", ""))}</p>
            </div>
          </div>
          <button type="button" class="dialog-close" data-close-dialog aria-label="Ansicht schließen">{ICON_CLOSE}</button>
        </div>
        <h2 id="lightbox-title" class="lightbox-title">{esc(lb.get("title", book["title"]))}</h2>
        <p class="lightbox-caption" data-lightbox-caption>{esc(lb.get("caption", ""))}</p>
        <div class="lightbox-dots" role="tablist" aria-label="Bildauswahl">
          <button type="button" class="lightbox-dot" role="tab" aria-selected="true" aria-label="Tropes-Grafik" data-lightbox-dot="0"></button>
          <button type="button" class="lightbox-dot" role="tab" aria-selected="false" aria-label="Buchcover" data-lightbox-dot="1"></button>
        </div>
        <div class="lightbox-footer">
          <a class="btn btn-primary btn-md btn-full" href="{esc(author["igUrl"])}" target="_blank" rel="noopener">Auf Instagram ansehen{ICON_ARROW_UP_RIGHT}</a>
          <p class="lightbox-disclaimer">{esc(lb.get("disclaimer", ""))}</p>
        </div>
      </div>
    </div>
    <script id="lightbox-slides-data" type="application/json">{slides_json}</script>
  </dialog>"""

    divider = (
        book_horizon_html()
        if book.get("theme", {}).get("bookDivider", "none") == "pine-ridge-academy"
        else ""
    )

    book_desc = (
        book.get("metaDescriptionReleased", book.get("metaDescription", book["shortBlurb"]))
        if released
        else book.get("metaDescription", book["shortBlurb"])
    )
    chip_rel = book.get("heroChipReleased", "Jetzt erhältlich")
    chip_cur = chip_rel if released else book.get("heroChip", book.get("releaseBadge", ""))
    bonus_hidden = " hidden" if released else ""
    bonus_sidebar_html = (
        f"""          <div class="sidebar-card bonus-sidebar-card" data-preorder-only{bonus_hidden}>
            <div class="bonus-card-head">
              <div class="mini-avatar">
                <img src="{root}assets/img/lena-avatar.webp" alt="Lena Stanski" width="200" height="200" loading="lazy">
              </div>
              <p class="eyebrow">Vorbestellbonus</p>
            </div>
            <p class="bonus-card-text">{esc(book["preorderFull"])}</p>
          </div>"""
        if (book.get("preorderFull") or "").strip()
        else ""
    )
    age_link_html = (
        f'\n              <a class="book-age-link" href="#inhaltshinweis">{esc(book["heroAgeLink"])}</a>'
        if (book.get("heroAgeLink") or "").strip() and (book.get("contentNote") or "").strip()
        else ""
    )
    location_html = (
        f'\n            <p class="eyebrow book-location">{hero_location_html}</p>'
        if hero_location_html
        else ""
    )
    specs_card_html = (
        f"""
          <div class="sidebar-card">
            <p class="eyebrow">Produktdetails</p>
            <dl class="specs-dl">
{specs_html}
            </dl>
          </div>"""
        if specs_html
        else ""
    )

    base_url = site["url"].rstrip("/")
    book_url = f'{base_url}/buecher/{book["slug"]}/'
    book_img_url = f'{base_url}/{book["coverImage"]}'
    product_url = book["buyLinks"][0]["url"].split("?", 1)[0] if book.get("buyLinks") else ""
    pub_url = book_publisher_url(book)
    pages_num = book_pages(book)
    work_examples = []
    for idx, link in enumerate(book.get("buyLinks") or []):
        work_examples.append(
            {
                "@type": "Book",
                "bookFormat": "https://schema.org/Paperback" if idx == 0 else "https://schema.org/EBook",
                "name": f'{book["title"]} ({link["store"]})',
                "url": link["url"],
                "inLanguage": "de",
            }
        )
    publisher_ld: dict[str, Any] = {"@type": "Organization", "name": book["publisher"]}
    if pub_url:
        publisher_ld["url"] = pub_url
    book_ld_node: dict[str, Any] = {
        "@type": "Book",
        "@id": f"{book_url}#book",
        "name": book["title"],
        "url": book_url,
        "image": book_img_url,
        "description": book_desc,
        "inLanguage": "de",
        "genre": book_genre(book),
        "author": {
            "@type": "Person",
            "@id": f"{base_url}/#person",
            "name": author["name"],
            "url": f"{base_url}/",
        },
        "publisher": publisher_ld,
    }
    if book.get("releaseDate"):
        book_ld_node["datePublished"] = book["releaseDate"]
    if pages_num is not None:
        book_ld_node["numberOfPages"] = pages_num
    if product_url:
        book_ld_node["sameAs"] = product_url
    if work_examples:
        book_ld_node["workExample"] = work_examples

    book_json_ld: dict[str, Any] = {
        "@context": "https://schema.org",
        "@graph": [
            book_ld_node,
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": 1,
                        "name": "Startseite",
                        "item": f"{base_url}/",
                    },
                    {
                        "@type": "ListItem",
                        "position": 2,
                        "name": book["title"],
                        "item": book_url,
                    },
                ],
            },
        ],
    }

    head = render_head(
        title=book.get("pageTitle", f'{book["title"]} – {author["name"]}'),
        description=book_desc,
        canonical_url=book_url,
        root=root,
        site_name=author["name"],
        og_type="book",
        og_image=book_img_url,
        og_image_alt=f'Buchcover von {book["title"]}',
        json_ld=book_json_ld,
        goatcounter_url=(site.get("goatcounterUrl") or "").strip(),
        extra_css=["assets/css/book.css"],
    )

    page_theme_style = book_theme_style(book)
    cover_w = book.get("coverWidth", 1080)
    cover_h = book.get("coverHeight", 1529)

    return f"""{head}
<body>
<div class="site-shell"{page_theme_style} data-release-date="{esc(book.get("releaseDate", ""))}" data-release-override="{esc(release_override)}">
{render_header(data, root=root, active="book")}
  <main id="main">
    <!-- Book Hero -->
    <section class="book-hero on-dark">
      <div class="container">
        <a class="back-link" href="{root}">{ICON_ARROW_LEFT}Zurück zur Startseite</a>
        <div class="book-hero-grid">
          <div class="book-hero-visual">
            <div class="book-arch book-page-arch">
              <span class="book-obj">
                <img src="{root}{esc(book["coverImage"])}" alt="Buchcover von {esc(book["title"])}" width="{cover_w}" height="{cover_h}">
                <span class="book-spine-sheen" aria-hidden="true"></span>
              </span>
            </div>
          </div>

          <div class="book-hero-copy">
            <div class="book-status-row">
              <span class="book-chip" data-text-preorder="{esc(book.get("heroChip", ""))}" data-text-released="{esc(chip_rel)}">{esc(chip_cur)}</span>{age_link_html}
            </div>{location_html}
            <h1 class="book-page-title">{title_html}</h1>
            <p class="book-page-tagline">{esc(book.get("tagline", ""))}</p>{tropes_hero_block}{shop_actions_block}{price_note_block}
          </div>
        </div>
      </div>
      {divider}
    </section>

    <!-- Book Body -->
    <section class="book-body">
      <div class="container book-body-grid">
        <div class="book-main-col">
          <div class="book-block">
            <p class="eyebrow">Die Geschichte</p>
            <h2 class="book-section-heading">Klappentext</h2>
            <div class="synopsis-prose">
{chr(10).join(synopsis_html)}
            </div>{closing_quote_block}
          </div>{leads_block}{tropes_block}{content_note_block}
        </div>

        <aside class="book-sidebar" aria-label="Buchdetails und Vorbestellbonus">
{bonus_sidebar_html}{tropes_card_html}{specs_card_html}
        </aside>
      </div>
    </section>
  </main>
{render_footer(data, root=root)}{lightbox_html}
</div>
</body>
</html>
"""


def build_legal_page(data: dict[str, Any]) -> str:
    root = "../"
    site = data["site"]
    author = data["author"]
    email_html = (
        f'<a href="mailto:{esc(author["email"])}">{esc(author["email"])}</a>'
        if author.get("email")
        else '<span class="placeholder-chip">[wird ergänzt]</span>'
    )

    base_url = site["url"].rstrip("/")
    legal_url = f"{base_url}/impressum/"
    legal_json_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Startseite", "item": f"{base_url}/"},
            {"@type": "ListItem", "position": 2, "name": "Impressum & Datenschutz", "item": legal_url},
        ],
    }

    head = render_head(
        title=site["legalPageTitle"],
        description=site["legalDescription"],
        canonical_url=legal_url,
        root=root,
        site_name=author["name"],
        og_image=f"{base_url}/assets/img/lena-portrait.webp",
        og_image_alt=f'Porträt von {author["name"]}',
        json_ld=legal_json_ld,
        goatcounter_url=(site.get("goatcounterUrl") or "").strip(),
    )

    return f"""{head}
<body>
<div class="site-shell">
{render_header(data, root=root)}
  <main id="main" class="legal-main">
    <div class="container">
      <div class="legal-header">
        <a class="back-link" href="{root}">{ICON_ARROW_LEFT}Zurück zur Startseite</a>
        <p class="eyebrow">Rechtliches</p>
        <h1 class="legal-title">Impressum &amp; Datenschutz</h1>
        <div class="legal-jumps">
          <a class="legal-jump-link" href="#impressum">Zum Impressum</a>
          <a class="legal-jump-link" href="#datenschutz">Zur Datenschutzerklärung</a>
        </div>
      </div>

      <div class="legal-grid">
        <div class="legal-col">
          <section id="impressum" class="legal-card" aria-labelledby="impressum-heading">
            <h2 id="impressum-heading">Impressum</h2>
            <h3>Angaben gemäß § 5 DDG</h3>
            <p>Lena Stanski<br>45130 Essen, Deutschland</p>
            <h3>Kontakt</h3>
            <p>E-Mail: {email_html}</p>
            <h3>Verantwortlich für den Inhalt (§ 18 Abs. 2 MStV)</h3>
            <p>Lena Stanski<br>45130 Essen, Deutschland</p>
            <h3>Verlag &amp; Buchanfragen</h3>
            <p><em>Sunlight on the Trigger</em> erscheint beim Poppy Verlag (<a href="https://poppy-verlag.de/products/sunlight-on-the-trigger" target="_blank" rel="noopener">poppy-verlag.de</a>). Bestellungen und Kaufverträge erfolgen ausschließlich über den verlinkten Shop des Verlags, nicht über diese Website.</p>
          </section>

          <section class="legal-card" aria-labelledby="hinweise-heading">
            <h2 id="hinweise-heading">Hinweise &amp; Urheberrecht</h2>
            <h3>Haftung für externe Links</h3>
            <p>Diese Website enthält Links zu externen Websites Dritter, auf deren Inhalte ich keinen Einfluss habe. Für die Inhalte der verlinkten Seiten ist stets der jeweilige Anbieter oder Betreiber verantwortlich. Bei Bekanntwerden von Rechtsverletzungen werden entsprechende Links umgehend entfernt.</p>
            <h3>Urheberrecht &amp; Bildnachweise</h3>
            <p>Die auf dieser Website veröffentlichten eigenen Texte, Fotos und Grafiken unterliegen dem deutschen Urheberrecht. Eine Vervielfältigung oder Nutzung außerhalb der gesetzlichen Grenzen bedarf der vorherigen Zustimmung. Buchcover und zugehörige Buchgrafiken zu <em>Sunlight on the Trigger</em> stammen vom Poppy Verlag bzw. werden mit entsprechender Lizenz genutzt; die Rechte am Podcast-Cover von <em>LeYa – Dein Buchpodcast</em> liegen bei den jeweiligen Rechteinhaber:innen.</p>
          </section>
        </div>

        <section id="datenschutz" class="legal-card" aria-labelledby="datenschutz-heading">
          <h2 id="datenschutz-heading">Datenschutzerklärung</h2>
          <span class="legal-status">Stand: Dezember 2026</span>
          <p>Diese Website ist als schlanke, statische Seite aufgebaut. Beim Besuch werden keine eigenen Cookies gesetzt und keine externen Schriftarten oder Social-Media-Feeds geladen.</p>

          <h3>1. Verantwortliche Stelle</h3>
          <p>Verantwortlich im Sinne der Datenschutz-Grundverordnung (DSGVO) ist:</p>
          <p>Lena Stanski<br>45130 Essen, Deutschland<br>E-Mail: {email_html}</p>

          <h3>2. Hosting über GitHub Pages &amp; Server-Logs</h3>
          <p>Diese Website wird über <strong>GitHub Pages</strong> (github.io) bereitgestellt, einen Dienst der GitHub, Inc., 88 Colin P. Kelly Jr. St., San Francisco, CA 94107, USA (in der EU: GitHub B.V., Prins Bernhardplein 200, 1097 JB Amsterdam, Niederlande).</p>
          <p>Beim Aufruf einer GitHub-Pages-Seite protokolliert und speichert GitHub laut eigener Dokumentation die IP-Adresse der Besucher:innen zu Sicherheitszwecken – unabhängig davon, ob du bei GitHub angemeldet bist oder nicht. Technisch bedingt übermittelt dein Browser beim Laden einer Webseite zudem übliche Verbindungsdaten (wie aufgerufene Seite, Datum und Uhrzeit, Browsertyp, Betriebssystem und ggf. die zuvor besuchte Seite). Ich selbst werte diese Protokolldaten nicht aus.</p>
          <p>Rechtsgrundlage für das Hosting ist Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an einer sicheren, stabilen und zuverlässigen Bereitstellung dieser Website).</p>
          <p>GitHub kann Daten auch in den USA und weiteren Ländern verarbeiten. Laut eigener Datenschutzerklärung ist GitHub nach dem EU-U.S. Data Privacy Framework (EU-U.S. DPF) zertifiziert (Art. 45 DSGVO) und stützt Übermittlungen in Länder ohne Angemessenheitsbeschluss im Übrigen in der Regel auf EU-Standardvertragsklauseln (Art. 46 Abs. 2 lit. c DSGVO). Weitere Informationen findest du in der <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="noopener">Datenschutzerklärung von GitHub</a> sowie in den <a href="https://docs.github.com/en/pages/getting-started-with-github-pages/about-github-pages" target="_blank" rel="noopener">Hinweisen zu GitHub Pages</a>.</p>

          <h3>3. SSL-/TLS-Verschlüsselung</h3>
          <p>Diese Seite wird über eine verschlüsselte HTTPS-Verbindung ausgeliefert, damit übertragene Daten beim Abruf vor dem Mitlesen durch Dritte geschützt sind.</p>

          <h3>4. Cookies, lokale Schriftarten &amp; Reichweitenmessung (GoatCounter)</h3>
          <p>Diese Website setzt selbst keine Cookies und verwendet keine Werbedienste. Alle verwendeten Schriftarten und Bilder werden direkt zusammen mit dieser Website ausgeliefert; es findet keine Verbindung zu Google Fonts oder anderen externen Schriftservern statt.</p>
          <p>Zur datensparsamen statistischen Auswertung der Seitenaufrufe nutzt diese Website den Open-Source-Dienst <strong>GoatCounter</strong> (Betreiber: Martin Tournoij, Irland; Serverstandorte innerhalb der EU bei Hetzner in Deutschland und Finnland). Dabei werden ausschließlich aggregierte Nutzungsdaten wie aufgerufene Seite, Referrer (z. B. Suchmaschine oder Instagram), ungefähre Region/Land, Browsertyp und Bildschirmgröße erfasst. GoatCounter setzt keine Cookies, nutzt keinen lokalen Browserspeicher und erstellt keine personenbezogenen oder websiteübergreifenden Nutzungsprofile.</p>
          <p>Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an einer datensparsamen Reichweitenmessung und Verbesserung dieses Webangebots). Weitere Informationen findest du in den <a href="https://www.goatcounter.com/help/privacy" target="_blank" rel="noopener">Datenschutzhinweisen von GoatCounter</a>.</p>

          <h3>5. Kontaktaufnahme per E-Mail</h3>
          <p>Wenn du mir per E-Mail schreibst, verarbeite ich deine E-Mail-Adresse sowie die von dir übermittelten Angaben ausschließlich, um deine Anfrage zu bearbeiten und zu beantworten. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an der Beantwortung von Anfragen) bzw. Art. 6 Abs. 1 lit. b DSGVO, sofern es um vorvertragliche oder vertragliche Anliegen wie Kooperationen geht. Deine Angaben werden gelöscht, sobald die Anfrage abschließend erledigt ist und keine gesetzlichen Aufbewahrungspflichten entgegenstehen.</p>

          <h3>6. Spotify-Podcast (2-Klick-Lösung)</h3>
          <p>Für den Podcast <em>LeYa – Dein Buchpodcast</em> wird standardmäßig nur eine lokale Vorschau angezeigt; beim Seitenaufruf fließen keine Daten an Spotify. Erst wenn du aktiv auf „Spotify-Player laden“ klickst, wird der Player von <strong>Spotify AB</strong>, Regeringsgatan 19, SE-111 53 Stockholm, Schweden, eingebunden.</p>
          <p>Dabei kann Spotify deine IP-Adresse und technische Browserdaten erhalten, Cookies oder ähnliche Technologien einsetzen und – falls du bei Spotify angemeldet bist – den Abruf deinem Konto zuordnen. Rechtsgrundlage ist deine Einwilligung (Art. 6 Abs. 1 lit. a DSGVO sowie § 25 Abs. 1 TDDDG). Die Einwilligung wird nicht dauerhaft gespeichert: Beim Wechsel zurück zur Vorschau oder beim Neuladen der Seite wird der Player wieder entfernt. Bereits von Spotify gesetzte Cookies kannst du in deinem Browser löschen. Weitere Infos stehen in der <a href="https://www.spotify.com/de/legal/privacy-policy/" target="_blank" rel="noopener">Datenschutzrichtlinie von Spotify</a>.</p>

          <h3>7. Instagram &amp; externe Links</h3>
          <p>Auf dieser Website sind keine Instagram-Feeds oder Social-Media-Plugins eingebettet. Alle Verweise auf Instagram, den Poppy Verlag, LovelyBooks und Spotify sind einfache externe Links. Eine Verbindung zum jeweiligen Anbieter (etwa Meta bei Instagram) entsteht erst, wenn du einen Link aktiv anklickst. Ab diesem Zeitpunkt gilt die Datenschutzerklärung des jeweiligen Anbieters.</p>

          <h3>8. Deine Rechte</h3>
          <p>Soweit personenbezogene Daten von dir verarbeitet werden, stehen dir nach der DSGVO folgende Rechte zu:</p>
          <ul>
            <li><strong>Auskunft</strong> über die verarbeiteten Daten (Art. 15 DSGVO)</li>
            <li><strong>Berichtigung</strong> unrichtiger oder unvollständiger Daten (Art. 16 DSGVO)</li>
            <li><strong>Löschung</strong> deiner Daten (Art. 17 DSGVO)</li>
            <li><strong>Einschränkung</strong> der Verarbeitung (Art. 18 DSGVO)</li>
            <li><strong>Datenübertragbarkeit</strong> (Art. 20 DSGVO)</li>
            <li><strong>Widerruf</strong> einer erteilten Einwilligung jederzeit mit Wirkung für die Zukunft (Art. 7 Abs. 3 DSGVO)</li>
          </ul>
          <div class="legal-objection">
            <strong>Widerspruchsrecht (Art. 21 DSGVO):</strong> Soweit deine Daten auf Grundlage von Art. 6 Abs. 1 lit. f DSGVO verarbeitet werden, hast du das Recht, aus Gründen, die sich aus deiner besonderen Situation ergeben, jederzeit Widerspruch gegen diese Verarbeitung einzulegen.
          </div>

          <h3>9. Beschwerderecht bei einer Aufsichtsbehörde</h3>
          <p>Du hast gemäß Art. 77 DSGVO das Recht, dich bei einer Datenschutz-Aufsichtsbehörde zu beschweren, insbesondere in dem Mitgliedstaat deines gewöhnlichen Aufenthaltsorts, deines Arbeitsplatzes oder des Orts des mutmaßlichen Verstoßes. Für Nordrhein-Westfalen zuständig ist die <strong>Landesbeauftragte für Datenschutz und Informationsfreiheit Nordrhein-Westfalen (LDI NRW)</strong>, Düsseldorf (<a href="https://www.ldi.nrw.de/" target="_blank" rel="noopener">ldi.nrw.de</a>).</p>
        </section>
      </div>
    </div>
  </main>
{render_footer(data, root=root)}
</div>
</body>
</html>
"""


def build_404_page(data: dict[str, Any]) -> str:
    root = "/"
    site = data["site"]
    author = data["author"]
    featured = data["books"][0]
    head = render_head(
        title=f'Seite nicht gefunden – {author["name"]}',
        description="Die angeforderte Seite wurde leider nicht gefunden.",
        canonical_url=f'{site["url"].rstrip("/")}/404.html',
        root=root,
        site_name=author["name"],
        noindex=True,
    )
    return f"""{head}
<body>
<div class="site-shell">
{render_header(data, root=root)}
  <main id="main" class="notfound-main">
    <div class="container">
      <div class="notfound-card">
        <p class="eyebrow">404</p>
        <h1 class="notfound-title">Diese Seite existiert nicht.</h1>
        <p class="notfound-body">Vielleicht hat sich ein Link verschoben – zurück auf der Startseite findest du alles zu mir, meinem Debütroman und dem Podcast.</p>
        <div class="notfound-actions">
          <a class="btn btn-primary" href="/">Zur Startseite</a>
          <a class="btn btn-soft" href="/buecher/{esc(featured["slug"])}/">{esc(featured["title"])}</a>
        </div>
      </div>
    </div>
  </main>
{render_footer(data, root=root)}
</div>
</body>
</html>
"""


def parse_existing_sitemap_lastmods(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    out: dict[str, str] = {}
    for block in re.findall(r"<url>(.*?)</url>", text, re.S):
        loc_m = re.search(r"<loc>(.*?)</loc>", block)
        mod_m = re.search(r"<lastmod>(.*?)</lastmod>", block)
        if loc_m and mod_m:
            out[html.unescape(loc_m.group(1).strip())] = mod_m.group(1).strip()
    return out


def build_sitemap(
    data: dict[str, Any],
    *,
    changed_urls: set[str],
    existing_lastmods: dict[str, str],
    today_iso: str,
) -> str:
    base = data["site"]["url"].rstrip("/")
    urls = [f"{base}/"]
    for b in data["books"]:
        urls.append(f'{base}/buecher/{b["slug"]}/')
    urls.append(f"{base}/impressum/")
    entries = []
    for u in urls:
        lastmod = today_iso if (u in changed_urls or u not in existing_lastmods) else existing_lastmods[u]
        entries.append(f"  <url>\n    <loc>{esc(u)}</loc>\n    <lastmod>{esc(lastmod)}</lastmod>\n  </url>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'{chr(10).join(entries)}\n'
        "</urlset>\n"
    )


def write_if_changed(path: Path, content: str) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.write_text(content, encoding="utf-8")
    return True


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    base = data["site"]["url"].rstrip("/")
    today_iso = today_berlin_iso()
    sitemap_path = ROOT_DIR / "sitemap.xml"
    existing_lastmods = parse_existing_sitemap_lastmods(sitemap_path)
    changed_urls: set[str] = set()

    if write_if_changed(ROOT_DIR / "index.html", build_home_page(data)):
        changed_urls.add(f"{base}/")

    for book in data["books"]:
        book_path = ROOT_DIR / "buecher" / book["slug"] / "index.html"
        if write_if_changed(book_path, build_book_page(data, book)):
            changed_urls.add(f'{base}/buecher/{book["slug"]}/')

    if write_if_changed(ROOT_DIR / "impressum" / "index.html", build_legal_page(data)):
        changed_urls.add(f"{base}/impressum/")

    write_if_changed(ROOT_DIR / "404.html", build_404_page(data))
    write_if_changed(
        sitemap_path,
        build_sitemap(
            data,
            changed_urls=changed_urls,
            existing_lastmods=existing_lastmods,
            today_iso=today_iso,
        ),
    )

    print("Built static site successfully:")
    print("  - index.html")
    for book in data["books"]:
        print(f"  - buecher/{book['slug']}/index.html")
    print("  - impressum/index.html")
    print("  - 404.html")
    print("  - sitemap.xml")


if __name__ == "__main__":
    main()
