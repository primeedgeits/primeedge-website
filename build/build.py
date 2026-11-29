#!/usr/bin/env python3
"""Build the static site.

Each file in build/pages/ holds the <main> content of one page plus a small
header block. This script wraps it in the shared <head>, header, loader and
footer and writes the finished page to the repository root, where GitHub Pages
serves it.

    python3 build/build.py

Edit the files in build/pages/ (or the shared parts below), then run the
script again and commit the regenerated .html files. Python 3.8+, no packages.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = Path(__file__).resolve().parent / "pages"

SITE_URL = "https://primeedge.in/"          # change if the site lives on another domain
COMPANY = "Prime Edge Info Solutions Pvt Ltd"
PHONE = "+91 44 4276 9950"
PHONE_LINK = "+914442769950"
EMAIL = "info@primeedge.in"
ADDRESS = "No. 36, 4th Floor, GRR Business Centre, Vaidhyaraman Street, T. Nagar, Chennai – 600 017"
VERSION = "6"                                # bump to make browsers fetch new CSS/JS

# --------------------------------------------------------------------------- icons
ICONS = {
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "chev-right": '<path d="m9 6 6 6-6 6"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "pin": '<path d="M12 22s7-6.2 7-12a7 7 0 1 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>',
    "video": '<rect x="2.5" y="6" width="13" height="12" rx="2"/><path d="m15.5 10 6-3.5v11l-6-3.5"/>',
    "cpu": '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/><path d="M9 2.5V6M15 2.5V6M9 18v3.5M15 18v3.5M2.5 9H6M2.5 15H6M18 9h3.5M18 15h3.5"/>',
    "shield": '<path d="M12 2.5 4.5 5.5v6c0 4.6 3.2 8.6 7.5 10 4.3-1.4 7.5-5.4 7.5-10v-6z"/><path d="m8.8 12 2.3 2.3 4.4-4.6"/>',
    "bus": '<rect x="4" y="3" width="16" height="15" rx="3"/><path d="M4 11h16M8 18v2.5M16 18v2.5M7.5 14.5h.01M16.5 14.5h.01M9 6.5h6"/>',
    "truck": '<path d="M2.5 6.5h11v9h-11zM13.5 9.5h4l3 3.2v2.8h-7"/><circle cx="6.5" cy="17" r="2"/><circle cx="17" cy="17" r="2"/>',
    "city": '<path d="M3 21h18M5 21V9l5-3v15M10 21V4l6 3v14M16 21v-9l4 2v7"/><path d="M7 12h1M7 15h1M12.5 9h1M12.5 12h1M12.5 15h1"/>',
    "school": '<path d="m2 9 10-5 10 5-10 5z"/><path d="M6 11v5c0 1.5 2.7 3 6 3s6-1.5 6-3v-5M22 9v6"/>',
    "route": '<circle cx="6" cy="19" r="2.5"/><circle cx="18" cy="5" r="2.5"/><path d="M8.5 19H17a3.5 3.5 0 0 0 0-7H7a3.5 3.5 0 0 1 0-7h8.5"/>',
    "wifi": '<path d="M5 12.5a10 10 0 0 1 14 0M8 15.5a6 6 0 0 1 8 0M2 9.5a14 14 0 0 1 20 0"/><circle cx="12" cy="19" r="1.2"/>',
    "gauge": '<path d="M12 14l4-4"/><path d="M3.5 18a9.5 9.5 0 1 1 17 0"/><circle cx="12" cy="14" r="1.5"/>',
    "bell": '<path d="M6 16v-5a6 6 0 1 1 12 0v5l1.5 2h-15z"/><path d="M10 21h4"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "eye-off": '<path d="M3 3l18 18M10.6 5.1A10.5 10.5 0 0 1 12 5c6.4 0 10 7 10 7a17 17 0 0 1-3.2 4M6.5 6.6C3.7 8.3 2 12 2 12s3.6 7 10 7a9.7 9.7 0 0 0 5.3-1.6"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "user-x": '<circle cx="10" cy="8" r="4"/><path d="M3 21a7 7 0 0 1 12.5-4.3M17 14l4 4M21 14l-4 4"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6.5 6.5 0 0 1 3.5 6"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/>',
    "cloud": '<path d="M7 18a4.5 4.5 0 0 1-.6-9A6 6 0 0 1 18 9.5a4.3 4.3 0 0 1-.5 8.5z"/>',
    "phone": '<path d="M5 3h3.5l1.8 4.5-2.3 1.4a11 11 0 0 0 7.1 7.1l1.4-2.3L21 15.5V19a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v3M12 18.5v3M4.6 4.6l2.1 2.1M17.3 17.3l2.1 2.1M2.5 12h3M18.5 12h3M4.6 19.4l2.1-2.1M17.3 6.7l2.1-2.1"/>',
    "tool": '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
    "rocket": '<path d="M12 15l-3-3c1-4 4-8.5 10-9.5-.9 6-5.5 9-9.5 10z"/><path d="M9 12H5l2.5-3.5H11M12 15v4l3.5-2.5V13M6.5 16.5C5 17.5 4.5 19.5 4.5 19.5s2-.5 3-2"/>',
    "sparkles": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
    "lock": '<rect x="4.5" y="10.5" width="15" height="10.5" rx="2"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/>',
    "server": '<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01"/>',
    "storage": '<path d="M7 3h8l4 4v13a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z"/><path d="M10 7v3M13 7v3M16 8v2"/>',
    "mobile": '<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M11 18.5h2"/>',
    "no-phone": '<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M3 3l18 18"/>',
    "link": '<path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/>',
    "factory": '<path d="M3 21V10l5 3v-3l5 3v-3l5 3V4h3v17z"/><path d="M7 17h2M11 17h2M15 17h2"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "activity": '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
    "zap": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "orbit": '<circle cx="12" cy="12" r="3"/><path d="M3 12a9 9 0 0 1 15.5-6.2M21 12a9 9 0 0 1-15.5 6.2"/><path d="M18.5 2.5v3.3h-3.3M5.5 21.5v-3.3h3.3"/>',
    "moon": '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',
    "coffee": '<path d="M4 9h12v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M16 10.5h1.5a2.5 2.5 0 0 1 0 5H16M8 2.5v3M12 2.5v3"/>',
    "no-smoke": '<circle cx="12" cy="12" r="9"/><path d="M5.6 5.6l12.8 12.8M7 13h7M16 13h1"/>',
    "alert": '<path d="M12 3 2 20h20z"/><path d="M12 10v4M12 17h.01"/>',
    "car": '<path d="M5 17h14v-4l-2-5H7l-2 5z"/><path d="M5 13h14"/><circle cx="8" cy="15" r=".8"/><circle cx="16" cy="15" r=".8"/><path d="M6 17v2.5M18 17v2.5"/>',
    "walk": '<circle cx="13" cy="4.5" r="2"/><path d="M10 21l2-6 3 3v3M12 15l-1.5-6 3.5-1 3 4M10.5 9 7 11v3"/>',
    "lane": '<path d="M6 21 9 3M18 21 15 3M12 5v2M12 11v2M12 17v2"/>',
    "timer": '<circle cx="12" cy="13.5" r="7.5"/><path d="M12 9.5v4l2.5 1.5M9.5 2.5h5"/>',
    "sign": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5.5"/>',
    "parking": '<rect x="3.5" y="3.5" width="17" height="17" rx="3"/><path d="M9.5 17V7h3.5a3 3 0 0 1 0 6H9.5"/>',
    "play": '<circle cx="12" cy="12" r="9"/><path d="M10 8.5v7l5.5-3.5z"/>',
    "cam-off": '<path d="M3 3l18 18"/><path d="M15.5 10l6-3.5v11l-2.5-1.5M14 18H4.5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h1"/>',
    "dashboard": '<rect x="3" y="3" width="7.5" height="9" rx="1.5"/><rect x="13.5" y="3" width="7.5" height="5" rx="1.5"/><rect x="13.5" y="11" width="7.5" height="10" rx="1.5"/><rect x="3" y="15" width="7.5" height="6" rx="1.5"/>',
    "file": '<path d="M14 2.5H6.5A1.5 1.5 0 0 0 5 4v16a1.5 1.5 0 0 0 1.5 1.5h11A1.5 1.5 0 0 0 19 20V7.5z"/><path d="M14 2.5v5h5M8.5 13h7M8.5 17h5"/>',
    "award": '<circle cx="12" cy="9" r="6"/><path d="M8.5 14 7 22l5-3 5 3-1.5-8"/>',
    "power": '<path d="M12 3v8"/><path d="M6.3 6.8a8 8 0 1 0 11.4 0"/>',
    "thermo": '<path d="M14 14.8V5a2 2 0 0 0-4 0v9.8a4 4 0 1 0 4 0z"/>',
    "plug": '<path d="M9 2.5v5M15 2.5v5M6 7.5h12v3a6 6 0 0 1-12 0zM12 16.5v5"/>',
    "sliders": '<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/>',
    "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8.5 7V5A1.5 1.5 0 0 1 10 3.5h4A1.5 1.5 0 0 1 15.5 5v2M3 12.5h18"/>',
    "send": '<path d="M21.5 2.5 10.5 13.5M21.5 2.5l-7 19-4-8-8-4z"/>',
    "display": '<rect x="2.5" y="4" width="19" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
    "ticket": '<path d="M3 6h18v4a2 2 0 0 0 0 4v4H3v-4a2 2 0 0 0 0-4z"/><path d="M14 6v2M14 11v2M14 16v2"/>',
    "tyre": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="M12 3v5M12 16v5M3 12h5M16 12h5"/>',
    "map": '<path d="M9 4 3 6.5v13.5l6-2.5 6 2.5 6-2.5V4l-6 2.5z"/><path d="M9 4v13.5M15 6.5V20"/>',
    "headset": '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="2.5" y="13.5" width="4" height="6" rx="1.5"/><rect x="17.5" y="13.5" width="4" height="6" rx="1.5"/><path d="M19.5 19.5a3 3 0 0 1-3 2.5H13"/>',
    "refresh": '<path d="M20 11a8 8 0 0 0-14.5-4.5L3 9M3 4v5h5M4 13a8 8 0 0 0 14.5 4.5L21 15M21 20v-5h-5"/>',
    "puzzle": '<path d="M10 3.5h4v2a1.5 1.5 0 0 0 3 0v-2h2.5a1 1 0 0 1 1 1V8h-2a1.5 1.5 0 0 0 0 3h2v3.5a1 1 0 0 1-1 1H17v-2a1.5 1.5 0 0 0-3 0v2h-4v-2a1.5 1.5 0 0 0-3 0v2H4.5a1 1 0 0 1-1-1V4.5a1 1 0 0 1 1-1z"/>',
    "handshake": '<path d="M2.5 11.5 6 8l4 1.5 2-1.5h4l5.5 3.5M6 8l-3.5 6.5L6 17l2-1M21.5 11.5 18 17l-2 .5M8 16l2 2 2-1 2 2 2-1.5M10 9.5l3.5 3.5"/>',
    "seatbelt": '<circle cx="12" cy="5" r="2.5"/><path d="M7 21v-7a5 5 0 0 1 10 0v7M8 10.5l8 9"/>',
    "headway": '<path d="M4 20V9l2-3h4l2 3v11M12 20V12l2-3h4l2 3v8"/><path d="M4 15h8M12 16h8"/>',
}


def icon(name: str, extra: str = "") -> str:
    body = ICONS.get(name)
    if body is None:
        raise KeyError(f"unknown icon: {name}")
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"{extra}>{body}</svg>')


# --------------------------------------------------------------------------- logo
# The brand logo is the supplied artwork. logo-light.png is the same artwork with
# PRIME/EDGE lifted to light tones for the dark theme (logo.png is the original).
def logo(cls: str = "logo", eager: bool = False, light: bool = False) -> str:
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    src = "logo-light.png" if light else "logo-dark.png"
    return (f'<img class="{cls}" src="assets/img/{src}?v={VERSION}" alt="Prime Edge" '
            f'width="250" height="80" decoding="async" {load}>')


# --------------------------------------------------------------------------- shared parts
NAV = [
    ("home", "index.html", "Home"),
    ("about", "about.html", "About"),
    ("products", None, "Products"),
    ("solutions", None, "Solutions"),
    ("contact", "contact.html", "Contact"),
]
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
import products as catalog  # noqa: E402  (generated ITMS product pages)

# Hand-written product pages, then the generated ones from build/products.py.
# (slug, href, icon, name, short line, category, flag)
CORE = [
    ("avls", "avls.html", "dashboard", "AVLS Platform", "100 modules: tracking, video, crew &amp; revenue", "platform", ""),
    ("mnvr", "mnvr.html", "server", "MNVR On-board Unit", "Video, tracking &amp; vehicle health", "platform", ""),
    ("adas", "adas.html", "car", "ADAS Camera", "Forward collision &amp; lane warnings", "safety", "new"),
    ("dms", "dms.html", "user", "Driver Monitoring (DMS)", "Drowsiness &amp; distraction alerts", "safety", "new"),
]
CATALOG = CORE + [(p["slug"], p["slug"] + ".html", p["icon"], p["name"], p["short"], p["cat"], "")
                  for p in catalog.PRODUCTS]
PRODUCT_KEYS = {c[0] for c in CATALOG} | {"vision", "products"}
# Kept for the footer: the headline products.
PRODUCTS = [(k, h, ic, t, d, f) for k, h, ic, t, d, c, f in CATALOG
            if k in ("avls", "mnvr", "adas", "dms", "surround-360", "afc", "led-destination-board")]


def catalog_lookup(slug):
    for c in CATALOG:
        if c[0] == slug:
            return c
    raise KeyError(slug)


SOLUTIONS = [
    ("smart-city", "city", "Smart City &amp; ITMS"),
    ("oem", "factory", "Bus manufacturers"),
    ("public-transport", "bus", "Public transport"),
    ("school", "school", "School transport"),
    ("fleet", "truck", "Fleet &amp; logistics"),
    ("surveillance", "video", "Surveillance"),
]


def header(active: str) -> str:
    chev = icon("chev", ' class="chev"')
    arrow = icon("arrow")
    items = []
    for key, href, label in NAV:
        if key == "products":
            cur = " is-current" if active in PRODUCT_KEYS else ""
            cols = []
            for cat, label in catalog.CATEGORIES:
                links = "".join(
                    f'<a class="mega__link" href="{h}"{" aria-current=page" if k == active else ""}>{icon(ic)}'
                    f'<span>{t}{" <em class=tag-new>New</em>" if flag else ""}</span></a>'
                    for k, h, ic, t, d, c, flag in CATALOG if c == cat)
                cols.append(f'<div class="mega__col"><p class="mega__label">{label}</p>{links}</div>')
            items.append(
                f'<li class="nav__item has-menu{cur}"><button class="nav__link" type="button" aria-expanded="false">'
                f'Products {chev}</button><div class="mega mega--wide glass"><div class="mega__cols">{"".join(cols)}</div>'
                f'<a class="mega__foot" href="products.html">See all {len(CATALOG)} products {arrow}</a></div></li>')
        elif key == "solutions":
            cur = " is-current" if active == "solutions" else ""
            links = "".join(
                f'<a class="mega__item mega__item--sm" href="solutions.html#{a}"><span class="mega__icon">{icon(ic)}</span>'
                f'<span><strong>{t}</strong></span></a>' for a, ic, t in SOLUTIONS)
            items.append(
                f'<li class="nav__item has-menu{cur}"><button class="nav__link" type="button" aria-expanded="false">'
                f'Solutions {chev}</button><div class="mega mega--sm glass"><div class="mega__grid mega__grid--2">{links}</div>'
                f'<a class="mega__foot" href="solutions.html">All solutions {arrow}</a></div></li>')
        else:
            aria = ' aria-current="page"' if key == active else ""
            items.append(f'<li class="nav__item"><a class="nav__link" href="{href}"{aria}>{label}</a></li>')

    drawer = []
    for key, href, label in NAV:
        if key == "products":
            drawer.append('<p class="drawer__label">Products</p>')
            drawer.append(f'<a href="products.html">{icon("layers")}All {len(CATALOG)} products</a>')
            drawer += [f'<a href="{h}">{icon(ic)}{t}</a>' for k, h, ic, t, _, _, _ in CATALOG if k in ("avls", "mnvr", "adas", "dms")]
        elif key == "solutions":
            drawer.append('<p class="drawer__label">Solutions</p>')
            drawer += [f'<a href="solutions.html#{a}">{icon(ic)}{t}</a>' for a, ic, t in SOLUTIONS]
        else:
            drawer.append(f'<a class="drawer__main" href="{href}">{label}</a>')
    return f"""<a class="skip-link" href="#main">Skip to content</a>
