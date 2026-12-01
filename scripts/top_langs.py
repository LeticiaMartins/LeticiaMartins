"""Gera assets/top-langs-{light,dark}.svg com as linguagens mais usadas.

Soma os bytes de cada linguagem em todos os repositórios da conta (públicos e,
se o token permitir, privados), ignorando forks. O peso de cada linguagem é
sqrt(bytes) * sqrt(nº de repos que a usam), como o size_weight/count_weight do
github-readme-stats, para que um repo com HTML exportado não domine o gráfico. Só as porcentagens vão para o
SVG; nenhum nome de repositório aparece.
"""
import json
import os
import urllib.request
from html import escape

USER = os.environ.get("GH_USER", "LeticiaMartins")
TOKEN = os.environ["GH_TOKEN"]
TOP = 8
IGNORE = {"TeX", "Jupyter Notebook", "MDX"}  # relatório, notebook e conteúdo de blog

QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER, isFork: false) {
      pageInfo { hasNextPage endCursor }
      nodes {
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def gql(variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]["repositories"]


def collect():
    sizes, counts, colors, cursor = {}, {}, {}, None
    while True:
        page = gql({"login": USER, "cursor": cursor})
        for repo in page["nodes"]:
            for e in repo["languages"]["edges"]:
                name = e["node"]["name"]
                if name in IGNORE:
                    continue
                sizes[name] = sizes.get(name, 0) + e["size"]
                counts[name] = counts.get(name, 0) + 1
                colors[name] = e["node"]["color"] or "#8b949e"
        if not page["pageInfo"]["hasNextPage"]:
            weights = {n: (sizes[n] * counts[n]) ** 0.5 for n in sizes}
            return weights, colors
        cursor = page["pageInfo"]["endCursor"]


def render(langs, colors, theme):
    text = "#1f2328" if theme == "light" else "#e6edf3"
    muted = "#59636e" if theme == "light" else "#9198a1"
    border = "#d1d9e0" if theme == "light" else "#3d444d"
    w, pad = 400, 24
    bar_w = w - 2 * pad
    rows = (len(langs) + 1) // 2
    h = 86 + rows * 24 + 12

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="Linguagens mais usadas">',
        '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}</style>',
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="6" fill="none" stroke="{border}"/>',
        f'<text x="{pad}" y="34" font-size="15" font-weight="600" fill="{text}">Most Used Languages</text>',
        f'<clipPath id="bar"><rect x="{pad}" y="50" width="{bar_w}" height="8" rx="4"/></clipPath>',
        '<g clip-path="url(#bar)">',
    ]
    x = pad
    for name, pct in langs:
        seg = bar_w * pct / 100
        parts.append(f'<rect x="{x:.2f}" y="50" width="{seg + 0.5:.2f}" height="8" fill="{colors[name]}"/>')
        x += seg
    parts.append("</g>")

    col_w = bar_w / 2
    for i, (name, pct) in enumerate(langs):
        cx = pad + (i % 2) * col_w
        cy = 86 + (i // 2) * 24
        parts.append(f'<circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{colors[name]}"/>')
        parts.append(
            f'<text x="{cx + 16}" y="{cy}" font-size="12" fill="{text}">{escape(name)} '
            f'<tspan fill="{muted}">{pct:.1f}%</tspan></text>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    sizes, colors = collect()
    total = sum(sizes.values())
    ranked = sorted(sizes.items(), key=lambda kv: kv[1], reverse=True)
    langs = [(n, s * 100 / total) for n, s in ranked[:TOP]]
    rest = 100 - sum(p for _, p in langs)
    if rest >= 0.1:
        langs.append(("Other", rest))
        colors["Other"] = "#8b949e"
    out = os.path.join(os.path.dirname(__file__), "..", "assets")
    for theme in ("light", "dark"):
        with open(os.path.join(out, f"top-langs-{theme}.svg"), "w") as f:
            f.write(render(langs, colors, theme))
    for n, p in langs:
        print(f"{n:20s} {p:5.1f}%")


if __name__ == "__main__":
    main()
