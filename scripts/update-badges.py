#!/usr/bin/env python3
"""Обновление цифр в бейджах assets/dashboard. Идемпотентно: строки-источники
заменяются целиком, поэтому повторный запуск ничего не ломает."""
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "assets" / "dashboard"

EDITS = {
    "badge-short-code.svg": [
        ('aria-label="565 tok/s single-GPU short code decode"',
         'aria-label="641 tok/s single-GPU short code decode"'),
        ('>565<tspan', '>641<tspan'),
        ('600-tok prompt</text>', '600-tok prompt</text>'),
        ('1× RTX 3090 · greedy T=0 · TTFT 50–66 ms',
         '1× RTX 3090 · seal2 512K · stock weights'),
        ('seppia · IQ4_XS + DFlash2 · 600-tok prompt',
         'seppia cu134 · stock UD-IQ4_XS + DFlash2'),
    ],
    "badge-long-code.svg": [
        ('aria-label="507.6 tok/s single-GPU long code decode"',
         'aria-label="475 tok/s single-GPU long code decode"'),
        ('>507.6<tspan', '>475<tspan'),
        ('B-tree task · 10,852 tokens out', 'B-tree task · 8,946 tokens out'),
        ('1× RTX 3090 · stock weights give 541.2',
         '1× RTX 3090 · seal2 512K · uncensored set gives 507.6'),
    ],
    "badge-context.svg": [
        ('aria-label="512K stable context, 487K needles recalled"',
         'aria-label="1M verified context, 974K needles recalled"'),
        ('>512K<tspan', '>1M<tspan'),
        ('487K needle 2/2 · 177 tok/s decode',
         '974K needle 2/2 · 136 tok/s decode'),
        ('20.6 / 24 GiB · 1M crashes on sm_86',
         '23.4 / 24 GiB · seal2 · stock weights'),
    ],
    "badge-batch-8.svg": [
        ('aria-label="829.5 tok/s aggregate over 8 agents, about 104 tok/s each"',
         'aria-label="1,314 tok/s aggregate over 8 agents, about 164 tok/s each"'),
        ('>829.5<tspan', '>1,314<tspan'),
        ('3× 3090 · 8 streams · about 104 per agent',
         '3× 3090 · QEngine TP3 · about 164 per agent'),
    ],
    "badge-prefill.svg": [
        ('aria-label="7,688 tok/s prefill at 100K context depth"',
         'aria-label="7,688 tok/s peak prefill, 6,767 on the 512K profile"'),
        ('seppia · ~98K prompt · int8 KV', 'seppia · ~98K prompt · int8 262K'),
    ],
}

for name, pairs in EDITS.items():
    p = D / name
    text = p.read_text(encoding="utf-8")
    for old, new in pairs:
        if old in text:
            text = text.replace(old, new)
        elif new not in text:
            print(f"  {name}: НЕ НАЙДЕНО -> {old[:60]}")
    p.write_text(text, encoding="utf-8")
    print(f"{name}: обновлён")
