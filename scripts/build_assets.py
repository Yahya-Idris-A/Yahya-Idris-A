#!/usr/bin/env python3
"""Generate the animated SVGs used by README.md.

Usage: python3 scripts/build_assets.py   (stdlib only, needs internet for fonts)

GitHub strips JavaScript and blocks external fonts inside images, so every file
is self-contained: CSS animation plus a subset of each font embedded as base64.
"""
import base64
import math
import random
import re
import urllib.parse
import urllib.request
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
VOID, VOID2, LINE = "#04050a", "#090c18", "#1d2236"
GOLD, BRIGHT = "#d4af37", "#f0d274"
INK, INK2, INK3 = "#f5f5f7", "#a8afc4", "#78819b"

# ---------------------------------------------------------------- content
ROLES = [
    "Software Engineer",
    "Backend Architecture",
    "Full-Stack Development",
    "Co-Founder @ Digifolks",
]

PROJECTS = [
    ("ecommerce", "E-Commerce Microservices", ["Go services with CDC-driven product", "search over Kafka and Elasticsearch"],
     "Go / Kafka / Debezium / Elasticsearch", "nodes"),
    ("wallet", "Wallet Service API", ["Wallet transactions guarded by", "row-level locks, deployed on Kubernetes"],
     "Go / PostgreSQL / Docker / Kubernetes", "bars"),
    ("arcade", "Vibe Arcade", ["Seven browser games built with mixed", "stacks, shipped as one static site"],
     "TypeScript / Astro / Vite / Canvas", "snake"),
    ("portfolio", "Astraeus Ladon", ["My portfolio: a star-chart journey", "with WebGL and scroll-driven motion"],
     "Astro / GSAP / WebGL / GLSL", "orbit"),
    ("admin", "Asyura Admin Template", ["Dashboard kit with smart data tables,", "rich text editing and charts"],
     "Next.js / Tailwind CSS / Zustand", "chart"),
    ("shop", "Asyura Shop", ["Storefront starter kit with cached", "data fetching and light/dark themes"],
     "Next.js / TanStack Query / Zustand", "pulse"),
]

# Draco, the constellation of the dragon Ladon: (right ascension h, declination deg)
DRACO = {
    "gam": (17.943, 51.49), "bet": (17.507, 52.30), "nu": (17.537, 55.18), "xi": (17.892, 56.87),
    "del": (19.209, 67.66), "eps": (19.803, 70.27), "chi": (18.351, 72.73), "zet": (17.146, 65.71),
    "eta": (16.400, 61.51), "the": (16.031, 58.57), "iot": (15.416, 58.97), "alp": (14.073, 64.38),
    "kap": (12.558, 69.79), "lam": (11.523, 69.33),
}
DRACO_PATH = ["xi", "nu", "bet", "gam", "xi", "del", "eps", "chi", "zet", "eta", "the", "iot", "alp", "kap", "lam"]
DRACO_BIG = {"gam", "bet", "eta", "alp", "del"}

# ---------------------------------------------------------------- helpers
FAMILIES = {"D": "Unbounded:wght@700", "M": "JetBrains+Mono:wght@500"}


def fetch(url):
    # A browser user agent makes Google Fonts answer with woff2.
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 Chrome/120.0 Safari/537.36"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read()


def fonts(body):
    css = ""
    for cls, family in FAMILIES.items():
        texts = re.findall(rf'<text class="{cls}\b[^>]*>([^<]*)<', body)
        chars = "".join(sorted(set("".join(texts).replace("&amp;", "&"))))
        if not chars:
            continue
        sheet = fetch(f"https://fonts.googleapis.com/css2?family={family}&text={urllib.parse.quote(chars)}").decode()
        data = base64.b64encode(fetch(re.search(r"url\((.*?)\)", sheet)[1])).decode()
        css += f"@font-face{{font-family:{cls};src:url(data:font/woff2;base64,{data}) format('woff2')}}"
    return css


def save(name, w, h, title, body, css=""):
    base = (
        ".D{font-family:D,'Segoe UI',sans-serif;font-weight:700}"
        ".M{font-family:M,ui-monospace,Menlo,monospace}"
        "@keyframes tw{50%{opacity:.15}}.tw{animation:tw 4s ease-in-out infinite}"
        "@media(prefers-reduced-motion:reduce){*{animation:none!important}.hide{display:none}}"
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
        f"<title>{escape(title)}</title><style>{fonts(body)}{css}{base}</style>{body}</svg>\n"
    )
    (OUT / f"{name}.svg").write_text(svg)
    print(f"{name}.svg  {len(svg) / 1024:.1f} KB")


def text(x, y, s, cls="M", size=14, fill=INK2, extra=""):
    return f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'