<div class="ambient" aria-hidden="true"><span class="orb orb--1"></span><span class="orb orb--2"></span><span class="orb orb--3"></span><div class="ambient__grid"></div></div>
<div class="topbar">
  <div class="container topbar__in">
    <span>{icon("pin")} T. Nagar, Chennai</span>
    <span class="topbar__right"><a href="tel:{PHONE_LINK}">{icon("phone")} {PHONE}</a><a href="mailto:{EMAIL}">{icon("mail")} {EMAIL}</a></span>
  </div>
</div>
<header class="site-header">
  <div class="container">
    <div class="nav glass">
      <a class="brand" href="index.html" aria-label="Prime Edge — home">{logo(eager=True)}</a>
      <nav aria-label="Main"><ul class="nav__links">{"".join(items)}</ul></nav>
      <div class="nav__cta">
        <a class="btn btn--primary btn--sm shine" href="contact.html">Get a demo {arrow}</a>
        <button class="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="drawer"><span></span><span></span></button>
      </div>
    </div>
  </div>
</header>
<div class="drawer glass" id="drawer" hidden>
  {"".join(drawer)}
  <a class="btn btn--primary shine" href="contact.html">Get a demo {arrow}</a>
</div>"""


def footer() -> str:
    prods = "".join(f'<li><a href="{h}">{t}</a></li>' for _, h, _, t, _, _ in PRODUCTS)
    sols = "".join(f'<li><a href="solutions.html#{a}">{t}</a></li>' for a, _, t in SOLUTIONS)
    return f"""<footer class="site-footer">
  <div class="footer-glow" aria-hidden="true"></div>
  <div class="container">
    <div class="footer-cta glass glass--dark">
      <div>
        <p class="eyebrow eyebrow--light">Let's build it together</p>
        <h2>Ready to make every journey smarter?</h2>
      </div>
      <div class="btn-row">
        <a class="btn btn--primary shine" href="contact.html">Talk to our team {icon("arrow")}</a>
        <a class="btn btn--glass" href="tel:{PHONE_LINK}">{icon("phone")} {PHONE}</a>
      </div>
    </div>
    <div class="footer-grid">
      <div class="footer-brand">
        {logo(light=True)}
        <p>Your one-stop telematics partner for end-to-end transportation solutions — from the device in the vehicle to the command centre.</p>
        <p class="footer-made">{icon("pin")} Designed &amp; engineered in Chennai, India</p>
      </div>
      <div class="footer-col"><h4>Products</h4><ul>{prods}<li><a href="products.html">All products →</a></li></ul></div>
      <div class="footer-col"><h4>Solutions</h4><ul>{sols}</ul></div>
      <div class="footer-col"><h4>Company</h4><ul><li><a href="about.html">About us</a></li><li><a href="about.html#advantage">Why Prime Edge</a></li><li><a href="about.html#careers">Careers</a></li><li><a href="contact.html">Contact</a></li></ul></div>
      <div class="footer-col footer-col--contact"><h4>Reach us</h4>
        <address>
          <p>{icon("pin")}<span>{ADDRESS}</span></p>
          <p>{icon("phone")}<a href="tel:{PHONE_LINK}">{PHONE}</a></p>
          <p>{icon("mail")}<a href="mailto:{EMAIL}">{EMAIL}</a></p>
        </address>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© <span data-year>2026</span> {COMPANY}. All rights reserved.</span>
      <span><a href="sitemap.xml">Sitemap</a></span>
    </div>
  </div>
