#!/usr/bin/env python3
"""Починка после третьего прохода: откат глобальной замены 512K в README.ru.md
и точная правка строк, где число и конфиг разъехались."""
from pathlib import Path

p = Path(__file__).resolve().parent.parent / "README.ru.md"
t = p.read_text(encoding="utf-8")

fixes = [
    # откат глобальной замены
    ("512K (1M проверен)", "512K"),
    # диапазон, который стал враньём
    ("507-641 tok/s", "507–641 tok/s на разных конфигах, **641** на профиле 512K"),
    # число 641 привязано к стоковым весам, а не к Unbound
    ("`seppia` + `Unbound IQ4_XS` + `DFlash2`", "`seppia` + сток `UD-IQ4_XS` + `DFlash2`"),
    # claims-таблица: наш ответ на 8 потоков
    ("829,5", "1 313,5"),
]

for old, new in fixes:
    if old in t:
        t = t.replace(old, new)

# самая глубокая строка таблицы: 512K -> 1M
lines = t.split("\n")
for i, line in enumerate(lines):
    if "sm_86" in line and "1M" in line and "512K" in line:
        lines[i] = line.replace("**512K**", "**1M**")
        break
t = "\n".join(lines)

p.write_text(t, encoding="utf-8")
print("README.ru.md: починено")
