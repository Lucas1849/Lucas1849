#!/usr/bin/env python3
"""
Gera um SVG animado da árvore de contribuições do GitHub com um vagalume
que voa de dia em dia e "acende" cada quadradinho em que houve contribuição.

Uso (no GitHub Actions):
    GITHUB_TOKEN=... python scripts/firefly.py --user Lucas1849 --out dist

Para testar localmente sem token:
    python scripts/firefly.py --sample --out dist

Só usa a biblioteca padrão do Python.
"""
import argparse
import json
import math
import os
import random
import urllib.request
from datetime import date, timedelta

# ---------------------------------------------------------------- dados ----

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date weekday contributionCount contributionLevel }
        }
      }
    }
  }
}
"""

LEVELS = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def fetch_calendar(user, token):
    body = json.dumps({"query": QUERY, "variables": {"login": user}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "firefly-contrib",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"Erro da API do GitHub: {data['errors']}")
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = []
    for w in cal["weeks"]:
        weeks.append(
            [
                {
                    "date": d["date"],
                    "weekday": d["weekday"],
                    "count": d["contributionCount"],
                    "level": LEVELS.get(d["contributionLevel"], 0),
                }
                for d in w["contributionDays"]
            ]
        )
    return cal["totalContributions"], weeks


def sample_calendar(seed=7):
    rnd = random.Random(seed)
    end = date.today()
    start = end - timedelta(days=364)
    start -= timedelta(days=(start.weekday() + 1) % 7)  # domingo
    weeks, week, total = [], [], 0
    d = start
    while d <= end:
        wd = (d.weekday() + 1) % 7
        busy = 0.25 + 0.5 * (math.sin(d.toordinal() / 23) + 1) / 2
        n = 0 if rnd.random() > busy else rnd.choice([1, 1, 2, 3, 4, 6, 9, 14])
        lvl = 0 if n == 0 else 1 if n <= 2 else 2 if n <= 4 else 3 if n <= 8 else 4
        total += n
        week.append({"date": d.isoformat(), "weekday": wd, "count": n, "level": lvl})
        if wd == 6:
            weeks.append(week)
            week = []
        d += timedelta(days=1)
    if week:
        weeks.append(week)
    return total, weeks


# ---------------------------------------------------------------- temas ----

THEMES = {
    "dark": {
        "levels": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
        "lit": ["#161b22", "#6b5410", "#a88214", "#e0ad1f", "#ffd84d"],
        "flash": "#fff6c4",
        "text": "#8b949e",
        "body": "#5a463b",
        "body_stroke": "#c9b8a8",
        "head": "#3b2e27",
        "limb": "#b9a596",
        "pronotum": "#f08a4b",
        "wing": "rgba(220,235,255,0.55)",
        "glow": "#ffe066",
        "lamp": "#fff4a3",
    },
    "light": {
        "levels": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "lit": ["#ebedf0", "#ffeaa0", "#ffd54f", "#ffb300", "#f08c00"],
        "flash": "#fff3b0",
        "text": "#57606a",
        "body": "#4a3a31",
        "body_stroke": "#2b211c",
        "head": "#2b211c",
        "limb": "#2b211c",
        "pronotum": "#e8743b",
        "wing": "rgba(120,150,190,0.40)",
        "glow": "#ffc61a",
        "lamp": "#ffe45c",
    },
}

MONTHS = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]

CELL, GAP = 10, 3
STEP = CELL + GAP
LEFT, TOP = 34, 34
RADIUS = 2


def firefly_markup(t):
    """Vagalume original, centrado em (0,0), virado para a direita."""
    return f"""
    <g class="bob"><g transform="scale(1.45)">
      <circle r="13" fill="url(#halo)" class="halo"/>
      <g class="wings">
        <ellipse cx="-1" cy="-4.6" rx="5.2" ry="2.3" transform="rotate(-18 -1 -4.6)" fill="{t['wing']}"/>
        <ellipse cx="0.5" cy="-4.2" rx="4.6" ry="2" transform="rotate(-6 0.5 -4.2)" fill="{t['wing']}"/>
      </g>
      <path d="M-1.5 2.2 l-1 2.6 M0.5 2.4 l0 2.6 M2.4 2 l1 2.4" stroke="{t['limb']}" stroke-width="0.8" stroke-linecap="round"/>
      <ellipse cx="-5" cy="0.8" rx="4.4" ry="3" fill="{t['lamp']}" class="lamp"/>
      <path d="M-6.2 -1.6 v4.6 M-4 -2 v5.4" stroke="{t['glow']}" stroke-width="0.6" opacity="0.7"/>
      <ellipse cx="0" cy="0" rx="3" ry="2.5" fill="{t['body']}" stroke="{t['body_stroke']}" stroke-width="0.5"/>
      <ellipse cx="2.8" cy="-0.5" rx="1.8" ry="1.9" fill="{t['pronotum']}"/>
      <circle cx="4.8" cy="-0.2" r="1.4" fill="{t['head']}"/>
      <path d="M5.4 -1.2 q2 -2.6 3.8 -3.2 M5.8 -0.8 q2.6 -1.4 4.2 -1.2" stroke="{t['limb']}" stroke-width="0.6" fill="none" stroke-linecap="round"/>
    </g></g>"""


def build_svg(total, weeks, theme):
    t = THEMES[theme]
    n_weeks = len(weeks)
    width = LEFT + n_weeks * STEP + 12
    grid_h = 7 * STEP
    height = TOP + grid_h + 26

    # células
    cells = []
    for wi, week in enumerate(weeks):
        for d in week:
            x = LEFT + wi * STEP
            y = TOP + d["weekday"] * STEP
            cells.append({**d, "wi": wi, "x": x, "y": y,
                          "cx": x + CELL / 2, "cy": y + CELL / 2})

    # rota em "zigue-zague" pelas colunas, só pelos dias com contribuição
    def order_key(c):
        return (c["wi"], c["weekday"] if c["wi"] % 2 == 0 else -c["weekday"])

    visits = sorted([c for c in cells if c["level"] > 0], key=order_key)

    start = (-20.0, TOP - 14.0)
    exit_ = (width + 20.0, TOP - 14.0)
    hover = -5.0  # o vagalume paira um pouco acima do quadradinho

    points = [start] + [(c["cx"], c["cy"] + hover) for c in visits] + [exit_]
    dists = [0.0]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        dists.append(dists[-1] + math.hypot(x1 - x0, y1 - y0))

    travel = min(max(len(visits) * 0.16, 10.0), 48.0)  # segundos de voo
    speed = dists[-1] / travel
    times = [d / speed for d in dists]
    hold = 2.2  # tudo aceso antes de voltar ao normal
    total_t = times[-1] + hold
    fade_a = (total_t - 1.4) / total_t * 100
    fade_b = (total_t - 0.3) / total_t * 100

    def pct(sec):
        return max(0.0, min(100.0, sec / total_t * 100))

    css = []
    css.append(
        f"""
    .lbl{{font:9px -apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;fill:{t['text']}}}
    .cell{{transform-box:fill-box;transform-origin:center}}
    .fly{{animation:route {total_t:.2f}s linear infinite}}
    .bob{{animation:bob .9s ease-in-out infinite alternate}}
    .wings{{transform-box:fill-box;transform-origin:50% 100%;animation:flap .11s linear infinite alternate}}
    .lamp{{animation:lamp 1.3s ease-in-out infinite alternate}}
    .halo{{animation:halo 1.3s ease-in-out infinite alternate}}
    @keyframes bob{{from{{transform:translateY(-1.2px)}}to{{transform:translateY(1.2px)}}}}
    @keyframes flap{{from{{transform:scaleY(1)}}to{{transform:scaleY(.35)}}}}
    @keyframes lamp{{from{{opacity:.75}}to{{opacity:1}}}}
    @keyframes halo{{from{{opacity:.55;transform:scale(.85)}}to{{opacity:1;transform:scale(1.1)}}}}
    @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.fly{{display:none}}}}"""
    )

    # rota do vagalume
    frames = []
    for (x, y), sec in zip(points, times):
        frames.append(f"{pct(sec):.3f}%{{transform:translate({x:.1f}px,{y:.1f}px)}}")
    frames.append(f"100%{{transform:translate({exit_[0]:.1f}px,{exit_[1]:.1f}px)}}")
    css.append("@keyframes route{" + "".join(frames) + "}")

    # cada dia visitado acende quando o vagalume chega
    lit_ids = {}
    for i, c in enumerate(visits):
        arrive = times[i + 1]
        p = pct(arrive)
        p0 = max(0.0, p - 0.01)
        p1 = pct(arrive + 0.35)
        base, lit = t["levels"][c["level"]], t["lit"][c["level"]]
        lit_ids[(c["wi"], c["weekday"])] = i
        css.append(
            f"@keyframes k{i}{{0%,{p0:.3f}%{{fill:{base};transform:scale(1)}}"
            f"{p:.3f}%{{fill:{t['flash']};transform:scale(1.45)}}"
            f"{p1:.3f}%,{fade_a:.3f}%{{fill:{lit};transform:scale(1)}}"
            f"{fade_b:.3f}%,100%{{fill:{base};transform:scale(1)}}}}"
            f".k{i}{{animation:k{i} {total_t:.2f}s linear infinite}}"
        )

    out = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" '
        f'aria-label="Árvore de contribuições com um vagalume acendendo cada dia com contribuição">'
    )
    out.append(f"<title>{total} contribuições no último ano</title>")
    out.append(
        f"""<defs><radialGradient id="halo">
      <stop offset="0" stop-color="{t['glow']}" stop-opacity=".9"/>
      <stop offset=".35" stop-color="{t['glow']}" stop-opacity=".35"/>
      <stop offset="1" stop-color="{t['glow']}" stop-opacity="0"/>
    </radialGradient></defs>"""
    )
    out.append("<style>" + "\n".join(css) + "</style>")

    # rótulos de meses e dias
    last_month = None
    for wi, week in enumerate(weeks):
        m = int(week[0]["date"][5:7])
        if m != last_month:
            if wi < n_weeks - 2 and (wi > 0 or week[0]["weekday"] == 0):
                out.append(f'<text class="lbl" x="{LEFT + wi * STEP}" y="{TOP - 7}">{MONTHS[m - 1]}</text>')
            last_month = m
    for row, name in ((1, "Seg"), (3, "Qua"), (5, "Sex")):
        out.append(f'<text class="lbl" x="4" y="{TOP + row * STEP + 8.5}">{name}</text>')

    # grade
    for c in cells:
        cls = "cell"
        key = (c["wi"], c["weekday"])
        if key in lit_ids:
            cls += f" k{lit_ids[key]}"
        out.append(
            f'<rect class="{cls}" x="{c["x"]}" y="{c["y"]}" width="{CELL}" height="{CELL}" '
            f'rx="{RADIUS}" fill="{t["levels"][c["level"]]}"/>'
        )

    # rodapé: total + legenda
    fy = TOP + grid_h + 14
    out.append(f'<text class="lbl" x="{LEFT}" y="{fy}">{total} contribuições no último ano</text>')
    lx = width - 12 - 5 * STEP - 34
    out.append(f'<text class="lbl" x="{lx - 34}" y="{fy}">Menos</text>')
    for i in range(5):
        out.append(
            f'<rect x="{lx + i * STEP}" y="{fy - 8.5}" width="{CELL}" height="{CELL}" rx="{RADIUS}" fill="{t["levels"][i]}"/>'
        )
    out.append(f'<text class="lbl" x="{lx + 5 * STEP + 2}" y="{fy}">Mais</text>')

    # vagalume
    out.append(f'<g class="fly">{firefly_markup(t)}</g>')
    out.append("</svg>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GITHUB_USER"))
    ap.add_argument("--out", default="dist")
    ap.add_argument("--sample", action="store_true", help="usa dados fictícios (teste local)")
    args = ap.parse_args()

    if args.sample:
        total, weeks = sample_calendar()
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token or not args.user:
            raise SystemExit("Defina GITHUB_TOKEN e --user (ou use --sample).")
        total, weeks = fetch_calendar(args.user, token)

    os.makedirs(args.out, exist_ok=True)
    for theme in THEMES:
        path = os.path.join(args.out, f"firefly-{theme}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(build_svg(total, weeks, theme))
        print("gerado:", path)


if __name__ == "__main__":
    main()
