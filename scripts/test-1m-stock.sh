#!/usr/bin/env bash
# 1M на стоковых весах: единственная незакрытая цифра по контексту.
# Занимает GPU1 (порт 8013), после прогона возвращает Unbound для A/B.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BENCH="$ROOT/bench"
EP=http://127.0.0.1:8013
MODEL=qwen4-35b-a3b
OUT=/tmp/stock_1m.txt
: > "$OUT"

echo "=== поднимаю сток с ctx 1048576 на GPU1 ===" | tee -a "$OUT"
bash "$ROOT/scripts/start-seppia.sh" 1 8013 stock 1048576 2>&1 | tail -2 | tee -a "$OUT"
curl -s -m 5 "$EP/v1/models" | grep -o '"max_model_len":[0-9]*' | tee -a "$OUT"

echo "=== короткий код, 3 прогона ===" | tee -a "$OUT"
for r in 1 2 3; do
  /usr/bin/python3 "$BENCH/short_code.py" "$EP" "$MODEL" "stock1m-$r" 2>&1 | tail -1 | tee -a "$OUT"
done

echo "=== B-tree ===" | tee -a "$OUT"
/usr/bin/python3 "$BENCH/btree.py" "$EP" "$MODEL" 2>&1 | tail -1 | tee -a "$OUT"

echo "=== иголки 512K ===" | tee -a "$OUT"
/usr/bin/python3 "$BENCH/needle.py" "$EP" "$MODEL" 512000 2>&1 | tail -3 | tee -a "$OUT"

echo "=== иголки 1M ===" | tee -a "$OUT"
/usr/bin/python3 "$BENCH/needle.py" "$EP" "$MODEL" 1000000 2>&1 | tail -3 | tee -a "$OUT"

echo "=== perf по глубине ===" | tee -a "$OUT"
grep 'seppia:perf' /tmp/seppia_stock_8013.log | tail -4 | \
  sed -E 's/.*prefilled=([0-9]+) generated=([0-9]+) accept=([0-9.]+).*prefill=([0-9.]+)s decode=([0-9.]+)s.*/prefilled=\1 gen=\2 accept=\3 prefill_s=\4 decode_s=\5/' | tee -a "$OUT"

echo "=== VRAM ===" | tee -a "$OUT"
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader | tee -a "$OUT"

echo "=== возвращаю Unbound на 8013 ===" | tee -a "$OUT"
bash "$ROOT/scripts/start-seppia.sh" 1 8013 unbound 524288 2>&1 | tail -2 | tee -a "$OUT"
echo "=== готово ==="
cat "$OUT"