</footer>
<button class="to-top glass" type="button" aria-label="Back to top">{icon("arrow-up")}</button>"""


def org_jsonld() -> str:
    data = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": COMPANY,
        "url": SITE_URL,
        "logo": SITE_URL + "assets/img/logo.png",
        "email": EMAIL,
        "telephone": PHONE,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "No. 36, 4th Floor, GRR Business Centre, Vaidhyaraman Street, T. Nagar",
            "addressLocality": "Chennai",
            "postalCode": "600017",
            "addressRegion": "Tamil Nadu",
            "addressCountry": "IN",
        },
    }
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'


def theme_style(meta: dict) -> str:
    t = meta.get("theme")
    if not t:
        return ""
    a, b = t
    return (f' style="--cyan:{a};--cyan-2:{b};'
            f'--grad:linear-gradient(120deg,color-mix(in srgb,{a} 70%,#0b2a44) 0%,{a} 100%)"')


def page(meta: dict, body: str) -> str:
    title = meta["title"]
    desc = meta["description"]
    slug = meta["slug"]
    url = SITE_URL + ("" if slug == "index" else f"{slug}.html")
    robots = '\n<meta name="robots" content="noindex">' if meta.get("noindex") else ""
    return f"""<!doctype html>
<!-- Generated by build/build.py from build/pages/{slug}.html — edit that file, then run: python3 build/build.py -->
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">{robots}
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#f4f7fb">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Prime Edge">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}assets/img/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@500&display=swap">
<link rel="stylesheet" href="assets/css/style.css?v={VERSION}">
<script>document.documentElement.classList.replace("no-js","js");</script>
{org_jsonld()}
</head>
<body class="page-{slug}"{theme_style(meta)}>
{header(meta.get("nav", ""))}
<main id="main">
{body}
</main>
{footer()}
<script src="assets/js/main.js?v={VERSION}" defer></script>
</body>
</html>
"""


# --------------------------------------------------------------------------- AVLS modules
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
import avls_modules  # noqa: E402


def _module_card(n: int, mod) -> str:
    name, summary, points, flags = mod
    tags = []
    if "rev" in flags:
        tags.append('<span class="mod__tag mod__tag--rev">Revenue</span>')
    if "soon" in flags:
        tags.append('<span class="mod__tag mod__tag--soon">Coming soon</span>')
    pts = "".join(f"<li>{x}</li>" for x in points)
    soon = " mod--soon" if "soon" in flags else ""
    return (f'<article class="mod glass{soon}"><div class="mod__top"><span class="mod__num">{n:02d}</span>{"".join(tags)}</div>'
            f'<h4>{name}</h4><p>{summary}</p><ul class="mod__pts">{pts}</ul></article>')


def avls_explorer() -> str:
    n = 0
    nav, panels = [], []
    for i, a in enumerate(avls_modules.AREAS):
        sel = i == 0
        if "groups" in a:
            count = sum(len(m) for _, m in a["groups"])
        else:
            count = len(a["modules"])
        ti = "" if sel else ' tabindex="-1"'
        nav.append(f'<button class="mx__tab" role="tab" id="mt-{a["id"]}" aria-controls="mx-{a["id"]}" '
                   f'aria-selected="{"true" if sel else "false"}"{ti}>'
                   f'{icon(a["icon"])}<span>{a["name"]}</span><b>{count}</b></button>')
        shots = []
        for key in ("shot", "shot2"):
            if a.get(key):
                src, alt = a[key]
                label = alt.split(":")[0].lower()
                shots.append(f'<figure class="screen mx__shot"><div class="screen__bar"><i></i><i></i><i></i>'
                             f'<span>{label}</span></div><img src="assets/img/{src}" alt="{alt}" width="1920" height="994" loading="lazy"></figure>')
        shot_html = f'<div class="mx__shots mx__shots--{len(shots)}">{"".join(shots)}</div>' if shots else ""
        body = []
        if "groups" in a:
            for gname, mods in a["groups"]:
                cards = []
                for mod in mods:
                    n += 1
                    cards.append(_module_card(n, mod))
                body.append(f'<h4 class="mx__group">{gname}<span>{len(mods)}</span></h4><div class="mx__grid">{"".join(cards)}</div>')
        else:
            cards = []
            for mod in a["modules"]:
                n += 1
                cards.append(_module_card(n, mod))
            body.append(f'<div class="mx__grid">{"".join(cards)}</div>')
        panels.append(f'<div class="mx__panel" role="tabpanel" id="mx-{a["id"]}" aria-labelledby="mt-{a["id"]}"{"" if sel else " hidden"}>'
                      f'<div class="mx__head"><span class="icon-badge">{icon(a["icon"])}</span><div><h3>{a["name"]} <small>{count} modules</small></h3>'
                      f'<p>{a["lead"]}</p></div></div>{shot_html}{"".join(body)}</div>')
    return (f'<div class="mx" data-tabs><div class="mx__nav glass" role="tablist" aria-label="AVLS module areas">{"".join(nav)}</div>'
            f'<div class="mx__panels">{"".join(panels)}</div></div>')


# --------------------------------------------------------------------------- generated product pages
def _mini(slug):
    k, h, ic, t, d, c, f = catalog_lookup(slug)
    return (f'<a class="mini glass" href="{h}"><span class="icon-badge">{icon(ic)}</span>'
            f'<span><strong>{t}</strong><small>{d}</small></span>{icon("chev-right")}</a>')


def product_shot(p) -> str:
    photo = ROOT / "assets" / "img" / "products" / f'{p["slug"]}.webp'
    if photo.exists():
        inner = f'<img src="assets/img/products/{p["slug"]}.webp" alt="{p["name"]} by Prime Edge" fetchpriority="high">'
    else:
        inner = catalog.SHOT[p["slug"]].replace('<svg ', f'<svg role="img" aria-label="{p["name"]} by Prime Edge" ', 1)
    return f'<div class="prod-stage__spot"></div>{inner}<div class="prod-stage__floor"></div>'


def product_body(p) -> str:
    a, b = p["theme"]
    feats = "".join(f'<div class="card glass spot shine"><span class="icon-badge">{icon(ic)}</span><h3>{t}</h3><p>{d}</p></div>'
                    for ic, t, d in p["features"])
    steps = "".join(f'<div class="flow__step card glass spot shine"><span class="icon-badge">{icon(ic)}</span>'
                    f'<span class="num">{i:02d}</span><h3>{t}</h3><p>{d}</p></div>'
                    for i, (ic, t, d) in enumerate(p["steps"], 1))
    hi = "".join(f"<li>{icon('check')} {h}</li>" for h in p["highlights"])
    fors = "".join(f'<span class="chip">{icon("check")} {x}</span>' for x in p["for"])
    works = "".join(_mini(x) for x in p["works"])
    l1, l2 = p["h1"]
    subject = p["name"].replace("&", "and").replace(" ", "%20").replace('"', "")
    return f"""<section class="page-hero prod-hero">
  <div class="prod-hero__glow" aria-hidden="true"></div>
  <div class="container page-hero__grid">
    <div>
      <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><a href="products.html"><span>Products</span></a><span>{p["name"]}</span></nav>
      <p class="eyebrow" data-reveal>{p["eyebrow"]}</p>
      <h1 class="h1" data-reveal style="--d:.08s">{l1} <span class="grad-text">{l2}</span></h1>
      <p class="lead" data-reveal style="--d:.16s">{p["lead"]}</p>
      <div class="btn-row" data-reveal style="--d:.24s">
        <a class="btn btn--primary shine" href="mailto:{EMAIL}?subject=Datasheet%20request%3A%20{subject}">Request datasheet {icon("arrow")}</a>
        <a class="btn btn--glass" href="contact.html">Talk to us</a>
      </div>
      <ul class="hero__trust" data-reveal style="--d:.32s">{hi}</ul>
    </div>
    <div class="prod-stage" data-reveal style="--d:.15s">{product_shot(p)}</div>
  </div>
