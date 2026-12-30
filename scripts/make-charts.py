#!/usr/bin/env python3
"""Deterministic SVG visual generator for qwen4-35b-a3b-lab.

Reads `benchmarks/results.json` (single source of truth) and generates:
  - assets/hero-banner.svg
  - assets/dashboard/badge-*.svg (6 unified telemetry cards)
  - assets/dashboard/chart-engines-single-gpu.svg
  - assets/dashboard/chart-long-context.svg (dual-panel prefill + decode)
  - assets/dashboard/chart-scaling-multi-gpu.svg (collision-free labels, full legend)
  - assets/dashboard/chart-prefix-cache.svg

Usage:
    python scripts/make-charts.py
"""
from __future__ import annotations

import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS_PATH = ROOT / "benchmarks" / "results.json"
ASSETS = ROOT / "assets"
DASH = ASSETS / "dashboard"

# Unified Obsidian / Crimson hardware-telemetry ramp (4px grid, rx=8)
BG_HERO = "#0A0809"
BG = "#0D0A0B"
SURFACE = "#140F11"
SURFACE_HI = "#1B1417"
TRACK = "#21181B"
STROKE = "#2C1F23"
STROKE_HI = "#462329"

TEXT = "#F4EEEC"
SUB = "#C6B8BB"
MUTED = "#8E7D81"
DIM = "#68585C"

ACCENT = "#DC2626"
ACCENT_HI = "#EF4444"
ACCENT_PAIR = "#8F292F"

NEUTRAL_A = "#8C7B7F"
NEUTRAL_B = "#4A3D40"

STYLE = """  <style>
    .s { font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }
    .m { font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-variant-numeric: tabular-nums; }
  </style>"""


def esc(v: object) -> str:
    return html.escape(str(v))


def fmt_num(v: float | int, decimals: int | None = None) -> str:
    if decimals is not None:
        s = f"{v:,.{decimals}f}"
        return s
    if isinstance(v, int) or float(v).is_integer():
        return f"{int(v):,}"
    return f"{v:,.1f}"


