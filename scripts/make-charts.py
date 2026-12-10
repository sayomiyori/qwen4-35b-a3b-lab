#!/usr/bin/env python3
"""Генератор графиков для assets/dashboard.

Один источник цифр, один стиль. Запуск:
    python3 scripts/make-charts.py

Выход: assets/dashboard/chart-*.svg. Правь DATA и перегенерируй - руками
координаты не трогаем, потому что расхождение подписи и длины столбика
и есть та самая ложь в дэшборде.
"""
from pathlib import Path
import html

OUT = Path(__file__).resolve().parent.parent / "assets" / "dashboard"
OUT.mkdir(parents=True, exist_ok=True)

BG, STROKE, TEXT, MUTED, DIM = "#121417", "#262A30", "#F4F6F8", "#9AA1AB", "#6B7280"
ACCENT, MUTED_BAR, TRACK = "#D6403A", "#4A5058", "#1B1E22"

STYLE = """  <style>
    .s { font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }
    .m { font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-variant-numeric: tabular-nums; }
  </style>"""

# ---------------------------------------------------------------- data

SINGLE_GPU = [
    # (engine, weights, short code, long code / B-tree, accent?)
    ("seppia v0.6.4 cu134", "stock UD-IQ4_XS + DFlash2, seal2 512K", 640.9, 475.4, True),
    ("seppia v0.6.3", "Unbound IQ4_XS + DFlash2, int8 262K", 565.0, 507.6, False),
    ("seppia v0.6.3", "Unbound IQ4_XS + DFlash2, seal2 512K", 540.0, 439.7, False),
    ("Strata fork", "Unbound IQ3_XXS + DFlash2", 398.0, 404.5, False),
    ("llama.cpp b13004", "Unbound IQ3_XXS, MTP n=4", 213.0, 222.0, False),
    ("Maya v1.2.8", "stock UD-IQ4_XS, auto draft", 155.0, 128.0, False),
]

DEPTH = [
    # (label, prefill, decode, is_real_text?)
    ("32K", 7315, 203, False),
    ("100K", 7069, 173, False),
    ("132K", 6767, 246, True),
    ("256K", 6149, 205, False),
    ("484K", 5478, 231, True),
    ("512K", 5296, 189, False),
]

SCALING = [
    # (label, [aggregate at 1,4,8,16,24 streams], accent?)
    ("QEngine TP3 · 3 cards · 262K", [458.7, 935.1, 1313.5, 1611.0, None], True),
    ("QEngine TP2 · 2 cards · 262K", [414.2, 865.0, 1222.0, 1549.0, None], False),
    ("Strata split · 3 cards · MTP", [173.5, 560.6, 829.5, None, None], False),
    ("vLLM PP2 · 2 cards · 8K", [182.2, 539.7, 853.4, None, 1697.4], False),
]
STREAMS = [1, 4, 8, 16, 24]

PREFIX = [
    ("seppia", 0.61, 0.00, 5098),
    ("Strata", 1.22, 0.06, 5093),
]