</section>

<section class="section" style="padding-top:20px">
  <div class="container">
    <div class="section-head center" data-reveal>
      <p class="eyebrow">Features</p>
      <h2 class="h2">What {p["name"]} <span class="grad-text">does for you</span></h2>
    </div>
    <div class="grid grid-3" data-stagger=".06">{feats}</div>
  </div>
</section>

<section class="section section--alt" id="sheet">
  <div class="container">
    <div class="section-head center" data-reveal>
      <p class="eyebrow">Product sheet</p>
      <h2 class="h2">{p["name"]} <span class="grad-text">at a glance</span></h2>
    </div>
    <div class="sheet-grid">
      <div class="sheet glass" data-reveal>
        <div class="sheet__top">{logo()}<span>Product sheet</span></div>
        <h3>{p["name"]}</h3>
        <p class="sheet__sub">{p["eyebrow"]}</p>
        <dl class="sheet__rows">
          <div><dt>What it does</dt><dd>{p["short"]}</dd></div>
          <div><dt>Key capabilities</dt><dd><ul>{"".join(f"<li>{x}</li>" for x in p["highlights"])}</ul></dd></div>
          <div><dt>Connects to</dt><dd>{", ".join(catalog_lookup(x)[3] for x in p["works"])}</dd></div>
          <div><dt>Built for</dt><dd>{", ".join(p["for"])}</dd></div>
          <div><dt>Specifications</dt><dd>Full datasheet, fitment options and pricing on request.</dd></div>
        </dl>
        <a class="btn btn--primary shine" href="mailto:{EMAIL}?subject=Datasheet%20request%3A%20{subject}">Request datasheet {icon("arrow")}</a>
      </div>
      <div class="sheet-live" data-reveal style="--d:.1s">
        <div class="pv-frame glass">{catalog.ANIM[p["slug"]]}</div>
        <p class="sheet-live__cap"><span class="live">In action</span> How {p["name"]} works on the bus</p>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head center" data-reveal>
      <p class="eyebrow">How it works</p>
      <h2 class="h2">From the bus <span class="grad-text">to the control room</span></h2>
    </div>
    <div class="flow" data-stagger=".1">{steps}</div>
  </div>