def svg_head(w: int, h: int, title: str, desc: str, bg: str = BG) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(desc)}">
  <title>{esc(title)}</title>
  <desc>{esc(desc)}</desc>
{STYLE}
  <rect width="{w}" height="{h}" rx="8" fill="{bg}"/>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="7.5" fill="none" stroke="{STROKE}" stroke-width="1"/>"""


def load_dashboard_spec() -> dict:
    data = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    if "dashboard" not in data:
        raise KeyError("benchmarks/results.json is missing top-level 'dashboard' block")
    return data["dashboard"]


def make_hero(spec: dict) -> None:
    h = spec["hero"]
    W, H = 1200, 340
    out = [
        svg_head(W, H, h["title"], h["aria"], bg=BG_HERO),
        f"""  <defs>
    <pattern id="dotgrid" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="#3A1B20" fill-opacity="0.55"/>
    </pattern>
  </defs>""",
        # Top crimson calibration rule
        f'  <rect x="48" y="0" width="208" height="2" fill="{ACCENT}"/>',
        # Right telemetry field background
        '  <rect x="748" y="16" width="436" height="308" rx="6" fill="#0F0B0C" stroke="#22171A" stroke-width="1"/>',
        '  <rect x="756" y="24" width="420" height="292" fill="url(#dotgrid)"/>',
        # Subtle radar rings on right panel
        '  <g fill="none" stroke="#31181C" stroke-width="1" stroke-opacity="0.65">'
        '<circle cx="966" cy="170" r="88"/>'
        '<circle cx="966" cy="170" r="124"/>'
        '<circle cx="966" cy="170" r="160" stroke-dasharray="3 5"/>'
        "</g>",
    ]

    # Left header: 4-square brand mark + author/repo breadcrumb
    out.append(
        f"""  <g transform="translate(48, 36)">
    <rect x="0" y="2" width="10" height="10" rx="2" fill="#3B1518"/>
    <rect x="14" y="2" width="10" height="10" rx="2" fill="#7F1D1D"/>
    <rect x="28" y="2" width="10" height="10" rx="2" fill="{ACCENT}"/>
    <rect x="42" y="2" width="10" height="10" rx="2" fill="{TEXT}"/>
    <text x="64" y="11" class="m" font-size="13" font-weight="500" fill="{SUB}">sayomiyori</text>
    <text x="148" y="11" class="m" font-size="13" fill="{DIM}">/</text>
    <text x="162" y="11" class="m" font-size="13" font-weight="500" fill="{MUTED}">3× RTX 3090 sm_86 benchmark lab</text>
  </g>"""
    )

    # Main title & subtitle
    out.append(f'  <text x="48" y="112" class="m" font-size="42" font-weight="600" letter-spacing="-1" fill="{TEXT}">{esc(h["headline"])}</text>')
    out.append(f'  <text x="48" y="145" class="s" font-size="14.5" font-weight="400" fill="{SUB}">{esc(h["subhead"])}</text>')
    out.append(f'  <text x="48" y="172" class="m" font-size="12" font-weight="400" fill="{MUTED}">{esc(h["meta"])}</text>')

    # 4-cell KPI telemetry strip on left (x=48..720, y=204..292)
    cells = h["kpis"]
    cw, gap = 162, 8
    for idx, cell in enumerate(cells):
        cx = 48 + idx * (cw + gap)
        cy = 204
        is_lead = idx == 0
        b_stroke = STROKE_HI if is_lead else STROKE
        out.append(f'  <rect x="{cx}" y="{cy}" width="{cw}" height="88" rx="6" fill="{SURFACE}" stroke="{b_stroke}" stroke-width="1"/>')
        if is_lead:
            out.append(f'  <rect x="{cx}" y="{cy}" width="{cw}" height="2" rx="1" fill="{ACCENT}"/>')
        out.append(f'  <text x="{cx + 14}" y="{cy + 24}" class="m" font-size="10.5" font-weight="500" fill="{MUTED}">{esc(cell["label"])}</text>')
        out.append(
            f'  <text x="{cx + 14}" y="{cy + 54}" class="m" font-size="23" font-weight="600" fill="{TEXT}">'
            f'{esc(cell["value"])}<tspan font-size="11.5" font-weight="400" dx="5" fill="{MUTED}">{esc(cell["unit"])}</tspan></text>'
        )
        out.append(f'  <text x="{cx + 14}" y="{cy + 74}" class="m" font-size="9.5" fill="{DIM}">{esc(cell["note"])}</text>')

    # Bottom caption
    out.append(f'  <text x="48" y="316" class="m" font-size="11" fill="{DIM}">{esc(h["footer"])}</text>')

    # Right schematic: 3x RTX 3090 PCIe Gen4 topology stack (accurate hardware representation)
    cards = h["cards"]
    out.append('  <g transform="translate(776, 36)">')
    out.append(f'    <text x="0" y="14" class="m" font-size="10.2" font-weight="500" fill="{MUTED}">PCIe 4.0 ×16 · BAR1 P2P 26.4 GB/s · EPYC 7543</text>')
    out.append(f'    <rect x="292" y="2" width="92" height="18" rx="4" fill="#1F1114" stroke="{STROKE_HI}" stroke-width="1"/>')
    out.append(f'    <text x="338" y="14" text-anchor="middle" class="m" font-size="9.5" font-weight="500" fill="{ACCENT_HI}">NO NVLINK</text>')

    # Vertical PCIe Root Complex bus rail on left of cards
    out.append(f'    <line x1="14" y1="58" x2="14" y2="222" stroke="{STROKE_HI}" stroke-width="1.5"/>')
    out.append(f'    <text x="8" y="112" text-anchor="end" class="m" font-size="9" fill="{ACCENT_HI}" transform="rotate(-90 8 112)">PHB</text>')
    out.append(f'    <text x="8" y="196" text-anchor="end" class="m" font-size="9" fill="{MUTED}" transform="rotate(-90 8 196)">NODE</text>')

    for idx, card in enumerate(cards):
        cy = 32 + idx * 74
        stroke = ACCENT if idx == 0 else ("#991B1B" if idx == 1 else "#5C282D")
        dot = ACCENT_HI if idx == 0 else (ACCENT if idx == 1 else "#9E474F")
        out.append(f'    <line x1="14" y1="{cy + 28}" x2="32" y2="{cy + 28}" stroke="{stroke}" stroke-width="1.5"/>')
        out.append(f'    <circle cx="14" cy="{cy + 28}" r="3" fill="{dot}"/>')
        out.append(f'    <rect x="32" y="{cy}" width="352" height="58" rx="6" fill="#130E10" stroke="{stroke}" stroke-width="1.2"/>')
        out.append(f'    <circle cx="48" cy="{cy + 20}" r="3.5" fill="{dot}"/>')
        out.append(f'    <text x="60" y="{cy + 24}" class="m" font-size="12" font-weight="600" fill="{TEXT}">{esc(card["slot"])}</text>')
        out.append(f'    <text x="370" y="{cy + 24}" text-anchor="end" class="m" font-size="11" font-weight="500" fill="{SUB}">{esc(card["headline"])}</text>')
        out.append(f'    <text x="48" y="{cy + 44}" class="m" font-size="9.8" fill="{MUTED}">{esc(card["detail"])}</text>')

    # Host engram bar at bottom of right panel
    out.append(f'    <rect x="32" y="254" width="352" height="28" rx="5" fill="#120E10" stroke="{STROKE}" stroke-width="1" stroke-dasharray="4 3"/>')
    out.append(f'    <text x="208" y="272" text-anchor="middle" class="m" font-size="10" fill="{MUTED}">20B PLE / n-gram table in host RAM · 0 GiB VRAM</text>')
    out.append("  </g>")
    out.append("</svg>")

    (ASSETS / "hero-banner.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


def make_badges(spec: dict) -> None:
    DASH.mkdir(parents=True, exist_ok=True)
    for b in spec["badges"]:
        W, H = 340, 140
        is_accent = b.get("accent", False)
        bar_col = ACCENT if is_accent else "#6E3B41"
        border = STROKE_HI if is_accent else STROKE
        out = [
            f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(b['aria'])}">
  <title>{esc(b['title'])}</title>
  <desc>{esc(b['line1'])} · {esc(b['line2'])}</desc>
{STYLE}
  <rect width="{W}" height="{H}" rx="8" fill="{BG}"/>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="7.5" fill="none" stroke="{border}" stroke-width="1"/>
  <rect x="18" y="20" width="3" height="100" rx="1.5" fill="{bar_col}"/>
  <text x="36" y="64" class="m" font-size="38" font-weight="600" letter-spacing="-1" fill="{TEXT}">{esc(b['value'])}<tspan class="m" font-size="14" font-weight="400" letter-spacing="0" dx="7" fill="{MUTED}">{esc(b['unit'])}</tspan></text>
  <text x="36" y="90" class="s" font-size="13" font-weight="600" fill="{TEXT}">{esc(b['title'])}</text>
  <text x="36" y="110" class="m" font-size="9.8" fill="{SUB}">{esc(b['line1'])}</text>
  <text x="36" y="125" class="m" font-size="9.3" fill="{DIM}">{esc(b['line2'])}</text>
</svg>"""
        ]
        (DASH / b["filename"]).write_text("\n".join(out) + "\n", encoding="utf-8")