def head(w, h, title, desc):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(desc)}">
  <title>{html.escape(title)}</title>
  <desc>{html.escape(desc)}</desc>
{STYLE}
  <rect width="{w}" height="{h}" rx="16" fill="{BG}" stroke="{STROKE}" stroke-width="1"/>'''


def esc(v):
    return html.escape(str(v))


# ---------------------------------------------------------------- chart 1

def chart_engines():
    W, ROW, PAD_T, TOP = 1060, 62, 96, 60
    H = PAD_T + ROW * len(SINGLE_GPU) + TOP
    x0, x1 = 322, 1010
    vmax = 700.0
    px = lambda v: x0 + (x1 - x0) * (v / vmax)

    out = [head(W, H, "Single RTX 3090: decode speed by engine",
                "Decode tokens per second on one RTX 3090, short code and long code, greedy")]

    out.append(f'  <text x="40" y="46" class="s" font-size="21" font-weight="600" fill="{TEXT}">Single RTX 3090: decode speed by engine</text>')
    out.append(f'  <text x="40" y="70" class="m" font-size="11.5" fill="{MUTED}">tok/s · greedy T=0 · thinking off · HTTP end-to-end · best config in red</text>')

    # legend
    out.append(f'  <rect x="{x0}" y="78" width="11" height="11" rx="3" fill="{ACCENT}"/>')
    out.append(f'  <text x="{x0+18}" y="88" class="m" font-size="11" fill="{TEXT}">short code (600 tok)</text>')
    out.append(f'  <rect x="{x0+212}" y="78" width="11" height="11" rx="3" fill="{MUTED_BAR}"/>')
    out.append(f'  <text x="{x0+230}" y="88" class="m" font-size="11" fill="{TEXT}">long code / B-tree</text>')

    for tick in range(0, 701, 100):
        x = px(tick)
        out.append(f'  <line x1="{x:.1f}" y1="{PAD_T}" x2="{x:.1f}" y2="{H-TOP}" stroke="{TRACK}" stroke-width="1"/>')
        out.append(f'  <text x="{x:.1f}" y="{H-TOP+22}" text-anchor="middle" class="m" font-size="10.5" fill="{DIM}">{tick}</text>')

    for i, (eng, wts, short, lng, accent) in enumerate(SINGLE_GPU):
        y = PAD_T + i * ROW
        bh = 15
        out.append(f'  <text x="{x0-18}" y="{y+20}" text-anchor="end" class="s" font-size="13" font-weight="600" fill="{TEXT}">{esc(eng)}</text>')
        out.append(f'  <text x="{x0-18}" y="{y+36}" text-anchor="end" class="m" font-size="9.8" fill="{DIM}">{esc(wts)}</text>')
        out.append(f'  <rect x="{x0}" y="{y+6}" width="{px(short)-x0:.1f}" height="{bh}" rx="4" fill="{ACCENT if accent else ACCENT}"/>')
        out.append(f'  <text x="{px(short)+8:.1f}" y="{y+18}" class="m" font-size="11.5" font-weight="600" fill="{TEXT}">{short}</text>')
        out.append(f'  <rect x="{x0}" y="{y+26}" width="{px(lng)-x0:.1f}" height="{bh}" rx="4" fill="{MUTED_BAR}"/>')
        out.append(f'  <text x="{px(lng)+8:.1f}" y="{y+38}" class="m" font-size="11.5" fill="{MUTED}">{lng}</text>')

    out.append("</svg>")
    (OUT / "chart-engines-single-gpu.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- chart 2

def chart_depth():
    W, H = 1060, 420
    x0, x1, y0, y1 = 80, 990, 110, 300
    dmax = 6000.0
    px = lambda i: x0 + (x1 - x0) * (i / (len(DEPTH) - 1))
    py = lambda v: y1 - (y1 - y0) * (v / dmax)

    out = [head(W, H, "Long context on one RTX 3090: prefill and decode vs prompt length",
                "Prefill and decode tokens per second at increasing prompt depth, seppia seal2 512K")]
    out.append(f'  <text x="40" y="46" class="s" font-size="21" font-weight="600" fill="{TEXT}">Long context: prefill and decode vs prompt depth</text>')
    out.append(f'  <text x="40" y="70" class="m" font-size="11.5" fill="{MUTED}">one RTX 3090 · seppia seal2 / 512K · solid = prefill, dashed = decode · hollow dot = real text, solid dot = synthetic needle</text>')

    for tick in range(0, 6001, 1500):
        y = py(tick)
        out.append(f'  <line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{TRACK}" stroke-width="1"/>')
        out.append(f'  <text x="{x0-10}" y="{y+4:.1f}" text-anchor="end" class="m" font-size="10.5" fill="{DIM}">{tick}</text>')

    pre = " ".join(f"{px(i):.1f},{py(d[1]):.1f}" for i, d in enumerate(DEPTH))
    dec = " ".join(f"{px(i):.1f},{py(d[2]):.1f}" for i, d in enumerate(DEPTH))
    out.append(f'  <polyline points="{pre}" fill="none" stroke="{ACCENT}" stroke-width="2.4" stroke-linejoin="round"/>')
    out.append(f'  <polyline points="{dec}" fill="none" stroke="{MUTED_BAR}" stroke-width="2.4" stroke-dasharray="6 5" stroke-linejoin="round"/>')

    for i, (label, p, d, real) in enumerate(DEPTH):
        x = px(i)
        out.append(f'  <text x="{x:.1f}" y="{y1+24}" text-anchor="middle" class="m" font-size="11" fill="{MUTED}">{esc(label)}</text>')
        out.append(f'  <circle cx="{x:.1f}" cy="{py(p):.1f}" r="4.5" fill="{BG}" stroke="{ACCENT}" stroke-width="2"/>')
        out.append(f'  <circle cx="{x:.1f}" cy="{py(d):.1f}" r="4.5" fill="{MUTED_BAR if not real else BG}" stroke="{MUTED_BAR}" stroke-width="2"/>')
        out.append(f'  <text x="{x:.1f}" y="{py(p)-10:.1f}" text-anchor="middle" class="m" font-size="10.5" fill="{TEXT}">{p}</text>')
        out.append(f'  <text x="{x:.1f}" y="{py(d)+18:.1f}" text-anchor="middle" class="m" font-size="10.5" fill="{MUTED}">{d}</text>')

    out.append(f'  <text x="{x1}" y="{y1+52}" text-anchor="end" class="m" font-size="10.5" fill="{DIM}">prompt tokens per second · decode excluding TTFT</text>')
    out.append("</svg>")
    (OUT / "chart-long-context.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- chart 3

def chart_scaling():
    W, H = 1060, 430
    x0, x1, y0, y1 = 90, 990, 110, 310
    amax = 1800.0
    px = lambda i: x0 + (x1 - x0) * (i / (len(STREAMS) - 1))
    py = lambda v: y1 - (y1 - y0) * (v / amax)

    out = [head(W, H, "Aggregate throughput vs parallel streams",
                "Aggregate decode tokens per second at 1, 4, 8, 16 and 24 concurrent streams")]
    out.append(f'  <text x="40" y="46" class="s" font-size="21" font-weight="600" fill="{TEXT}">Aggregate throughput vs parallel streams</text>')
    out.append(f'  <text x="40" y="70" class="m" font-size="11.5" fill="{MUTED}">sum of decode across all streams · three cards unless noted · best config in red</text>')

    for tick in range(0, 1801, 300):
        y = py(tick)
        out.append(f'  <line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{TRACK}" stroke-width="1"/>')
        out.append(f'  <text x="{x0-10}" y="{y+4:.1f}" text-anchor="end" class="m" font-size="10.5" fill="{DIM}">{tick}</text>')
    for i, s in enumerate(STREAMS):
        out.append(f'  <text x="{px(i):.1f}" y="{y1+24}" text-anchor="middle" class="m" font-size="11" fill="{MUTED}">{s}</text>')
    out.append(f'  <text x="{(x0+x1)/2:.1f}" y="{y1+48}" text-anchor="middle" class="m" font-size="10.5" fill="{DIM}">concurrent streams</text>')

    for row, (label, vals, accent) in enumerate(SCALING):
        pts = [(px(i), py(v)) for i, v in enumerate(vals) if v]
        colour = ACCENT if accent else ["#7C848F", "#5E6670", "#454C55"][row - 1 if row else 0]
        d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        out.append(f'  <polyline points="{d}" fill="none" stroke="{colour}" stroke-width="2.6" stroke-linejoin="round"/>')
        for i, v in enumerate(vals):
            if not v:
                continue
            out.append(f'  <circle cx="{px(i):.1f}" cy="{py(v):.1f}" r="4" fill="{BG}" stroke="{colour}" stroke-width="2"/>')
            out.append(f'  <text x="{px(i):.1f}" y="{py(v)-9:.1f}" text-anchor="middle" class="m" font-size="10" fill="{TEXT}">{v:g}</text>')
        ly = y1 + 82 + row * 22
        out.append(f'  <rect x="40" y="{ly-9}" width="11" height="11" rx="3" fill="{colour}"/>')
        out.append(f'  <text x="58" y="{ly}" class="m" font-size="11" fill="{TEXT}">{esc(label)}</text>')

    out.append("</svg>")
    (OUT / "chart-scaling-multi-gpu.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- chart 4

def chart_prefix():
    W, H = 1060, 320
    x0, x1, y0, y1 = 90, 990, 110, 230
    tmax = 1.4
    px = lambda v: x0 + (x1 - x0) * (v / tmax)

    out = [head(W, H, "Prefix cache: time to first token on a repeated prompt",
                "Time to first token, cold versus cached, same 5098-token prompt sent twice")]
    out.append(f'  <text x="40" y="46" class="s" font-size="21" font-weight="600" fill="{TEXT}">Prefix cache: TTFT on a repeated 5,098-token prompt</text>')
    out.append(f'  <text x="40" y="70" class="m" font-size="11.5" fill="{MUTED}">seconds to first token · cold then cached · seppia 255x, Strata 19.8x</text>')

    for tick in [0, 0.35, 0.7, 1.05, 1.4]:
        x = px(tick)
        out.append(f'  <line x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y1}" stroke="{TRACK}" stroke-width="1"/>')
        out.append(f'  <text x="{x:.1f}" y="{y1+22}" text-anchor="middle" class="m" font-size="10.5" fill="{DIM}">{tick:.2f}s</text>')

    for i, (name, cold, cached, toks) in enumerate(PREFIX):
        y = y0 + i * 62
        out.append(f'  <text x="{x0-14}" y="{y+22}" text-anchor="end" class="s" font-size="13" font-weight="600" fill="{TEXT}">{esc(name)}</text>')
        out.append(f'  <text x="{x0-14}" y="{y+38}" text-anchor="end" class="m" font-size="9.8" fill="{DIM}">{toks} tok reused</text>')
        out.append(f'  <rect x="{x0}" y="{y+6}" width="{px(cold)-x0:.1f}" height="16" rx="4" fill="{MUTED_BAR}"/>')
        out.append(f'  <text x="{px(cold)+8:.1f}" y="{y+19}" class="m" font-size="11.5" fill="{TEXT}">{cold:.2f}s</text>')
        out.append(f'  <rect x="{x0}" y="{y+28}" width="{max(px(cached)-x0, 2):.1f}" height="16" rx="4" fill="{ACCENT}"/>')
        out.append(f'  <text x="{x0+12}" y="{y+41}" class="m" font-size="11.5" font-weight="600" fill="{TEXT}">{cached:.2f}s</text>')

    out.append("</svg>")
    (OUT / "chart-prefix-cache.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    chart_engines()
    chart_depth()
    chart_scaling()
    chart_prefix()
    for f in sorted(OUT.glob("chart-*.svg")):
        print(f"{f.name}: {f.stat().st_size} bytes")
