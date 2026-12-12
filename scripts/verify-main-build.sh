#!/usr/bin/env bash
# Проверка новой дефолтной сборки (main + фикс #94): скорость и глубина.
set -uo pipefail
BENCH="$(cd "$(dirname "${BASH_SOURCE[0]}")/../bench" && pwd)"
EP=http://127.0.0.1:8003
M=qwen4-35b-a3b
OUT=/tmp/verify_main.txt
: > "$OUT"

echo "=== версия и флаги ===" | tee -a "$OUT"
curl -s -m 5 "$EP/v1/models" | head -c 200 | tee -a "$OUT"; echo | tee -a "$OUT"
grep -o 'l2_hints=[A-Za-z]*' /tmp/seppia_stock_8003.log | tail -1 | tee -a "$OUT"

echo "=== короткий код, 3 прогона ===" | tee -a "$OUT"
for r in 1 2 3; do
  /usr/bin/python3 "$BENCH/short_code.py" "$EP" "$M" "main-$r" 2>&1 | tail -1 | tee -a "$OUT"
done

echo "=== B-tree ===" | tee -a "$OUT"
/usr/bin/python3 "$BENCH/btree.py" "$EP" "$M" 2>&1 | tail -1 | tee -a "$OUT"

echo "=== иголки 100K ===" | tee -a "$OUT"
/usr/bin/python3 "$BENCH/needle.py" "$EP" "$M" 100000 2>&1 | tail -2 | tee -a "$OUT"

echo "=== иголки 487K ===" | tee -a "$OUT"
/usr/bin/python3 "$BENCH/needle.py" "$EP" "$M" 487000 2>&1 | tail -2 | tee -a "$OUT"

echo "=== perf по последним запросам ===" | tee -a "$OUT"
grep 'seppia:perf' /tmp/seppia_stock_8003.log | tail -3 | \
  sed -E 's/.*prefilled=([0-9]+) generated=([0-9]+) accept=([0-9.]+).*decode=([0-9.]+)s.*/prefilled=\1 gen=\2 accept=\3 decode_s=\4/' | tee -a "$OUT"

cat "$OUT"