def chart_engines(spec: dict) -> None:
    rows = spec["single_gpu"]
    W, ROW, PAD_T, BOT = 1100, 60, 108, 52
    H = PAD_T + ROW * len(rows) + BOT
    x0, x1 = 380, 1024
    max_val = max(max(r["short"] or 0, r["btree"] or 0) for r in rows)
    vmax = float(math.ceil((max_val + 40) / 100.0) * 100)
    px = lambda v: x0 + (x1 - x0) * (v / vmax)

    out = [
        svg_head(
            W,
            H,
            "Single RTX 3090: decode throughput by engine",
            "Decode tokens per second on one RTX 3090 across short code and long B-tree code, greedy T=0",
        ),
        f'  <rect x="40" y="0" width="160" height="2" fill="{ACCENT}"/>',
        f'  <text x="40" y="42" class="s" font-size="20" font-weight="600" fill="{TEXT}">Single RTX 3090: decode throughput by engine</text>',
        f'  <text x="40" y="64" class="m" font-size="11.5" fill="{MUTED}">tok/s · greedy T=0 · thinking off · HTTP end-to-end (TTFT excluded) · fastest config in crimson</text>',
        # Legend
        f'  <rect x="{x0}" y="78" width="12" height="12" rx="2" fill="{ACCENT}"/>',
        f'  <text x="{x0 + 18}" y="88" class="m" font-size="11" fill="{SUB}">Short code (~600 tok LRU cache)</text>',
        f'  <rect x="{x0 + 244}" y="78" width="12" height="12" rx="2" fill="{ACCENT_PAIR}"/>',
        f'  <text x="{x0 + 262}" y="88" class="m" font-size="11" fill="{SUB}">Long code (9–11K tok B-tree + tests)</text>',
        f'  <rect x="{x0 + 520}" y="78" width="12" height="12" rx="2" fill="{NEUTRAL_A}"/>',
        f'  <text x="{x0 + 538}" y="88" class="m" font-size="11" fill="{MUTED}">Other configs</text>',
    ]

    step = 100
    for tick in range(0, int(vmax) + 1, step):
        x = px(tick)
        out.append(f'  <line x1="{x:.1f}" y1="{PAD_T - 6}" x2="{x:.1f}" y2="{H - BOT}" stroke="{TRACK}" stroke-width="1"/>')
        out.append(f'  <text x="{x:.1f}" y="{H - BOT + 22}" text-anchor="middle" class="m" font-size="10.5" fill="{DIM}">{tick}</text>')

    for i, r in enumerate(rows):
        y = PAD_T + i * ROW
        lead = bool(r.get("accent"))
        c_short = ACCENT if lead else NEUTRAL_A
        c_long = ACCENT_PAIR if lead else NEUTRAL_B
        bh = 15

        if lead:
            out.append(f'  <rect x="24" y="{y - 2}" width="{W - 48}" height="{ROW - 6}" rx="6" fill="{SURFACE}" stroke="{STROKE_HI}" stroke-width="1"/>')

        out.append(f'  <text x="{x0 - 16}" y="{y + 19}" text-anchor="end" class="s" font-size="13" font-weight="{600 if lead else 500}" fill="{TEXT}">{esc(r["engine"])}</text>')
        out.append(f'  <text x="{x0 - 16}" y="{y + 36}" text-anchor="end" class="m" font-size="10" fill="{MUTED if lead else DIM}">{esc(r["weights"])}</text>')

        if r.get("short"):
            sv = float(r["short"])
            out.append(f'  <rect x="{x0}" y="{y + 6}" width="{px(sv) - x0:.1f}" height="{bh}" rx="3" fill="{c_short}"/>')
            out.append(
                f'  <text x="{px(sv) + 8:.1f}" y="{y + 18}" class="m" font-size="11.5" font-weight="{600 if lead else 500}" fill="{TEXT if lead else SUB}">{fmt_num(sv)}</text>'
            )
        if r.get("btree"):
            lv = float(r["btree"])
            out.append(f'  <rect x="{x0}" y="{y + 25}" width="{px(lv) - x0:.1f}" height="{bh}" rx="3" fill="{c_long}"/>')
            out.append(f'  <text x="{px(lv) + 8:.1f}" y="{y + 37}" class="m" font-size="11" fill="{SUB if lead else MUTED}">{fmt_num(lv)}</text>')

    out.append("</svg>")
    (DASH / "chart-engines-single-gpu.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


def chart_depth(spec: dict) -> None:
    pts = spec["depth"]["seppia"]
    strata_pt = spec["depth"].get("strata_487k")
    W, H = 1060, 548
    x0, x1 = 114, 996
    # Dual panels: Top = Prefill (y 116..268), Bottom = Decode (y 332..484)
    p_y0, p_y1, p_max = 116, 268, 8000.0
    d_y0, d_y1, d_max = 332, 484, 300.0

    px = lambda i: x0 + (x1 - x0) * (i / (len(pts) - 1))
    py_p = lambda v: p_y1 - (p_y1 - p_y0) * (v / p_max)
    py_d = lambda v: d_y1 - (d_y1 - d_y0) * (v / d_max)

    out = [
        svg_head(
            W,
            H,
            "Long context on one RTX 3090: prefill and decode across 32K–1M depth",
            "Dual-panel chart of prefill tok/s and decode tok/s from 32K to 974K (1M window) on one RTX 3090",
        ),
        f'  <rect x="40" y="0" width="160" height="2" fill="{ACCENT}"/>',
        f'  <text x="40" y="42" class="s" font-size="20" font-weight="600" fill="{TEXT}">Long-context depth on one RTX 3090 (32K–1M window)</text>',
        f'  <text x="40" y="64" class="m" font-size="11.5" fill="{MUTED}">seppia · stock UD-IQ4_XS + DFlash2 · seal2 KV · hollow ring = real technical text, solid dot = synthetic needle (2/2)</text>',
        # Panel 1 header
        f'  <text x="{x0}" y="98" class="m" font-size="11.5" font-weight="600" fill="{SUB}">Cold prefill throughput (tok/s)</text>',
    ]

    for tick in range(0, 8001, 2000):
        y = py_p(tick)
        out.append(f'  <line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{TRACK}" stroke-width="1"/>')
        out.append(f'  <text x="{x0 - 12}" y="{y + 4:.1f}" text-anchor="end" class="m" font-size="10.5" fill="{DIM}">{tick:,}</text>')

    pre_poly = " ".join(f"{px(i):.1f},{py_p(pt['prefill']):.1f}" for i, pt in enumerate(pts))
    out.append(f'  <polyline points="{pre_poly}" fill="none" stroke="{ACCENT}" stroke-width="2.4" stroke-linejoin="round"/>')

    for i, pt in enumerate(pts):
        x, y = px(i), py_p(pt["prefill"])
        real = bool(pt.get("real_text"))
        fill = BG if real else ACCENT
        out.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{fill}" stroke="{ACCENT}" stroke-width="2.2"/>')
        ly = y + 19 if i in (0, 4) else y - 11
        out.append(f'  <text x="{x:.1f}" y="{ly:.1f}" text-anchor="middle" class="m" font-size="10.5" font-weight="500" fill="{TEXT}">{pt["prefill"]:,}</text>')

    # Panel 2 header
    out.append(f'  <text x="{x0}" y="314" class="m" font-size="11.5" font-weight="600" fill="{SUB}">Decode throughput at depth (tok/s, TTFT excluded)</text>')
    for tick in range(0, 301, 100):
        y = py_d(tick)
        out.append(f'  <line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{TRACK}" stroke-width="1"/>')
        out.append(f'  <text x="{x0 - 12}" y="{y + 4:.1f}" text-anchor="end" class="m" font-size="10.5" fill="{DIM}">{tick}</text>')

    dec_poly = " ".join(f"{px(i):.1f},{py_d(pt['decode']):.1f}" for i, pt in enumerate(pts))
    out.append(f'  <polyline points="{dec_poly}" fill="none" stroke="{ACCENT_HI}" stroke-width="2.4" stroke-linejoin="round"/>')

    for i, pt in enumerate(pts):
        x, y = px(i), py_d(pt["decode"])
        real = bool(pt.get("real_text"))
        fill = BG if real else ACCENT_HI
        out.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{fill}" stroke="{ACCENT_HI}" stroke-width="2.2"/>')
        ly = y - 11 if (real or i in (0, 1)) else y + 18
        out.append(
            f'  <text x="{x:.1f}" y="{ly:.1f}" text-anchor="middle" class="m" font-size="10.5" font-weight="{600 if real else 500}" fill="{TEXT if real else SUB}">{pt["decode"]}</text>'
        )
        # X-axis labels
        out.append(f'  <text x="{x:.1f}" y="{d_y1 + 22}" text-anchor="middle" class="m" font-size="11" font-weight="500" fill="{SUB}">{esc(pt["label"])}</text>')
        out.append(f'  <text x="{x:.1f}" y="{d_y1 + 37}" text-anchor="middle" class="m" font-size="9.5" fill="{DIM}">{esc(pt["tag"])}</text>')

    if strata_pt:
        # Plot Strata 487K reference marker at index 4 (487K column)
        sx = px(4)
        sp_y = py_p(strata_pt["prefill"])
        sd_y = py_d(strata_pt["decode"])
        out.append(f'  <rect x="{sx - 4:.1f}" y="{sp_y - 4:.1f}" width="8" height="8" rx="1.5" fill="{NEUTRAL_A}"/>')
        out.append(f'  <text x="{sx + 10:.1f}" y="{sp_y + 4:.1f}" class="m" font-size="10" fill="{MUTED}">Strata: {strata_pt["prefill"]:,}</text>')
        out.append(f'  <rect x="{sx - 4:.1f}" y="{sd_y - 4:.1f}" width="8" height="8" rx="1.5" fill="{NEUTRAL_A}"/>')
        out.append(f'  <text x="{sx + 10:.1f}" y="{sd_y + 12:.1f}" class="m" font-size="10" fill="{MUTED}">Strata: {strata_pt["decode"]}</text>')

    out.append("</svg>")
    (DASH / "chart-long-context.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


def _solve_vertical_labels(items: list[tuple[float, int, str, str, bool]], y_min: float, y_max: float, min_gap: float = 13.5) -> list[tuple[float, int, str, str, bool]]:
    """Given [(point_y, series_idx, text, color, is_lead)], return non-overlapping label Y positions."""
    if not items:
        return []
    ordered = sorted(items, key=lambda t: t[0])
    ys = [max(y_min, min(y_max, it[0] - 9.0)) for it in ordered]
    for k in range(1, len(ys)):
        if ys[k] - ys[k - 1] < min_gap:
            ys[k] = ys[k - 1] + min_gap
    if ys[-1] > y_max:
        ys[-1] = y_max
        for k in range(len(ys) - 2, -1, -1):
            if ys[k + 1] - ys[k] < min_gap:
                ys[k] = max(y_min, ys[k + 1] - min_gap)
    return [(ys[idx], ordered[idx][1], ordered[idx][2], ordered[idx][3], ordered[idx][4]) for idx in range(len(ordered))]


def chart_scaling(spec: dict) -> None:
    sc = spec["scaling"]
    streams: list[int] = sc["streams"]
    series: list[dict] = sc["series"]

    W = 1060
    legend_rows = (len(series) + 1) // 2
    H = max(560, 474 + legend_rows * 24 + 14)
    x0, x1, y0, y1 = 96, 948, 112, 396
    max_val = max(v for s in series for v in s["values"] if v is not None)
    amax = float(math.ceil((max_val + 250) / 500.0) * 500)
    tick_step = 500 if amax >= 2000 else 300

    px = lambda i: x0 + (x1 - x0) * (i / (len(streams) - 1))
    py = lambda v: y1 - (y1 - y0) * (v / amax)

    palette = [ACCENT, "#F97316", "#E2D6D8", "#A39195", "#756367", "#524448", "#8B7D81", "#FB7185", "#38BDF8"]

    out = [
        svg_head(
            W,
            H,
            "Multi-GPU aggregate throughput vs concurrent streams",
            "Aggregate decode tokens per second across concurrent agent streams on 1x, 2x and 3x RTX 3090",
        ),
        f'  <rect x="40" y="0" width="160" height="2" fill="{ACCENT}"/>',
        f'  <text x="40" y="42" class="s" font-size="20" font-weight="600" fill="{TEXT}">Multi-GPU aggregate throughput vs parallel streams</text>',
        f'  <text x="40" y="64" class="m" font-size="11.5" fill="{MUTED}">total decode tok/s across active streams · PCIe 4.0 ×16 (no NVLink; BAR1 P2P 26.4 GB/s) · solid = 262K ctx, dashed = 8K–32K ctx</text>',
    ]

    for tick in range(0, int(amax) + 1, tick_step):
        y = py(tick)
        out.append(f'  <line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{TRACK}" stroke-width="1"/>')
        out.append(f'  <text x="{x0 - 12}" y="{y + 4:.1f}" text-anchor="end" class="m" font-size="10.5" fill="{DIM}">{tick:,}</text>')

    for i, s_cnt in enumerate(streams):
        x = px(i)
        out.append(f'  <line x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y1}" stroke="{TRACK}" stroke-width="1" stroke-opacity="0.45"/>')
        out.append(f'  <text x="{x:.1f}" y="{y1 + 22}" text-anchor="middle" class="m" font-size="11" font-weight="500" fill="{SUB}">{s_cnt}</text>')
    out.append(f'  <text x="{(x0 + x1) / 2:.1f}" y="{y1 + 42}" text-anchor="middle" class="m" font-size="10.5" fill="{DIM}">concurrent streams / agents</text>')

    # Draw polylines and markers first; collect clean callout labels:
    # - Every series gets its terminal peak callout to the right of its final point
    # - Top-envelope milestones (stream 1 lead 734.6, stream 4 lead 1,063.8, stream 8 lead 1,889.7, stream 24 lead 3,026.8) get top pill badges
    right_callouts: dict[int, list[tuple[float, int, str, str, bool]]] = {i: [] for i in range(len(streams))}
    top_badges: list[tuple[float, float, str, str, bool]] = []

    # Identify top value per stream tick for intermediate envelope callouts
    for i in range(len(streams)):
        best = None
        for s_idx, s in enumerate(series):
            v = s["values"][i]
            if v is None:
                continue
            last_idx = max(idx for idx, val in enumerate(s["values"]) if val is not None)
            if i == last_idx:
                continue
            if best is None or v > best[0]:
                best = (v, s_idx, bool(s.get("accent")))
        if best is not None and i in (0, 1, 2, 4):
            v, s_idx, lead = best
            col = TEXT if lead else palette[min(s_idx, len(palette) - 1)]
            top_badges.append((px(i), py(v) - 13.0, fmt_num(v), col, lead))

    for s_idx, s in enumerate(series):
        lead = bool(s.get("accent"))
        col = ACCENT if lead else palette[min(s_idx, len(palette) - 1)]
        dash = ' stroke-dasharray="6 4"' if s.get("dashed") else ""
        sw = "2.8" if lead else "2.1"
        pts = [(px(i), py(v)) for i, v in enumerate(s["values"]) if v is not None]
        poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        out.append(f'  <polyline points="{poly}" fill="none" stroke="{col}" stroke-width="{sw}"{dash} stroke-linejoin="round"/>')
        last_idx = max(idx for idx, val in enumerate(s["values"]) if val is not None)
        for i, v in enumerate(s["values"]):
            if v is None:
                continue
            cx, cy = px(i), py(v)
            r = "4.5" if lead else "3.8"
            out.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{BG}" stroke="{col}" stroke-width="2"/>')
            if i == last_idx:
                right_callouts[i].append((cy + 3.5, s_idx, fmt_num(v), TEXT if lead else col, lead))

    # Render top-envelope pill badges (above markers, zero line overlap, clear of left Y-axis ticks)
    for bx, by, txt, col, lead in top_badges:
        pw = len(txt) * 6.8 + 10.0
        bx = max(bx, x0 + pw / 2 + 8.0)
        out.append(
            f'  <rect x="{bx - pw / 2:.1f}" y="{by - 10.5:.1f}" width="{pw:.1f}" height="14" rx="3" fill="{BG}" fill-opacity="0.92" stroke="{STROKE}" stroke-width="0.8"/>'
        )
        out.append(
            f'  <text x="{bx:.1f}" y="{by:.1f}" text-anchor="middle" class="m" font-size="10.2" font-weight="{"600" if lead else "500"}" fill="{col}">{txt}</text>'
        )

    # Render terminal peak callouts cleanly to the right of each series' final point with opaque pill halo
    for i, items in right_callouts.items():
        if not items:
            continue
        solved = _solve_vertical_labels([(it[0] + 9.0, it[1], it[2], it[3], it[4]) for it in items], y_min=y0 + 4, y_max=y1 - 2, min_gap=16.5)
        cx = px(i) + 9.0
        for ly, _s_idx, txt, col, lead in solved:
            pw = len(txt) * 6.8 + 10.0
            b_stroke = STROKE_HI if lead else STROKE
            out.append(
                f'  <rect x="{cx:.1f}" y="{ly - 10.5:.1f}" width="{pw:.1f}" height="14.5" rx="3" fill="{BG}" fill-opacity="0.94" stroke="{b_stroke}" stroke-width="0.9"/>'
            )
            out.append(
                f'  <text x="{cx + 5.0:.1f}" y="{ly:.1f}" text-anchor="start" class="m" font-size="10.4" font-weight="{"600" if lead else "500"}" fill="{col}">{txt}</text>'
            )

    # 2-column legend cleanly inside viewBox (y=452..540 < H=560)
    out.append(f'  <line x1="40" y1="450" x2="{W - 40}" y2="450" stroke="{TRACK}" stroke-width="1"/>')
    for s_idx, s in enumerate(series):
        lead = bool(s.get("accent"))
        col = ACCENT if lead else palette[min(s_idx, len(palette) - 1)]
        col_idx = s_idx % 2
        row_idx = s_idx // 2
        lx = 48 + col_idx * 496
        ly = 474 + row_idx * 24
        if s.get("dashed"):
            out.append(f'  <line x1="{lx}" y1="{ly - 4}" x2="{lx + 18}" y2="{ly - 4}" stroke="{col}" stroke-width="2.4" stroke-dasharray="5 3"/>')
        else:
            out.append(f'  <rect x="{lx}" y="{ly - 10}" width="16" height="10" rx="2.5" fill="{col}"/>')
        out.append(
            f'  <text x="{lx + 26}" y="{ly}" class="m" font-size="11" font-weight="{600 if lead else 400}" fill="{TEXT if lead else SUB}">{esc(s["label"])}</text>'
        )

    out.append("</svg>")
    (DASH / "chart-scaling-multi-gpu.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


def chart_prefix(spec: dict) -> None:
    rows = spec["prefix_cache"]
    W, H = 1060, 316
    x0, x1, y0, y1 = 156, 980, 108, 240
    tmax = 1.4
    px = lambda v: x0 + (x1 - x0) * (v / tmax)

    out = [
        svg_head(
            W,
            H,
            "Prefix cache: time to first token on a repeated 5,098-token prompt",
            "Cold versus cached time to first token on a repeated 5,098-token prompt across seppia and Strata",
        ),
        f'  <rect x="40" y="0" width="160" height="2" fill="{ACCENT}"/>',
        f'  <text x="40" y="42" class="s" font-size="20" font-weight="600" fill="{TEXT}">Prefix cache: TTFT on a repeated 5,098-token prompt</text>',
        f'  <text x="40" y="64" class="m" font-size="11.5" fill="{MUTED}">seconds to first token (lower is better) · gray = cold request, crimson = cached hit</text>',
    ]

    for tick in [0.0, 0.35, 0.70, 1.05, 1.40]:
        x = px(tick)
        out.append(f'  <line x1="{x:.1f}" y1="{y0 - 6}" x2="{x:.1f}" y2="{y1}" stroke="{TRACK}" stroke-width="1"/>')
        out.append(f'  <text x="{x:.1f}" y="{y1 + 22}" text-anchor="middle" class="m" font-size="10.5" fill="{DIM}">{tick:.2f} s</text>')

    for i, r in enumerate(rows):
        y = y0 + i * 68
        cold, cached = float(r["cold_s"]), float(r["cached_s"])
        out.append(f'  <text x="{x0 - 16}" y="{y + 20}" text-anchor="end" class="s" font-size="13.5" font-weight="600" fill="{TEXT}">{esc(r["engine"])}</text>')
        out.append(f'  <text x="{x0 - 16}" y="{y + 37}" text-anchor="end" class="m" font-size="10" fill="{DIM}">{r["cached_tokens"]:,} tok cached</text>')
        out.append(f'  <rect x="{x0}" y="{y + 6}" width="{px(cold) - x0:.1f}" height="15" rx="3" fill="{NEUTRAL_B}"/>')
        out.append(f'  <text x="{px(cold) + 8:.1f}" y="{y + 18}" class="m" font-size="11" fill="{SUB}">{cold:.2f} s cold</text>')
        bar_w = max(px(cached) - x0, 4.0)
        out.append(f'  <rect x="{x0}" y="{y + 26}" width="{bar_w:.1f}" height="15" rx="3" fill="{ACCENT}"/>')
        out.append(
            f'  <text x="{x0 + bar_w + 8:.1f}" y="{y + 38}" class="m" font-size="11.5" font-weight="600" fill="{TEXT}">{cached:.2f} s cached ({esc(r["speedup"])})</text>'
        )

    out.append("</svg>")
    (DASH / "chart-prefix-cache.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


def verify_bounds(spec: dict) -> None:
    """Fail fast if any dashboard text string can overflow its enclosing card or panel."""
    m_w = lambda s, fs: len(str(s)) * fs * 0.63
    s_w = lambda s, fs: len(str(s)) * fs * 0.58
    errors: list[str] = []

    def check(field: str, width: float, limit: float, text: str) -> None:
        if width > limit:
            errors.append(f"{field}: {width:.1f}px > {limit:.1f}px ({len(text)}ch: {text!r})")

    h = spec["hero"]
    check("hero.subhead", s_w(h["subhead"], 14.5), 680.0, h["subhead"])
    check("hero.meta", m_w(h["meta"], 12.0), 680.0, h["meta"])
    check("hero.footer", m_w(h["footer"], 11.0), 680.0, h["footer"])
    for idx, k in enumerate(h["kpis"]):
        check(f"hero.kpis[{idx}].label", m_w(k["label"], 10.5), 136.0, k["label"])
        check(f"hero.kpis[{idx}].value+unit", m_w(k["value"], 23.0) + 5.0 + m_w(k["unit"], 11.5), 136.0, f"{k['value']} {k['unit']}")
        check(f"hero.kpis[{idx}].note", m_w(k["note"], 9.5), 136.0, k["note"])
    for idx, c in enumerate(h["cards"]):
        slot_end = 60.0 + m_w(c["slot"], 12.0)
        head_start = 370.0 - m_w(c["headline"], 11.0)
        if slot_end + 8.0 > head_start:
            errors.append(f"hero.cards[{idx}].slot/headline overlap: {slot_end:.1f} + 8 > {head_start:.1f}")
        check(f"hero.cards[{idx}].detail", m_w(c["detail"], 9.8), 322.0, c["detail"])

    for b in spec["badges"]:
        fn = b["filename"]
        check(f"badges[{fn}].title", s_w(b["title"], 13.0), 288.0, b["title"])
        check(f"badges[{fn}].line1", m_w(b["line1"], 9.8), 288.0, b["line1"])
        check(f"badges[{fn}].line2", m_w(b["line2"], 9.3), 288.0, b["line2"])

    for idx, r in enumerate(spec["single_gpu"]):
        check(f"single_gpu[{idx}].engine", s_w(r["engine"], 13.0), 316.0, r["engine"])
        check(f"single_gpu[{idx}].weights", m_w(r["weights"], 10.0), 316.0, r["weights"])

    for idx, s in enumerate(spec["scaling"]["series"]):
        check(f"scaling.series[{idx}].label", m_w(s["label"], 11.0), 448.0, s["label"])

    if errors:
        raise ValueError("SVG text bounds check failed:\n  " + "\n  ".join(errors))


def main() -> None:
    spec = load_dashboard_spec()
    verify_bounds(spec)
    make_hero(spec)
    make_badges(spec)
    chart_engines(spec)
    chart_depth(spec)
    chart_scaling(spec)
    chart_prefix(spec)
    generated = [ASSETS / "hero-banner.svg", *sorted(DASH.glob("*.svg"))]
    for f in generated:
        print(f"{f.relative_to(ROOT)}: {f.stat().st_size:,} bytes")
    print(f"BOUNDS_CHECK=OK ({len(generated)} SVGs)")


if __name__ == "__main__":
    main()
