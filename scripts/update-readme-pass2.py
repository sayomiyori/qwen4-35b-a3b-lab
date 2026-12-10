#!/usr/bin/env python3
"""Второй проход: короткие якоря (числа + код-спаны), не зависящие от тире и языка."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

EN = [
    ('565 tok/s decode, 512K context, 20.6 GiB VRAM',
     '641 tok/s decode, 512K context (1M verified), 23.4 GiB VRAM'),
    ('7,688 tok/s prefill and 185 tok/s decode at 100K on seppia, 5,129 and 177 at 487K',
     '7,315 tok/s prefill and 203 decode at 32K, 6,767 and 246 on real text at 132K, 5,478 and 231 at 484K'),
    ('**205-230 tok/s**', '**251.3 tok/s**'),
    ('**205–230 tok/s**', '**251.3 tok/s**'),
]

RU = [
    ('**565 tok/s**', '**641 tok/s**'),
    ('**507,6 tok/s**', '**475 tok/s**'),
    ('**205–230 tok/s**', '**251,3 tok/s**'),
    ('**205-230 tok/s**', '**251,3 tok/s**'),
    ('**185 tok/s**', '**209 tok/s**'),
    ('**5 129 / 177 tok/s**', '**5 478 / 231 tok/s**'),
    ('| **5 129 tok/s** | **177 tok/s** | 2/2 | 20,6',
     '| **5 478 tok/s** | **231 tok/s** | real text | 21,7'),
    ('| 3 265 tok/s | 133 tok/s | 2/2 | 22,3',
     '| 3 265 tok/s | 133 tok/s | 2/2 | 22,3 |\n| 974K (`seal2`, окно 1M) | 3 828 tok/s | 136 tok/s | 2/2 | 23,4 |'),
    ('**512K** | 1M', '**1M** | 974K'),
    ('**829,5', '**1 314'),
    ('829,5 tok/s', '1 314 tok/s'),
    ('alt="565 tok/s', 'alt="641 tok/s'),
    ('alt="507,6 tok/s', 'alt="475 tok/s'),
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
