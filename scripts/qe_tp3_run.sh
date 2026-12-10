#!/usr/bin/env bash
# Замеры QEngine TP3: короткий код, B-tree (дважды - холодный и прогретый), агрегат по стримам.
# Одиночные замеры на QEngine недостоверны: холодный старт стоит до 25% (HANDOFF, 12).
set -uo pipefail
EP=http://127.0.0.1:8080
MODEL=qwen4-35b-a3b
OUT=/tmp/qe_tp3_results.txt
: > "$OUT"

echo "=== 1. короткий код, 3 прогона ===" | tee -a "$OUT"
/usr/bin/python3 /tmp/short_probe.py "$EP" "$MODEL" qengine-tp3 2>&1 | tee -a "$OUT"

echo "=== 2. B-tree, холодный ===" | tee -a "$OUT"
/usr/bin/python3 /tmp/btree_probe.py "$EP" "$MODEL" 2>&1 | tee -a "$OUT"

echo "=== 3. B-tree, прогретый ===" | tee -a "$OUT"
/usr/bin/python3 /tmp/btree_probe.py "$EP" "$MODEL" 2>&1 | tee -a "$OUT"

echo "=== 4. агрегат по стримам ===" | tee -a "$OUT"
/usr/bin/python3 /tmp/batch_probe.py "$EP" qe-tp3 4 8 16 2>&1 | tee -a "$OUT"

echo "=== готово, $OUT ==="
grep -E 'tok/s|TPS|tps' "$OUT" | tail -20
