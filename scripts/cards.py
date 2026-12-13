#!/usr/bin/env python3
"""Gera os cards ilustrados dos projetos em assets/cards/*.svg.

Edite a lista CARDS e rode:  python scripts/cards.py
"""
import os
from xml.sax.saxutils import escape

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',monospace"
W, H = 440, 230
PX, PY, PW, PH = 16, 16, 168, 198  # painel da ilustração


# ------------------------------------------------------------ ilustrações --

def art_hub(a):
    bars = [(14, 40, 62), (40, 54, 50), (70, 68, 40), (96, 82, 46), (120, 96, 30)]
    g = [f'<rect x="12" y="22" width="144" height="122" rx="9" fill="#0d1117" stroke="{a}" stroke-opacity=".5"/>',
         '<circle cx="23" cy="32" r="2.6" fill="#ff5f56"/><circle cx="32" cy="32" r="2.6" fill="#ffbd2e"/>'
         '<circle cx="41" cy="32" r="2.6" fill="#27c93f"/>',
         '<rect x="12" y="42" width="32" height="102" fill="#161b22"/>']
    for i in range(5):
        g.append(f'<rect x="18" y="{52 + i * 16}" width="20" height="5" rx="2.5" fill="#30363d"/>')
    g.append(f'<rect x="18" y="52" width="20" height="5" rx="2.5" fill="{a}"/>')
    for i, (x, y, w) in enumerate(bars):
        g.append(f'<rect x="{50 + x * 0.55:.0f}" y="{y + 8}" width="{w}" height="8" rx="4" fill="{a}" opacity="{1 - i * 0.13:.2f}"/>')
    for x in range(52, 156, 20):
        g.append(f'<line x1="{x}" y1="50" x2="{x}" y2="140" stroke="#21262d"/>')
    g.append('<g transform="translate(22 156)"><rect width="124" height="28" rx="14" fill="#1f6f3f"/>'
             '<circle cx="16" cy="14" r="5" fill="#3fb950"/>'
             f'<text x="30" y="18.5" font-family="{FONT}" font-size="12" font-weight="700" fill="#e6ffed">MVP · em uso</text></g>')
    return "".join(g)


def art_tree(a):
    nodes = {"r": (84, 40), "a": (46, 86), "b": (122, 86), "c": (26, 134), "d": (66, 134), "e": (142, 134)}
    edges = [("r", "a"), ("r", "b"), ("a", "c"), ("a", "d"), ("b", "e")]
    vals = {"r": "42", "a": "17", "b": "68", "c": "8", "d": "25", "e": "91"}
    g = [f'<line x1="{nodes[u][0]}" y1="{nodes[u][1]}" x2="{nodes[v][0]}" y2="{nodes[v][1]}" stroke="{a}" stroke-width="2" opacity=".6"/>'
         for u, v in edges]
    for k, (x, y) in nodes.items():
        fill = a if k == "r" else "#0d1117"
        tc = "#0d1117" if k == "r" else "#e6edf3"
        g.append(f'<circle cx="{x}" cy="{y}" r="15" fill="{fill}" stroke="{a}" stroke-width="2"/>'
                 f'<text x="{x}" y="{y + 4.5}" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" fill="{tc}">{vals[k]}</text>')
    g.append(f'<text x="84" y="178" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{a}">balance = 0</text>')
    return "".join(g)


def art_list(a):
    g = []
    for i, v in enumerate(["3", "7", "1"]):
        y = 34 + i * 52
        g.append(f'<rect x="22" y="{y}" width="62" height="32" rx="7" fill="#0d1117" stroke="{a}" stroke-width="2"/>'
                 f'<line x1="62" y1="{y}" x2="62" y2="{y + 32}" stroke="{a}" stroke-width="2"/>'
                 f'<text x="42" y="{y + 21}" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="#e6edf3">{v}</text>'
                 f'<circle cx="73" cy="{y + 16}" r="3" fill="{a}"/>')
        if i < 2:
            g.append(f'<path d="M73 {y + 19} V{y + 44} H48 V{y + 50}" fill="none" stroke="{a}" stroke-width="2"/>'
                     f'<path d="M44 {y + 46} L48 {y + 52} L52 {y + 46}" fill="none" stroke="{a}" stroke-width="2"/>')
    g.append(f'<text x="58" y="182" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{a}">None</text>')
    # pilha
    for i in range(4):
        op = 1 - i * 0.2
        g.append(f'<rect x="104" y="{140 - i * 24}" width="46" height="20" rx="5" fill="{a}" opacity="{op:.2f}"/>')
    g.append(f'<text x="127" y="38" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{a}">push</text>'
             f'<path d="M127 44 V58" stroke="{a}" stroke-width="2"/><path d="M123 54 L127 60 L131 54" fill="none" stroke="{a}" stroke-width="2"/>')
    return "".join(g)