</section>

<section class="section section--alt">
  <div class="container split">
    <div data-reveal>
      <p class="eyebrow">Built for</p>
      <h2 class="h2">Who uses <span class="grad-text">{p["name"]}</span></h2>
      <div class="chip-row">{fors}</div>
      <p class="lead" style="margin-top:22px">Every Prime Edge product reports into AVLS, so one control room sees the whole bus: location, video, safety, passengers and revenue.</p>
    </div>
    <div data-reveal style="--d:.1s">
      <p class="eyebrow">Works with</p>
      <div class="mini-list">{works}</div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="careers glass" data-reveal>
      <div>
        <p class="eyebrow">Specifications &amp; pricing</p>
        <h2 class="h2">Get the <span class="grad-text">{p["name"]}</span> datasheet</h2>
        <p class="lead" style="margin-top:14px">Tell us about your fleet and we'll send the datasheet, fitment options and a quote, or set up a pilot on your buses.</p>
      </div>
      <div class="btn-row" style="justify-content:flex-end"><a class="btn btn--primary shine" href="mailto:{EMAIL}?subject=Datasheet%20request%3A%20{subject}">Request datasheet {icon("arrow")}</a><a class="btn btn--glass" href="products.html">All products</a></div>
    </div>
  </div>
</section>"""


def products_overview() -> str:
    themes = {p["slug"]: p["theme"] for p in catalog.PRODUCTS}
    blocks = []
    for cat, label in catalog.CATEGORIES:
        cards = []
        for k, h, ic, t, d, c, flag in CATALOG:
            if c != cat:
                continue
            a, b = themes.get(k, ("#36b0eb", "#7fd0f7"))
            new = ' <em class="tag-new">New</em>' if flag else ""
            cards.append(f'<a class="card glass spot shine card--link prod-card" href="{h}" style="--cyan:{a};--cyan-2:{b}">'
                         f'<span class="icon-badge">{icon(ic)}</span><h3>{t}{new}</h3><p>{d}</p>'
                         f'<span class="link-arrow" style="margin-top:14px">View product {icon("arrow")}</span></a>')
        blocks.append(f'<div class="prod-cat" id="{cat}" data-reveal><h2 class="mx__group">{label}<span>{len(cards)}</span></h2>'
                      f'<div class="grid grid-3">{"".join(cards)}</div></div>')
    return "".join(blocks)


def build_products(root: Path):
    out = []
    for p in catalog.PRODUCTS:
        meta = {"slug": p["slug"], "nav": p["slug"], "theme": p["theme"],
                "title": f'{p["name"]} — {p["eyebrow"]} for Buses | Prime Edge',
                "description": p["lead"]}
        (root / f'{p["slug"]}.html').write_text(page(meta, product_body(p)), encoding="utf-8")
        out.append(f'{p["slug"]}.html')
    return out


# Pages of the previous primeedge.in site, sent to their new home so old links and
# search results keep working. GitHub Pages has no server redirects, so each one is
# a tiny page with an instant meta refresh (search engines treat it as a move).
REDIRECTS = {
    "about-us.html": "about.html",
    "our-philosophy.html": "about.html",
    "our-team.html": "about.html",
    "services.html": "about.html",
    "prime-edge-advantage.html": "about.html#advantage",
    "clients.html": "about.html",
    "careers.html": "about.html#careers",
    "consultation.html": "contact.html",
    "reachus.html": "contact.html",
    "prime-edge-its.html": "solutions.html#smart-city",
    "intelligent-transportation-system.html": "solutions.html#smart-city",
    "customization-solutions.html": "solutions.html",
    "fleet-management-systems.html": "solutions.html#fleet",
    "logistics-management-system.html": "solutions.html#fleet",
    "public-transport-management-system.html": "solutions.html#public-transport",
    "school-transport-management-systems.html": "solutions.html#school",
    "surveillance-and-monitoring.html": "solutions.html#surveillance",
    "vehicle-tracking-system.html": "ais140.html",
    "long-range-surveillance-camera.html": "mnvr.html",
    "automatic-fare-collection-systems.html": "afc.html",
    "onboard-wifi.html": "wifi-box.html",
    "passenger-counting-systems.html": "people-counter.html",
    "passenger-infotainment-system.html": "monitor-10.html",
    "tyre-pressure-monitoring-system.html": "tpms.html",
}


def redirect_page(target: str) -> str:
    url = SITE_URL + target
    return f"""<!doctype html>
