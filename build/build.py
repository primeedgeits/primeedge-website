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
VERSION = "1"                                # bump to make browsers fetch new CSS/JS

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
DASHES = [
    (.45, "M146 1h4.6l2.2 2.4h-4.6z"), (.55, "M152 2.6h4.6l2.2 2.4h-4.6z"), (.6, "M149.6 5.4h4.6l2.2 2.4h-4.6z"),
    (.7, "M155.6 7h4.6l2.2 2.4h-4.6z"), (.7, "M152.8 9.6h4.6l2.2 2.4h-4.6z"), (.8, "M158.8 11.4h4.6l2.2 2.4h-4.6z"),
    (.85, "M156.4 14h4.6l2.2 2.4h-4.6z"), (.9, "M162.4 15.6h4.6l2.2 2.4h-4.6z"), (.95, "M160 18.4h4.6l2.2 2.4h-4.6z"),
    (1, "M166 19.8h4.6l2.2 2.4h-4.6z"), (1, "M171.6 20.4h4.6l2.2 2.4h-4.6z"),
]
ARM = "M163 25 179 22.5 161 45.5 147.5 45.5Z"
PRIME_PATHS = [
    "M1.6 35V22.5H22.5a4.5 4.5 0 0 0 4.5-4.5V16a4.5 4.5 0 0 0-4.5-4.5H0",
    "M34.6 35V22.5H55.5a4.5 4.5 0 0 0 4.5-4.5V16a4.5 4.5 0 0 0-4.5-4.5H33M51 22.5 60.5 35",
    "M68.6 9.9V35",
    "M77.6 35V16a4.5 4.5 0 0 1 4.5-4.5H103.5a4.5 4.5 0 0 1 4.5 4.5V35M92.8 11.5V35",
    "M136 11.5H120.1a4.5 4.5 0 0 0-4.5 4.5V29a4.5 4.5 0 0 0 4.5 4.5H136M129 22.5h5",
]
EDGE_PATHS = [
    "M199 10.9H184V34.1H199M184 22.5H196.5",
    "M205 10.9V34.1H212.5a11.6 11.6 0 0 0 0-23.2Z",
    "M246.7 14.3A11.6 11.6 0 1 0 250.1 22.5H240.5",
    "M272 10.9H257V34.1H272M257 22.5H269.5",
]


def mark_defs(uid: str) -> str:
    return (f'<defs><linearGradient id="arm-{uid}" x1="0" y1="0" x2=".4" y2="1">'
            f'<stop offset="0" stop-color="#3cc8ff"/><stop offset="1" stop-color="#0a8fd6"/></linearGradient>'
            f'<clipPath id="clip-{uid}"><path d="{ARM}"/></clipPath></defs>')


def mark_body(uid: str, loader: bool = False) -> str:
    dashes = "".join(
        (f'<path class="d" style="--o:{o};--i:{i}" d="{d}"/>' if loader else f'<path class="lg-dash" opacity="{o}" d="{d}"/>')
        for i, (o, d) in enumerate(DASHES))
    arm_cls = ' class="arm"' if loader else ""
    return (f'<g fill="#a9a3dd">{dashes}</g>'
            f'<g{arm_cls}><path d="{ARM}" fill="url(#arm-{uid})"/>'
            f'<g clip-path="url(#clip-{uid})" stroke="#e6f6ff" stroke-opacity=".55" stroke-width=".7">'
            f'<path d="M140 29.6h44M140 33.8h44M140 38h44M140 42.2h44"/>'
            f'<path d="M168 22 150 46M172.4 22 154.4 46M176.8 22 158.8 46"/></g></g>')


def logo(uid: str, cls: str = "logo") -> str:
    prime = "".join(f'<path d="{d}"/>' for d in PRIME_PATHS)
    edge = "".join(f'<path d="{d}"/>' for d in EDGE_PATHS)
    return (f'<svg class="{cls}" viewBox="0 0 274 46" role="img" aria-label="Prime Edge">{mark_defs(uid)}'
            f'<g class="lg-prime" fill="none" stroke-width="3.2" stroke-linejoin="round">{prime}</g>'
            f'{mark_body(uid)}'
            f'<g class="lg-edge" fill="none" stroke-width="1.8" stroke-linejoin="round">{edge}</g></svg>')


def loader_mark(uid: str) -> str:
    return (f'<svg class="loader__mark" viewBox="143 -1 38 48" aria-hidden="true">{mark_defs(uid)}{mark_body(uid, loader=True)}</svg>')


