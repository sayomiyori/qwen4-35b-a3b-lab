#!/usr/bin/env python3
"""Обновляет docs/single-rtx-3090-benchmarks.md под новый дефолт (сток + main cu134)."""
from pathlib import Path

p = Path(__file__).resolve().parent.parent / "docs" / "single-rtx-3090-benchmarks.md"
t = p.read_text(encoding="utf-8")

pairs = [
    ('| Peak decode, short code | **565 tok/s** | `seppia`, Unbound v1.1 `IQ4_XS` + `DFlash2`, 600-token probe, context 262 144 |',
     '| **Peak decode, short code** | **644.6 tok/s** | `seppia` main `cu134`, stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K |'),
    ('| Decode, long code (B-tree, 10 852 tok out) | **507.6 tok/s** | `seppia`, same weights, TTFT 50-66 ms |',
     '| **Decode, long code (B-tree, 8 946 tok out)** | **477.5 tok/s** | `seppia` main `cu134`, stock weights, TTFT 70 ms |'),
    ('| Decode, long code, stock weights | **541.2 tok/s** | `seppia`, `UD-IQ4_XS` + `DFlash2` |',
     '| Decode, long code, uncensored set | **507.6 tok/s** | `seppia`, `Unbound IQ4_XS` + `DFlash2`, `int8` 262K |'),
    ('| Decode, free text | **205-230 tok/s** | drafter misses on non-copyable prose |',
     '| Decode, free text | **251.3 tok/s** | 800-word essay, stock weights; drafter misses on non-copyable prose |'),
    ('| **seppia** | `Unbound v1.1 IQ4_XS` + `DFlash2` | **565** | **507.6** | - | **50-66 ms** |',
     '| **seppia** main `cu134` | stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K | **644.6** | **477.5** | - | **70 ms** |\n'
     '| **seppia** v0.6.4 | `Unbound v1.1 IQ4_XS` + `DFlash2`, `int8` 262K | 565 | 507.6 | - | 50-66 ms |'),
    ('Short version: **a single 3090 is not the bottleneck for a 35B MoE**. 565 tok/s on code generation',
     'Short version: **a single 3090 is not the bottleneck for a 35B MoE**. 644.6 tok/s on code generation'),
    ('> sayomiyori. *Qwen4-35B-A3B on a single RTX 3090: 565 tok/s decode, 512K context.*',
     '> sayomiyori. *Qwen4-35B-A3B on a single RTX 3090: 644.6 tok/s decode, 512K context.*'),
]

applied = 0
for old, new in pairs:
    if old in t:
        t = t.replace(old, new)
        applied += 1

# указатель на страницу тюнинга и на 1M
anchor = "## Results at a glance"
if anchor in t and "seppia-512k-tuning.md" not in t:
    t = t.replace(anchor, anchor, 1)
    t += ("\n\n---\n\n**Update (10 Dec 2026):** the numbers above are now the stock-weight, "
          "`cu134`-build configuration. What moved them, and what did not, is in "
          "[`seppia-512k-tuning.md`](seppia-512k-tuning.md): the weight set was worth +18.7 %, the "
          "build +1.6 %, and the flags nothing. 1M context is verified on stock weights too "
          "(974 063-token prompt, needles 2/2, 136 tok/s decode, 23.4 GiB VRAM).\n")

p.write_text(t, encoding="utf-8")
print(f"single-rtx-3090-benchmarks.md: {applied}/{len(pairs)} замен")
