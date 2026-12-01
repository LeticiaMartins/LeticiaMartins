"""Gera assets/octocat-{light,dark}.svg: a Octocat do site com um balão que troca de frase.

Para trocar as frases, edite MESSAGES e rode: python3 scripts/octocat_card.py
"""
import base64
import os

ROOT = os.path.join(os.path.dirname(__file__), "..")
MESSAGES = [
    "Shipping payment methods in Go at Stone",
    "Night owl: 29 commits after midnight",
    "Studying Computer Science at UFABC",
    "Building Joga o Buquê on weekends",
]
TH = {
    "dark": dict(t="#e6edf3", m="#9198a1", b="#3d444d", p="#262c36", g="#3fb950"),
    "light": dict(t="#1f2328", m="#59636e", b="#d1d9e0", p="#eff2f5", g="#1a7f37"),
}
FONT = '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}'

def octo(c):
    W, H = 804, 262
    img = base64.b64encode(open(os.path.join(ROOT, "assets", "octocat.png"), "rb").read()).decode()
    msgs = MESSAGES
    n = len(msgs); dur = 3 * n
    css = ""
    texts = ""
    for i, m in enumerate(msgs):
        a = i * 100 / n; b = a + 100 / n
        css += f"@keyframes m{i}{{0%,{max(a-0.01,0):.2f}%{{opacity:0}}{a+2:.2f}%,{b-3:.2f}%{{opacity:1}}{b:.2f}%,100%{{opacity:0}}}}.m{i}{{opacity:0;animation:m{i} {dur}s infinite}}\n"
        texts += f'<text class="m{i}" x="300" y="128" font-size="17" font-weight="600" fill="{c["t"]}">{m}</text>'
    dots = "".join(f'<circle cx="{300 + i*14}" cy="160" r="4" fill="{c["b"]}"/><circle class="m{i}" cx="{300 + i*14}" cy="160" r="4" fill="{c["g"]}"/>' for i in range(n))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="My octocat saying what I am up to">
{FONT}
.bob{{animation:bob 3s ease-in-out infinite}}@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-8px)}}}}
.sh{{animation:sh 3s ease-in-out infinite;transform-origin:132px 258px}}@keyframes sh{{0%,100%{{transform:scaleX(1)}}50%{{transform:scaleX(.85)}}}}
{css}</style>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="6" fill="none" stroke="{c["b"]}"/>
<g class="bob"><image x="40" y="20" width="185" height="223" href="data:image/png;base64,{img}"/></g>
<path d="M262,92 h470 a14,14 0 0 1 14,14 v40 a14,14 0 0 1 -14,14 h-470 a14,14 0 0 1 -14,-14 v-14 l-14,-8 l14,-8 v-4 a14,14 0 0 1 14,-14 z" fill="{c["p"]}" stroke="{c["b"]}" transform="translate(0,-4)"/>
<text x="276" y="72" font-size="12" fill="{c["m"]}">currently</text>
{texts.replace('x="300"', 'x="276"')}
<g transform="translate(-24,26)">{dots}</g>
</svg>
'''


for th, c in TH.items():
    with open(os.path.join(ROOT, "assets", f"octocat-{th}.svg"), "w") as f:
        f.write(octo(c))
