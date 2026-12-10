#!/usr/bin/env python3
"""Добивает оставшиеся строки в single-rtx-3090-benchmarks.md и переводит
docs/setup.md на новый дефолт (сток + main cu134 + seal2/512K)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
card = ROOT / "docs" / "single-rtx-3090-benchmarks.md"
t = card.read_text(encoding="utf-8")

lines = t.split("\n")
out = []
for line in lines:
    if line.startswith("| Decode, long code (B-tree") and "507.6" in line:
        out.append("| **Decode, long code (B-tree, 8 946 tok out)** | **477.5 tok/s** | `seppia` main `cu134`, stock weights, TTFT 70 ms |")
    elif line.startswith("| Decode, free text") and "205" in line:
        out.append("| Decode, free text | **251.3 tok/s** | 800-word essay, stock weights; drafter misses on non-copyable prose |")
    elif line.startswith("| **seppia** | `Unbound v1.1 IQ4_XS` + `DFlash2`"):
        out.append("| **seppia** main `cu134` | stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K | **644.6** | **477.5** | - | **70 ms** |")
        out.append("| **seppia** v0.6.4 | `Unbound v1.1 IQ4_XS` + `DFlash2`, `int8` 262K | 565 | 507.6 | - | 50-66 ms |")
    elif line.startswith("| **seppia** | stock `UD-IQ4_XS` + `DFlash2`"):
        out.append("| **seppia** v0.6.4 | stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K | 640.9 | 475.4 | - | 60 ms |")
    else:
        out.append(line)
card.write_text("\n".join(out), encoding="utf-8")

setup = ROOT / "docs" / "setup.md"
s = setup.read_text(encoding="utf-8")
pairs = [
    ("| 8003 | seppia | Unbound v1.1 IQ4_XS + DFlash2 | 0 | 262 144 |",
     "| 8003 | seppia (main `cu134`) | stock `UD-IQ4_XS` + DFlash2 | 0 | 524 288 |"),
    ("--quant kv=int8 --embed-host --ctx 262144 --port 8003",
     "--quant kv=seal2 --embed-host --ctx 524288 --port 8003"),
    ("Measured with it: **829.5 tok/s over 8 streams**, **559.5 over 4**.",
     "Measured with it: **829.5 tok/s over 8 streams**, **559.5 over 4**. Tensor parallel on the same three cards beats it - `QEngine` TP3 gives **1,313.5** over 8 and **458.7** on a single stream."),
]
for old, new in pairs:
    if old in s:
        s = s.replace(old, new)
setup.write_text(s, encoding="utf-8")
print("готово")
