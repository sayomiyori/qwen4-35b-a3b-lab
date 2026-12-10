#!/usr/bin/env python3
"""Третий проход: строки, где старый рекорд был подан как текущий."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

EN = [
    ('| 8 agents at once | **829.5 tok/s** (×2.04) | `Strata` fork, 3 cards, `--batch 8` (~104/agent) |',
     '| 8 agents at once | **1,313.5 tok/s** (×2.86 over one card) | `QEngine` TP3, 3 cards, 262K (~164/agent); `Strata` split gives 829.5 |'),
    ('4 agents @256K: 557.6 tok/s → 8 agents: 829.5 tok/s',
     '8 agents: 1,313.5 tok/s (TP3) · 4 agents: 935.1'),
    ('# 8 agents at once: Strata across 3x RTX 3090 with batch slots (829.5 tok/s aggregate)',
     '# 8 agents at once: QEngine tensor parallel across 3x RTX 3090 (1,313.5 tok/s aggregate)'),
    ('Everything on **one** 3090: 565 tok/s, 512K context, exact flags, VRAM math',
     'Everything on **one** 3090: 641 tok/s, 512K context, exact flags, VRAM math'),
    ('| Single stream, short code (600 tok) | **565 tok/s** | `seppia`, 1 card (`Unbound IQ4_XS` + `DFlash2`, `int8`/262K) |',
     '| Single stream, short code (600 tok), uncensored set | **565 tok/s** | `seppia`, 1 card (`Unbound IQ4_XS` + `DFlash2`, `int8`/262K) |'),
]

RU = [
    ('829,5 tok/s', '1 313,5 tok/s'),
    ('**829,5 tok/s**', '**1 313,5 tok/s**'),
    ('565 tok/s', '641 tok/s'),
    ('512K', '512K (1M проверен)'),
]

for name, pairs in (("README.md", EN), ("README.ru.md", RU)):
    p = ROOT / name
    text = p.read_text(encoding="utf-8")
    hits = 0
    for old, new in pairs:
        if old in text:
            text = text.replace(old, new)
            hits += 1
    p.write_text(text, encoding="utf-8")
    print(f"{name}: {hits}/{len(pairs)}")
