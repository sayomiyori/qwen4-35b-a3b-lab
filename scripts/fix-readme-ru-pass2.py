#!/usr/bin/env python3
"""Финальная правка README.ru.md по ASCII-якорям (кириллица не участвует в матче)."""
from pathlib import Path

p = Path(__file__).resolve().parent.parent / "README.ru.md"
lines = p.read_text(encoding="utf-8").split("\n")

for i, line in enumerate(lines):
    # 1) диапазон, который стал враньём
    if "507–641 tok/s" in line:
        lines[i] = line.replace("**507–641 tok/s**", "**641 tok/s**").replace(
            "507–641 tok/s", "641 tok/s")
    # 2) строка рекорда: окно и веса
    if "**641 tok/s**" in line and "262 144" in line:
        lines[i] = line.replace("262 144", "524 288")
    # 3) вторая строка с 641 и старыми весами
    if "**641 tok/s**" in line and "`Unbound IQ4_XS` + `DFlash2`" in line:
        lines[i] = line.replace("`Unbound IQ4_XS` + `DFlash2`", "сток `UD-IQ4_XS` + `DFlash2`")

p.write_text("\n".join(lines), encoding="utf-8")

t = p.read_text(encoding="utf-8")
for probe in ("507–641 tok/s", "**829,5", "262 144 | `seppia`"):
    print(f"{probe!r}: {'ОСТАЛОСЬ' if probe in t else 'чисто'}")
print("строк с 641:", t.count("**641 tok/s**"))