def stars(rng, n, w, h):
    out = ""
    for _ in range(n):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.choice([0.6, 0.8, 1, 1.4])
        tw = f' class="tw" style="animation-delay:-{rng.uniform(0, 4):.1f}s"' if rng.random() < 0.45 else ""
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{rng.choice([INK, INK2, BRIGHT])}" opacity="{rng.uniform(.3, .9):.2f}"{tw}/>'
    return out


# ---------------------------------------------------------------- hero
def hero():
    w, h = 1200, 440
    rng = random.Random(14)
    raw = {}
    for k, (ra, dec) in DRACO.items():
        r, a = math.tan(math.radians(90 - dec) / 2), math.radians(ra * 15 + 100)
        raw[k] = (r * math.cos(a), r * math.sin(a))
    xs, ys = [p[0] for p in raw.values()], [p[1] for p in raw.values()]
    scale = min(400 / (max(xs) - min(xs)), 300 / (max(ys) - min(ys)))
    ox = 930 - scale * (max(xs) + min(xs)) / 2
    oy = 215 - scale * (max(ys) + min(ys)) / 2
    pts = {k: (ox + scale * x, oy + scale * y) for k, (x, y) in raw.items()}
    line = "M" + "L".join(f"{pts[k][0]:.1f} {pts[k][1]:.1f}" for k in DRACO_PATH)

    b = (
        f'<defs><radialGradient id="g" cx=".78" cy=".45" r=".6"><stop stop-color="#1b1a2c"/><stop offset="1" stop-color="{VOID}"/></radialGradient>'
        f'<linearGradient id="t"><stop stop-color="{INK}" stop-opacity="0"/><stop offset="1" stop-color="{BRIGHT}"/></linearGradient>'
        f'<radialGradient id="h"><stop stop-color="{BRIGHT}" stop-opacity=".55"/><stop offset="1" stop-color="{BRIGHT}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs>'
        f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#g)"/>{stars(rng, 130, w, h)}'
    )
    # star-chart rings
    b += f'<g class="spin" fill="none" stroke="{GOLD}">'
    for r, dash, op in [(190, "2 10", .4), (238, "1 0", .1), (290, "40 14", .12)]:
        b += f'<circle cx="930" cy="215" r="{r}" stroke-dasharray="{dash}" opacity="{op}"/>'
    b += "</g>"
    b += f'<path class="draw" pathLength="1" d="{line}" fill="none" stroke="{GOLD}" stroke-width="1.6" stroke-linejoin="round"/>'
    for i, k in enumerate(DRACO):
        x, y = pts[k]
        big = k in DRACO_BIG
        b += (f'<g class="tw" style="animation-delay:-{i * .7 % 4:.1f}s"><circle cx="{x:.1f}" cy="{y:.1f}" r="{18 if big else 11}" fill="url(#h)"/></g>'
              f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{4 if big else 2.6}" fill="{INK}"/>')
    # shooting stars
    for i, (x, y) in enumerate([(120, 20), (520, -10), (760, 40)]):
        b += (f'<g class="hide" transform="translate({x} {y}) rotate(24)"><rect class="shoot" style="animation-delay:{i * 4 + 1}s" '
              f'width="130" height="2" rx="1" fill="url(#t)" opacity="0"/></g>')

    b += text(64, 122, "Hello, I am", size=20, fill=GOLD)
    b += text(60, 190, "Yahya Idris", "D", 56, INK)
    b += text(60, 254, "Abdurrahman", "D", 56, INK)
    n = len(ROLES)
    for i, role in enumerate(ROLES):
        b += f'<g class="role{" first" if i == 0 else ""}" style="animation-delay:{i * 3 - .3:.1f}s">{text(64, 314, "> " + role, size=24, fill=BRIGHT)}</g>'
    b += f'<circle class="tw" cx="70" cy="368" r="5" fill="#3fb950"/>'
    b += text(88, 374, "Available for freelance and full-time roles", size=17)
    b += text(1136, 410, "DRACO / LADON", size=14, fill=INK3, extra='text-anchor="end"')
    b += f'</g><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{LINE}"/>'
    a = 100 / n
    css = (
        "@keyframes spin{to{transform:rotate(360deg)}}.spin{transform-origin:930px 215px;animation:spin 160s linear infinite}"
        "@keyframes draw{from{stroke-dashoffset:1}}.draw{stroke-dasharray:1;animation:draw 5s ease-in-out both}"
        "@keyframes shoot{0%{transform:translateX(0);opacity:0}2%{opacity:1}9%{transform:translateX(560px);opacity:0}100%{transform:translateX(560px);opacity:0}}"
        ".shoot{animation:shoot 12s ease-in infinite}"
        f"@keyframes role{{0%{{opacity:0;transform:translateY(10px)}}3%{{opacity:1;transform:none}}{a - 3:.1f}%{{opacity:1;transform:none}}{a:.1f}%{{opacity:0;transform:translateY(-10px)}}100%{{opacity:0}}}}"
        f".role{{opacity:0;animation:role {n * 3}s ease-out infinite}}"
        "@media(prefers-reduced-motion:reduce){.first{opacity:1}}"
    )
    save("hero", w, h, "Yahya Idris Abdurrahman, Software Engineer", b, css)


# ---------------------------------------------------------------- divider
def divider():
    b = (
        f'<defs><linearGradient id="l"><stop stop-color="{GOLD}" stop-opacity="0"/><stop offset=".5" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="t"><stop stop-color="{GOLD}" stop-opacity="0"/><stop offset="1" stop-color="{GOLD}"/></linearGradient></defs>'
        '<rect y="11.5" width="1200" height="1" fill="url(#l)"/>'
        '<g class="fly hide"><rect y="10.75" width="110" height="2.5" rx="1.25" fill="url(#t)"/></g>'
        f'<path class="star" d="M600 2l2.6 7.4L610 12l-7.4 2.6L600 22l-2.6-7.4L590 12l7.4-2.6z" fill="{GOLD}"/>'
    )
    css = (
        "@keyframes fly{from{transform:translateX(-120px)}to{transform:translateX(1200px)}}.fly{animation:fly 6s ease-in-out infinite}"
        "@keyframes star{to{transform:rotate(360deg)}}.star{transform-origin:600px 12px;animation:star 12s linear infinite}"
    )
    save("divider", 1200, 24, "", b, css)


# ---------------------------------------------------------------- project cards
def motif(kind):
    """Small looping illustration, drawn in a 100x80 box."""
    s = f'fill="none" stroke="{GOLD}"'
    if kind == "nodes":
        lines = "".join(f'<path d="M50 40L{x} {y}" {s} opacity=".45"/>' for x, y in [(12, 14), (88, 14), (12, 66), (88, 66)])
        dots = "".join(f'<circle class="tw" style="animation-delay:-{i}s" cx="{x}" cy="{y}" r="6" fill="{GOLD}"/>' for i, (x, y) in enumerate([(12, 14), (88, 14), (12, 66), (88, 66)]))
        return lines + dots + f'<circle cx="50" cy="40" r="11" fill="{VOID2}" stroke="{BRIGHT}" stroke-width="2"/>', ""
    if kind == "bars":
        b = "".join(f'<rect class="bar" style="animation-delay:-{i * .5}s" x="{10 + i * 17}" y="10" width="10" height="62" rx="3" fill="{GOLD}" opacity="{.4 + i * .14:.2f}"/>' for i in range(5))
        return b, "@keyframes bar{0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1)}}.bar{transform-origin:0 72px;animation:bar 3s ease-in-out infinite}"
    if kind == "snake":
        b = f'<path d="M8 14H92V40H8V66H92" {s} opacity=".15" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
        b += f'<path class="snk" pathLength="100" d="M8 14H92V40H8V66H92" fill="none" stroke="{GOLD}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="26 100"/>'
        return b, "@keyframes snk{from{stroke-dashoffset:0}to{stroke-dashoffset:-74}}.snk{animation:snk 5s ease-in-out infinite alternate}"
    if kind == "orbit":
        b = f'<ellipse cx="50" cy="40" rx="44" ry="44" {s} opacity=".25"/><circle cx="50" cy="40" r="26" {s} opacity=".4"/><circle cx="50" cy="40" r="9" fill="{BRIGHT}"/>'
        b += f'<g class="o1"><circle cx="94" cy="40" r="4" fill="{INK}"/></g><g class="o2"><circle cx="50" cy="14" r="5" fill="{GOLD}"/></g>'
        return b, "@keyframes o{to{transform:rotate(360deg)}}.o1,.o2{transform-origin:50px 40px;animation:o 11s linear infinite}.o2{animation-duration:6s}"
    if kind == "chart":
        b = f'<path d="M6 6V72H96" {s} opacity=".35"/><path class="ln" pathLength="1" d="M10 60L28 44L44 52L62 26L76 34L94 10" fill="none" stroke="{BRIGHT}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 1"/>'
        return b, "@keyframes ln{0%{stroke-dashoffset:1}40%,90%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}.ln{animation:ln 5s ease-in-out infinite}"
    b = f'<path d="M16 26H84L78 74H22Z" {s} opacity=".9" stroke-linejoin="round"/><path class="hd" d="M34 34V22a16 16 0 0132 0V34" {s} stroke-width="2.5" stroke-linecap="round"/>'
    b += f'<circle class="tw" cx="50" cy="52" r="6" fill="{BRIGHT}"/>'
    return b, "@keyframes hd{50%{transform:translateY(-5px)}}.hd{animation:hd 2.6s ease-in-out infinite}"


def cards():
    w, h = 480, 210
    for i, (slug, name, desc, tech, kind) in enumerate(PROJECTS):
        art, css = motif(kind)
        b = (
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{VOID2}" stroke="{LINE}" stroke-width="1.5"/>'
            + stars(random.Random(i), 16, w, 90)
            + f'<rect class="edge hide" pathLength="100" x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="none" stroke="{GOLD}" stroke-width="2" stroke-dasharray="14 86"/>'
            + f'<g transform="translate(356 26) scale(.95)">{art}</g>'
            + text(26, 62, name, "D", 19 if len(name) < 22 else 17.5, INK)
            + text(26, 128, desc[0], size=15.5) + text(26, 151, desc[1], size=15.5)
            + text(26, 187, tech, size=13.5, fill=GOLD)
        )
        css += f"@keyframes edge{{to{{stroke-dashoffset:-100}}}}.edge{{animation:edge 9s linear infinite;animation-delay:-{i * 1.5}s}}"
        save(f"card-{slug}", w, h, name, b, css)


# ---------------------------------------------------------------- architecture
def pipeline():
    w, h = 1200, 300
    steps = [("Product API", "Go + Gin"), ("PostgreSQL", "write model"), ("Debezium", "reads the WAL"),
             ("Kafka", "change events"), ("Go Worker", "indexes docs"), ("Elasticsearch", "read model")]
    bw, gap, y, bh = 158, 38, 112, 92
    b = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{VOID2}" stroke="{LINE}" stroke-width="1.5"/>' + stars(random.Random(3), 45, w, h)
    b += text(36, 54, "How a product becomes searchable", "D", 21, INK)
    b += text(36, 82, "Change data capture keeps search in sync, with no dual writes", size=16)
    for i, (name, sub) in enumerate(steps):
        x = 31 + i * (bw + gap)
        if i:
            b += f'<path d="M{x - gap} {y + bh / 2}H{x}" stroke="{GOLD}" stroke-width="2" stroke-dasharray="4 5" class="flow"/>'
        b += f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="{VOID}" stroke="{LINE}" stroke-width="2"/>'
        b += f'<rect class="lit" style="animation-delay:{i}s" x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="{GOLD}" fill-opacity=".12" stroke="{BRIGHT}" stroke-width="2"/>'
        b += text(x + bw / 2, y + 43, name, size=17, fill=INK, extra='text-anchor="middle"')
        b += text(x + bw / 2, y + 67, sub, size=14, fill=INK2, extra='text-anchor="middle"')
    b += text(36, 260, "write: POST to the Product API", size=15, fill=INK2)
    b += text(1164, 260, "read: Search API queries Elasticsearch", size=15, fill=INK2, extra='text-anchor="end"')
    css = (
        "@keyframes flow{to{stroke-dashoffset:-18}}.flow{animation:flow 1s linear infinite}"
        "@keyframes lit{0%{opacity:0}5%,14%{opacity:1}28%,100%{opacity:0}}.lit{opacity:0;animation:lit 7s ease-out infinite}"
    )
    save("pipeline", w, h, "Change data capture pipeline: Product API, PostgreSQL, Debezium, Kafka, Go worker, Elasticsearch", b, css)


# ---------------------------------------------------------------- footer
def footer():
    w, h = 1200, 150

    def wave(y, amp):
        d = f"M0 {y}"
        for i in range(8):
            d += f"q150 {amp if i % 2 else -amp} 300 0"
        return d + f"V{h}H0Z"
    b = f'<defs><clipPath id="c"><rect width="{w}" height="{h}" rx="16"/></clipPath></defs><g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{VOID}"/>' + stars(random.Random(8), 60, w, 100)
    for i, (y, amp, op) in enumerate([(100, 34, .16), (112, 26, .22), (126, 20, .32)]):
        b += f'<path class="w" style="animation-duration:{18 - i * 4}s" d="{wave(y, amp)}" fill="{GOLD}" opacity="{op}"/>'
    b += text(600, 58, "Thanks for stopping by. Clear skies!", size=20, fill=INK, extra='text-anchor="middle"') + "</g>"
    save("footer", w, h, "Thanks for stopping by", b, "@keyframes w{to{transform:translateX(-600px)}}.w{animation:w 14s linear infinite}")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hero(); divider(); cards(); pipeline(); footer()