def loader_word() -> str:
    prime = "".join(f'<path d="{d}"/>' for d in PRIME_PATHS)
    edge = "".join(f'<path d="{d}"/>' for d in EDGE_PATHS)
    return ('<svg class="loader__word" viewBox="-1 0 235 46" aria-hidden="true">'
            f'<g fill="none" stroke="#e9f3ff" stroke-width="3.2" stroke-linejoin="round">{prime}</g>'
            f'<g fill="none" stroke="#43b6f0" stroke-width="1.8" stroke-linejoin="round" transform="translate(-40 0)">{edge}</g></svg>')


# --------------------------------------------------------------------------- shared parts
NAV = [
    ("home", "index.html", "Home"),
    ("about", "about.html", "About"),
    ("solutions", "solutions.html", "Solutions"),
    ("products", None, "Products"),
    ("contact", "contact.html", "Contact"),
]
PRODUCTS = [
    ("avls", "avls.html", "dashboard", "AVLS Platform", "Fleet command &amp; control software", ""),
    ("mnvr", "mnvr.html", "server", "MNVR On-board Unit", "Video, tracking &amp; vehicle health", ""),
    ("vision", "vision.html", "eye", "Vision Safety Suite", "ADAS · DMS · 360° camera — our latest innovations", "new"),
]


def header(active: str) -> str:
    chev = icon("chev", ' class="chev"')
    chev_sm = icon("chev-right", ' width="18" height="18"')
    chev_md = icon("chev-right", ' width="20" height="20"')
    items = []
    for key, href, label in NAV:
        if key == "products":
            cur = " is-current" if active in ("avls", "mnvr", "vision") else ""
            dd = []
            for pkey, phref, ic, title, desc, flag in PRODUCTS:
                wide = " dd-item--wide" if flag == "new" else ""
                tag = ' <span class="tag tag--new">New</span>' if flag == "new" else ""
                aria = ' aria-current="page"' if pkey == active else ""
                dd.append(f'<a class="dd-item{wide}" href="{phref}"{aria}><span class="dd-icon">{icon(ic)}</span>'
                          f'<div><strong>{title}{tag}</strong><small>{desc}</small></div></a>')
            dd_html = "".join(dd)
            items.append(f'<li class="nav__item nav__item--dd{cur}"><button class="nav__link" type="button" aria-expanded="false" aria-controls="dd-products">'
                         f'Products {chev}</button><div class="dropdown" id="dd-products">{dd_html}</div></li>')
        else:
            aria = ' aria-current="page"' if key == active else ""
            items.append(f'<li class="nav__item"><a class="nav__link" href="{href}"{aria}>{label}</a></li>')
    drawer = []
    for key, href, label in NAV:
        if key == "products":
            drawer.append('<p class="drawer__label">Products</p><div class="drawer__sub">')
            for pkey, phref, ic, title, desc, flag in PRODUCTS:
                aria = ' aria-current="page"' if pkey == active else ""
                drawer.append(f'<a href="{phref}"{aria}>{title}{chev_sm}</a>')
            drawer.append("</div>")
        else:
            aria = ' aria-current="page"' if key == active else ""
            drawer.append(f'<a href="{href}"{aria}>{label}{chev_md}</a>')
    items_html = "".join(items)
    drawer_html = "".join(drawer)
    return f"""<a class="skip-link" href="#main">Skip to content</a>
<div class="loader" role="status" aria-live="polite">
  <div class="loader__inner">
    <div class="loader__ring">{loader_mark("ld")}</div>
    {loader_word()}
    <div class="loader__bar"><span></span></div>
    <span class="sr-only">Loading Prime Edge</span>
  </div>
</div>
<div class="page-veil" aria-hidden="true"><div class="loader__ring">{loader_mark("pv")}</div></div>
<div class="progress" aria-hidden="true"><span></span></div>
<header class="site-header">
  <div class="container nav">
    <a class="brand" href="index.html" aria-label="Prime Edge — home">{logo("hd")}</a>
    <nav aria-label="Main"><ul class="nav__links">{items_html}</ul></nav>
    <div class="nav__cta">
      <a class="btn btn--primary btn--sm" href="contact.html">Talk to us {icon("arrow")}</a>
      <button class="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="drawer"><span></span><span></span><span></span></button>
    </div>
  </div>
</header>
<div class="drawer" id="drawer" aria-hidden="true">
  {drawer_html}
  <a class="btn btn--primary" href="contact.html">Talk to us {icon("arrow")}</a>
  <p class="drawer__contact">Call <a href="tel:{PHONE_LINK}">{PHONE}</a><br>or write to <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div>"""