<!-- Old address from the previous site. Generated by build/build.py (REDIRECTS). -->
<html lang="en"><head><meta charset="utf-8">
<title>Moved — Prime Edge</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace("{target}");</script>
</head><body style="background:#f4f7fb;color:#0b2235;font-family:system-ui,sans-serif;padding:40px">
<p>This page has moved to <a style="color:#1f7fb8" href="{target}">{target}</a>.</p>
</body></html>
"""


TOKEN = re.compile(r"\{\{\s*(icon|logo|avls|products):([\w-]+)\s*\}\}")


def render_tokens(text: str) -> str:
    def sub(m):
        kind, name = m.group(1), m.group(2)
        if kind == "icon":
            return icon(name)
        if kind == "products":
            return products_overview() if name == "overview" else str(len(CATALOG))
        if kind == "avls":
            return avls_explorer() if name == "modules" else str(avls_modules.counts()[name])
        return logo()
    return TOKEN.sub(sub, text)


def parse(path: Path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--(.*?)-->\s*", raw, re.S)
    if not m:
        raise SystemExit(f"{path.name}: missing header comment")
    meta = {"slug": path.stem}
    for line in m.group(1).strip().splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, raw[m.end():]


def main():
    built = []
    for path in sorted(PAGES.glob("*.html")):
        meta, body = parse(path)
        html = page(meta, render_tokens(body).rstrip())
        out = ROOT / f"{path.stem}.html"
        out.write_text(html, encoding="utf-8")
        built.append(out.name)
    built += build_products(ROOT)
    for old, target in REDIRECTS.items():
        (ROOT / old).write_text(redirect_page(target), encoding="utf-8")
    urls = [SITE_URL + ("" if n == "index.html" else n) for n in built if n != "404.html"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"  <url><loc>{u}</loc></url>" for u in urls]
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /tools/\nDisallow: /build/\n\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    print("built:", ", ".join(built))
    print(f"redirects: {len(REDIRECTS)} old addresses")


if __name__ == "__main__":
    main()
