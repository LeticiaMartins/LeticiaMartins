"""Gera assets/card-<projeto>-{light,dark}.svg, os cards de "Featured projects".

Cada card leva o print do projeto embutido (assets/project-<id>.jpg) para o SVG
funcionar dentro de <img> no README. Para trocar texto ou etiquetas, edite
PROJECTS e rode: python3 scripts/project_cards.py
"""
import base64
import io
import os
import textwrap
from html import escape

from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..")
PROJECTS = [
    ("ornella", "Ornella's News",
     "Forwards every post a friend makes on X to a WhatsApp group of friends, within minutes.",
     ["Node.js", "AWS", "WhatsApp"]),
    ("techrack", "The Tech Rack",
     "Bilingual tech review blog with scheduled publishing and affiliate links.",
     ["Astro", "MDX", "Vercel"]),
    ("jogaobuque", "Joga o Buquê",
     "SaaS where couples build their wedding website with RSVP, gift list and Pix.",
     ["Next.js", "Postgres", "Mercado Pago"]),
    ("site", "Personal website",
     "Portfolio in English and Portuguese, with light and dark themes.",
     ["React", "Vite", "Vercel"]),
]
W, IMG_H, PAD = 400, 225, 20
THEMES = {
    "light": dict(text="#1f2328", muted="#59636e", border="#d1d9e0", pill="#eff2f5"),
    "dark": dict(text="#e6edf3", muted="#9198a1", border="#3d444d", pill="#262c36"),
}


def image_b64(pid):
    im = Image.open(os.path.join(ROOT, "assets", f"project-{pid}.jpg")).convert("RGB")
    im = im.resize((800, 450), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80, optimize=True, progressive=True)
    return base64.b64encode(buf.getvalue()).decode()


def card(pid, title, desc, tags, img, c):
    lines = textwrap.wrap(desc, 54)
    y_title = IMG_H + 34
    y_desc = y_title + 24
    y_pill = y_desc + 18 * (max(len(lines), 2) - 1) + 20
    h = y_pill + 22 + PAD
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{escape(title)}">',
        '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}</style>',
        f'<clipPath id="c"><rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="8"/></clipPath>',
        f'<g clip-path="url(#c)"><image x="0" y="0" width="{W}" height="{IMG_H}" preserveAspectRatio="xMidYMin slice" '
        f'href="data:image/jpeg;base64,{img}"/></g>',
        f'<line x1="0" y1="{IMG_H}" x2="{W}" y2="{IMG_H}" stroke="{c["border"]}"/>',
        f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="8" fill="none" stroke="{c["border"]}"/>',
        f'<text x="{PAD}" y="{y_title}" font-size="16" font-weight="600" fill="{c["text"]}">{escape(title)}'
        f'<tspan fill="{c["muted"]}" font-weight="400"> ↗</tspan></text>',
    ]
    for i, line in enumerate(lines):
        out.append(f'<text x="{PAD}" y="{y_desc + 18*i}" font-size="13" fill="{c["muted"]}">{escape(line)}</text>')
    x = PAD
    for t in tags:
        w = round(len(t) * 6.6 + 22)
        out.append(f'<rect x="{x}" y="{y_pill}" width="{w}" height="22" rx="11" fill="{c["pill"]}"/>')
        out.append(f'<text x="{x + w/2}" y="{y_pill + 15}" font-size="12" fill="{c["text"]}" text-anchor="middle">{escape(t)}</text>')
        x += w + 6
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    for pid, title, desc, tags in PROJECTS:
        img = image_b64(pid)
        for theme, c in THEMES.items():
            with open(os.path.join(ROOT, "assets", f"card-{pid}-{theme}.svg"), "w") as f:
                f.write(card(pid, title, desc, tags, img, c))


if __name__ == "__main__":
    main()