def footer() -> str:
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-brand">
        {logo("ft")}
        <p>Your one-stop telematics partner for end-to-end transportation solutions — from the device in the vehicle to the command centre.</p>
      </div>
      <div class="footer-col">
        <h4>Products</h4>
        <ul>
          <li><a href="avls.html">AVLS Platform</a></li>
          <li><a href="mnvr.html">MNVR On-board Unit</a></li>
          <li><a href="vision.html#adas">ADAS Camera</a></li>
          <li><a href="vision.html#dms">Driver Monitoring (DMS)</a></li>
          <li><a href="vision.html#surround">360° Surround View</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h4>Company</h4>
        <ul>
          <li><a href="about.html">About us</a></li>
          <li><a href="solutions.html">Solutions</a></li>
          <li><a href="about.html#careers">Careers</a></li>
          <li><a href="contact.html">Contact</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h4>Reach us</h4>
        <address>{ADDRESS}<br><a href="tel:{PHONE_LINK}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></address>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© <span data-year>2026</span> {COMPANY}. All rights reserved.</span>
      <span>Designed &amp; engineered in Chennai, India</span>
    </div>
  </div>
  <div class="footer-word" aria-hidden="true">PRIME EDGE</div>
</footer>
<button class="to-top" type="button" aria-label="Back to top"><svg class="ring" viewBox="0 0 50 50" aria-hidden="true"><circle cx="25" cy="25" r="23"/></svg>{icon("arrow-up")}</button>"""


def org_jsonld() -> str:
    data = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": COMPANY,
        "url": SITE_URL,
        "logo": SITE_URL + "assets/img/logo.svg",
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


def page(meta: dict, body: str) -> str:
    title = meta["title"]
    desc = meta["description"]
    slug = meta["slug"]
    url = SITE_URL + ("" if slug == "index" else f"{slug}.html")
    scripts = meta.get("scripts", "").split()
    nl = "\n"
    module = f'{nl}<script type="module" src="assets/js/scene3d.js?v={VERSION}"></script>' if "scene3d" in scripts else ""
    preload = f'{nl}<link rel="modulepreload" href="assets/vendor/three/three.module.min.js">' if "scene3d" in scripts else ""
    robots = f'{nl}<meta name="robots" content="noindex">' if meta.get("noindex") else ""
    return f"""<!doctype html>
<!-- Generated by build/build.py from build/pages/{slug}.html — edit that file, then run: python3 build/build.py -->
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">{robots}
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#050b16">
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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Manrope:wght@400;500;600;700&family=Sora:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="assets/css/style.css?v={VERSION}">{preload}
<script>document.documentElement.classList.replace("no-js","js");</script>
<noscript><style>.loader,.page-veil{{display:none!important}}body.is-locked{{overflow:auto!important}}</style></noscript>
{org_jsonld()}
</head>
<body class="is-locked">
{header(meta.get("nav", ""))}
<main id="main">
{body}
</main>
{footer()}
<script src="assets/js/main.js?v={VERSION}" defer></script>{module}
</body>
</html>
"""


# Pages of the previous primeedge.in site, sent to their new home so old links and
# search results keep working. GitHub Pages has no server redirects, so each one is
# a tiny page with an instant meta refresh (search engines treat it as a move).
REDIRECTS = {
    "about-us.html": "about.html",
    "our-philosophy.html": "about.html",
    "our-team.html": "about.html",
    "services.html": "about.html",
    "prime-edge-advantage.html": "about.html",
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
    "vehicle-tracking-system.html": "avls.html",
    "long-range-surveillance-camera.html": "mnvr.html",
    "automatic-fare-collection-systems.html": "mnvr.html",
    "onboard-wifi.html": "mnvr.html",
    "passenger-counting-systems.html": "mnvr.html",
    "passenger-infotainment-system.html": "mnvr.html",
    "tyre-pressure-monitoring-system.html": "mnvr.html",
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
</head><body style="background:#050b16;color:#eaf2fc;font-family:system-ui,sans-serif;padding:40px">
<p>This page has moved to <a style="color:#43caff" href="{target}">{target}</a>.</p>
</body></html>
"""


TOKEN = re.compile(r"\{\{\s*(icon|logo):([\w-]+)\s*\}\}")


def render_tokens(text: str) -> str:
    def sub(m):
        kind, name = m.group(1), m.group(2)
        if kind == "icon":
            return icon(name)
        return logo(name)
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
    for old, target in REDIRECTS.items():
        (ROOT / old).write_text(redirect_page(target), encoding="utf-8")
    # sitemap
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
