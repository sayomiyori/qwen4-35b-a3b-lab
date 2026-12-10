#!/usr/bin/env python3
"""Обновление глобальных цифр в README.md и README.ru.md под новый дефолт:
сток UD-IQ4_XS + seppia v0.6.4 cu134 + seal2/512K."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAIRS = [
    # alt-тексты бейджей
    ('alt="565 tok/s: single-GPU short code decode"', 'alt="641 tok/s: single-GPU short code decode"'),
    ('alt="507.6 tok/s: single-GPU long code decode"', 'alt="475 tok/s: single-GPU long code decode (507.6 on the uncensored set)"'),
    ('alt="829.5 tok/s aggregate over 8 agents, about 104 tok/s each"',
     'alt="1,314 tok/s aggregate over 8 agents, about 164 tok/s each"'),
    ('alt="7,688 tok/s prefill at 100K context"', 'alt="7,688 tok/s peak prefill at 100K (6,767 on the 512K profile)"'),
    ('alt="512K deepest stable context"', 'alt="1M verified context, 974K needles recalled"'),

    # вводная строка про одну карту
    ('- 565 tok/s decode, 512K context, 20.6 GiB VRAM, same commands.',
     '- 641 tok/s decode, 512K context (1M verified), 23.4 GiB VRAM, same commands.'),

    # таблица TL;DR
    ('| Single stream, free text | **205-230 tok/s** | `seppia` / `Maya` / `Strata` |',
     '| Single stream, free text | **251.3 tok/s** | `seppia`, stock weights, 800-word essay |'),
    ('| Decode at 100K depth | **185 tok/s** (2/2 needles) | `seppia` (1 card) |',
     '| Decode at 100K depth | **246 tok/s** on real text (209 on a synthetic needle) | `seppia` (1 card) |'),
    ('| Deepest stable context | **512K** (487K needle 2/2) | `seppia` (**177 tok/s**), `Strata` (133 tok/s) |',
     '| Deepest verified context | **1M** (974K needle 2/2) | `seppia` (**136 tok/s**, 636 on short code), `Strata` (512K, 133) |'),

    # alt графиков
    ('alt="Bar chart: decode speed by engine on one RTX 3090 - seppia 565 short code and 507.6 long code, stock seppia 541.2, Strata 398/404.5, llama.cpp 213/222, Maya 155/128"',
     'alt="Bar chart: decode speed by engine on one RTX 3090 - seppia cu134 641 short code and 475 long code, seppia int8 565/507.6, seppia seal2 540/439.7, Strata 398/404.5, llama.cpp 213/222, Maya 155/128"'),
    ('alt="Line chart: aggregate throughput at 1, 4 and 8 streams for four Strata configurations, topping out at 829.5 tok/s over 8 streams, about 104 tok/s per agent"',
     'alt="Line chart: aggregate throughput at 1, 4, 8, 16 and 24 streams - QEngine TP3 tops out at 1,611 tok/s over 16 streams, about 101 per agent"'),
    ('alt="Chart: prefill and decode at depth - 7,688 tok/s prefill and 185 tok/s decode at 100K on seppia, 5,129 and 177 at 487K, 3,265 and 133 on Strata"',
     'alt="Chart: prefill and decode at depth - 7,315 tok/s prefill and 203 decode at 32K, 6,767 and 246 on real text at 132K, 5,478 and 231 at 484K, 5,296 and 189 at 512K"'),

    # таблица батча: добавляем QEngine TP3
    ('| 3 cards, `--batch 8` (layer split, `MTP`) | 173.5 | 560.6 | **829.5** |',
     '| 3 cards, `--batch 8` (layer split, `MTP`) | 173.5 | 560.6 | **829.5** |\n| 3 cards, **`QEngine` TP3** (tensor parallel, `MTP`) | **458.7** | **935.1** | **1,313.5** |'),

    # таблица глубины
    ('| 100K (`seppia`, `IQ4_XS`) | **7,688 tok/s** | **185 tok/s** | 2/2 | ~20.6 GiB |',
     '| 32K (`seppia`, `seal2`/512K) | 7,315 tok/s | 203 tok/s | - | 21.7 GiB |\n'
     '| 100K, synthetic needle | **7,069 tok/s** | 209 tok/s | 2/2 | 21.7 GiB |\n'
     '| **132K, real text** | 6,767 tok/s | **246 tok/s** | - | 21.7 GiB |'),
    ('| 487K (`seppia`, 512K window) | **5,129 tok/s** | **177 tok/s** | 2/2 | 20.6 GiB |',
     '| **484K, real text** | 5,478 tok/s | **231 tok/s** | - | 21.7 GiB |\n'
     '| 487K, synthetic needle | 5,270 tok/s | 179 tok/s | 2/2 | 21.7 GiB |\n'
     '| 974K, 1M window | 3,828 tok/s | 136 tok/s | 2/2 | 23.4 GiB |'),
    ('Decode barely drops from 100K to 487K on `seppia` (**185 → 177 tok/s**).',
     'Decode barely drops from 132K to 484K on real text (**246 → 231 tok/s**, -6%). The synthetic needle prompt reads lower on both ends (209 → 179) because a block drafter has nothing to copy in word salad; use the real-text row when quoting depth speed.'),
]

for name in ("README.md", "README.ru.md"):
    p = ROOT / name
    if not p.exists():
        print(f"{name}: нет файла")
        continue
    text = p.read_text(encoding="utf-8")
    applied = 0
    for old, new in PAIRS:
        if old in text:
            text = text.replace(old, new)
            applied += 1
    p.write_text(text, encoding="utf-8")
    print(f"{name}: применено {applied} из {len(PAIRS)}")
