#!/usr/bin/env bash
# Финальный прогон «до идеала»: победитель свипа, стабильные цифры на 512K.
# Использование: bash /tmp/seppia-ideal.sh <путь к бинарям> [доп. флаги...]
# Прод (8003/8095) не трогается: работаем на GPU1, порт 8013.
set -uo pipefail
BENCH="$(cd "$(dirname "${BASH_SOURCE[0]}")/../bench" && pwd)"
BIN=${1:?путь к бинарю seppia}; shift || true
GGUF=${GGUF:-/srv/models/weights/coding/Qwen4-35B-A3B-UD-IQ4_XS/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf}
DRAFT=/srv/models/weights/coding/dflash2-radix
PORT=8013
EP=http://127.0.0.1:$PORT
MODEL=qwen4-35b-a3b
OUT=/tmp/ideal_results.txt
: > "$OUT"

pkill -f "port $PORT" 2>/dev/null; sleep 4

echo "=== старт: $BIN $* ===" | tee -a "$OUT"
CUDA_VISIBLE_DEVICES=1 nohup "$BIN" serve "$GGUF" \
  --drafter dflash2 --drafter-path "$DRAFT" \
  --quant kv=seal2 --embed-host --ctx 524288 \
  --host 127.0.0.1 --port $PORT "$@" > /tmp/seppia_ideal.log 2>&1 &

for i in $(seq 1 40); do
  curl -s -m 3 "$EP/v1/models" | grep -q '"id"' && { echo "поднялся на $((i*3))с" | tee -a "$OUT"; break; }
  sleep 3
done
curl -s -m 3 "$EP/v1/models" | grep -q '"id"' || { echo "НЕ ПОДНЯЛСЯ"; tail -15 /tmp/seppia_ideal.log; exit 1; }

echo "=== 1. короткий код, 5 прогонов ===" | tee -a "$OUT"
for r in 1 2 3 4 5; do
  /usr/bin/python3 "$BENCH/short_code.py" "$EP" "$MODEL" "ideal-$r" 2>&1 | tail -1 | tee -a "$OUT"
done

echo "=== 2. B-tree, 10.8K выхода, дважды ===" | tee -a "$OUT"
/usr/bin/python3 "$BENCH/btree.py" "$EP" "$MODEL" 2>&1 | tail -1 | tee -a "$OUT"
/usr/bin/python3 "$BENCH/btree.py" "$EP" "$MODEL" 2>&1 | tail -1 | tee -a "$OUT"

echo "=== 3. глубина 100K ===" | tee -a "$OUT"
/usr/bin/python3 "$BENCH/needle.py" "$EP" "$MODEL" 100000 2>&1 | tail -3 | tee -a "$OUT"

echo "=== 4. граница 487K (дорого, один раз) ===" | tee -a "$OUT"
/usr/bin/python3 "$BENCH/needle.py" "$EP" "$MODEL" 487000 2>&1 | tail -3 | tee -a "$OUT"

echo "=== 5. VRAM ===" | tee -a "$OUT"
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader | tee -a "$OUT"

echo "=== готово ===" | tee -a "$OUT"
grep -E 'ИТОГ|B-tree|глубин|префилл|иголк|декод|MiB' "$OUT"