def art_terminal(a):
    lines = [(f'<tspan fill="{a}">&gt;&gt;&gt;</tspan> n = int(input())', 0),
             (f'<tspan fill="{a}">&gt;&gt;&gt;</tspan> for i in range(n):', 0),
             ('...&#160;&#160;&#160;&#160;print(i * 2)', 0),
             ('0', 1), ('2', 1), ('4', 1)]
    g = [f'<rect x="10" y="24" width="148" height="150" rx="10" fill="#0d1117" stroke="{a}" stroke-opacity=".5"/>',
         '<rect x="10" y="24" width="148" height="20" rx="10" fill="#161b22"/><rect x="10" y="36" width="148" height="8" fill="#161b22"/>',
         '<circle cx="22" cy="34" r="2.6" fill="#ff5f56"/><circle cx="31" cy="34" r="2.6" fill="#ffbd2e"/><circle cx="40" cy="34" r="2.6" fill="#27c93f"/>']
    for i, (txt, out) in enumerate(lines):
        col = "#8b949e" if out else "#e6edf3"
        g.append(f'<text x="18" y="{64 + i * 17}" font-family="{MONO}" font-size="9.6" fill="{col}">{txt}</text>')
    g.append(f'<rect x="18" y="{64 + 6 * 17 - 9}" width="6" height="11" fill="{a}"><animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    return "".join(g)


def art_file(a):
    g = [f'<path d="M30 22 H112 L138 48 V176 H30 Z" fill="#0d1117" stroke="{a}" stroke-width="2"/>',
         f'<path d="M112 22 V48 H138" fill="none" stroke="{a}" stroke-width="2"/>',
         f'<text x="40" y="42" font-family="{MONO}" font-size="10" fill="{a}">pessoas.txt</text>']
    rows = [("Ana", "23"), ("Bruno", "31"), ("Carla", "19"), ("Davi", "27"), ("Eva", "45")]
    for i, (n, idade) in enumerate(rows):
        y = 70 + i * 21
        g.append(f'<text x="40" y="{y}" font-family="{MONO}" font-size="11" fill="#e6edf3">{n}</text>'
                 f'<text x="126" y="{y}" text-anchor="end" font-family="{MONO}" font-size="11" fill="#8b949e">{idade}</text>')
        g.append(f'<line x1="40" y1="{y + 7}" x2="128" y2="{y + 7}" stroke="#21262d"/>')
    g.append(f'<g transform="translate(112 150)"><circle r="17" fill="{a}"/>'
             '<path d="M-7 0 h14 M0 -7 v14" stroke="#0d1117" stroke-width="3.2" stroke-linecap="round"/></g>')
    return "".join(g)


def art_blocks(a):
    def block(x, y, w, color, text, hat=False):
        notch = f"M{x} {y + 4} q0 -4 4 -4 h8 l4 4 h8 l4 -4 h{w - 28} q4 0 4 4"
        if hat:
            notch = f"M{x} {y + 8} q{w / 4} -14 {w / 2} -6 h{w / 2 - 4} q4 0 4 4"
        d = (f"{notch} v18 q0 4 -4 4 h-{w - 28} l-4 4 h-8 l-4 -4 h-8 q-4 0 -4 -4 Z")
        return (f'<path d="{d}" fill="{color}"/>'
                f'<text x="{x + 9}" y="{y + 17}" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#fff">{text}</text>')
    g = [block(14, 26, 120, "#d4a017", "quando clicado", hat=True),
         block(14, 52, 136, a, "repita 10 vezes"),
         f'<rect x="14" y="74" width="14" height="58" fill="{a}"/>',
         block(28, 78, 120, "#4c97ff", "mova 10 passos"),
         block(28, 104, 120, "#9966ff", "diga Olá!"),
         block(14, 130, 136, a, "fim")]
    g.append(f'<g transform="translate(84 176)">'
             '<circle r="9" fill="#2ea043"/><path d="M-3 -4.5 L4.5 0 L-3 4.5 Z" fill="#fff"/></g>')
    return "".join(g)


# ------------------------------------------------------------------ cards --

CARDS = [
    dict(file="apoio-hub", accent="#4f8cff", art=art_hub,
         tag="Apoio Consultoria Jr.", title=["Apoio Hub"], repo="Gerenciamento-de-Projetos",
         desc=["Gestão de projetos da empresa júnior.", "Gera o cronograma de etapas sozinho", "a partir do início e dos dias úteis."],
         chips=["React", "FastAPI", "SQLAlchemy"]),
    dict(file="estrutura-de-dados-2", accent="#a371f7", art=art_tree,
         tag="UFU · Gestão da Informação", title=["Estrutura de", "Dados II"], repo="Estrutura-de-Dados-II",
         desc=["Exercícios e projetos da disciplina,", "com árvores e estruturas avançadas."],
         chips=["Python"]),
    dict(file="estrutura-de-dados-1", accent="#2bb3a3", art=art_list,
         tag="UFU · Gestão da Informação", title=["Estrutura de", "Dados I"], repo="Estrutura-de-Dados-I",
         desc=["Listas, pilhas, filas e afins:", "exercícios e projetos da disciplina."],
         chips=["Python"]),
    dict(file="programacao-de-computadores", accent="#e3b341", art=art_terminal,
         tag="UFU · Gestão da Informação", title=["Programação de", "Computadores"], repo="Programacao-de-Computadores-",
         desc=["Os primeiros passos em lógica", "e Python na graduação."],
         chips=["Python"]),
    dict(file="cadastro-em-arquivo", accent="#f0675a", art=art_file,
         tag="Curso em Vídeo", title=["Cadastro em", "Arquivo"], repo="Projeto-CursoEmVdeo",
         desc=["Simula o cadastro de pessoas,", "guardando os dados em arquivo."],
         chips=["Python", "Arquivos"]),
    dict(file="scratch", accent="#ff8c1a", art=art_blocks,
         tag="CS50x · Harvard", title=["Projeto", "Scratch"], repo="Scratch-Project",
         desc=["Projeto do CS50 que introduz", "lógica de programação com blocos."],
         chips=["Scratch"]),
]


def chip_width(text):
    return 16 + len(text) * 6.1


def render(c):
    a = c["accent"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
           f'aria-label="{escape(" ".join(c["title"]))}">',
           f'<defs><linearGradient id="p" x1="0" y1="0" x2="1" y2="1">'
           f'<stop offset="0" stop-color="{a}" stop-opacity=".28"/><stop offset="1" stop-color="{a}" stop-opacity=".06"/></linearGradient></defs>',
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="#0f141b" stroke="#30363d"/>',
           f'<g transform="translate({PX} {PY})"><rect width="{PW}" height="{PH}" rx="12" fill="url(#p)"/>{c["art"](a)}</g>']
    x = PX + PW + 18
    tw = chip_width(c["tag"]) - 4
    out.append(f'<rect x="{x}" y="22" width="{tw:.0f}" height="20" rx="10" fill="{a}" fill-opacity=".16" stroke="{a}" stroke-opacity=".5"/>'
               f'<text x="{x + 9}" y="35.5" font-family="{FONT}" font-size="10.5" font-weight="600" fill="{a}">{escape(c["tag"])}</text>')
    y = 70
    for line in c["title"]:
        out.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="21" font-weight="800" fill="#f0f6fc">{escape(line)}</text>')
        y += 24
    out.append(f'<text x="{x}" y="{y - 4}" font-family="{MONO}" font-size="10" fill="#7d8590">{escape(c["repo"])}</text>')
    y += 16
    for line in c["desc"]:
        out.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="11.5" fill="#b1bac4">{escape(line)}</text>')
        y += 16
    cx = x
    for ch in c["chips"]:
        w = chip_width(ch)
        out.append(f'<rect x="{cx}" y="190" width="{w:.0f}" height="22" rx="6" fill="#21262d"/>'
                   f'<text x="{cx + 8}" y="205" font-family="{FONT}" font-size="11" fill="#e6edf3">{escape(ch)}</text>')
        cx += w + 6
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    dest = os.path.join(here, "..", "assets", "cards")
    os.makedirs(dest, exist_ok=True)
    for c in CARDS:
        with open(os.path.join(dest, c["file"] + ".svg"), "w", encoding="utf-8") as f:
            f.write(render(c))
        print("gerado:", c["file"])
