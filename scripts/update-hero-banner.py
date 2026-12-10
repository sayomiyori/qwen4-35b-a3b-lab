#!/usr/bin/env python3
"""Обновляет текстовые узлы hero-banner.svg под новый дефолт.
Геометрию не трогаем: меняются только подписи."""
from pathlib import Path

p = Path(__file__).resolve().parent.parent / "assets" / "hero-banner.svg"
t = p.read_text(encoding="utf-8")
before = t

pairs = [
    # мини-карточки на схеме
    ("gpu 0 · seppia · 565 t/s", "gpu 0 · seppia · 644 t/s"),
    ("gpu 1 · 3x split · 829.5", "gpu 1 · 3x TP · 1,314"),
    ("gpu 2 · strata · 512k", "gpu 2 · strata · 512k"),
    # подзаголовок
    ("Qwen4-35B-A3B benchmarks across five engines on 1× and 3× RTX 3090",
     "Qwen4-35B-A3B benchmarks across six engines on 1× and 3× RTX 3090"),
    # строка с цифрами
    ("565 tok/s solo · 829.5 tok/s batch · 512K ctx · Unbound v1.1 · no NVLink",
     "644 tok/s solo · 1,314 tok/s batch · 1M ctx · stock UD-IQ4_XS · no NVLink"),
]

hits = 0
for old, new in pairs:
    if old in t:
        t = t.replace(old, new)
        hits += 1
    elif new not in t:
        print("НЕ НАЙДЕНО:", old[:60])

p.write_text(t, encoding="utf-8")
print(f"hero-banner.svg: {hits}/{len(pairs)} замен, {len(before)} -> {len(t)} байт")
