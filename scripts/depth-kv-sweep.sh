#!/usr/bin/env bash
# Почему на глубине 179 tok/s против 326 у апстрима.
# Гипотеза: seal2 (2.41 бита) портит KV на глубине -> драфтер перестаёт попадать
# (accept падает 5.24 -> 1.11), и спекуляция вырождается в обычный декод с накладными.
# Проверка: тот же профиль 512K, разные форматы KV, замер accept и декода на 100K,
# затем победитель на 487K.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BENCH="$ROOT/bench"
BIN=/srv/models/seppia134/bin/seppia
export LD_LIBRARY_PATH=/srv/models/seppia134/lib:${LD_LIBRARY_PATH:-}
GGUF=/srv/models/weights/coding/Qwen4-35B-A3B-UD-IQ4_XS/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf
DRAFT=/srv/models/weights/coding/dflash2-radix
PORT=8013
EP=http://127.0.0.1:$PORT
MODEL=qwen4-35b-a3b
OUT=/tmp/depth_kv.txt
: > "$OUT"

stop() { pkill -f "port $PORT" 2>/dev/null; sleep 4; }

start() {
  local label=$1 kv=$2; shift 2
  stop
  CUDA_VISIBLE_DEVICES=1 nohup "$BIN" serve "$GGUF" \
    --drafter dflash2 --drafter-path "$DRAFT" \
    --quant kv="$kv" --embed-host --ctx 524288 \
    --host 127.0.0.1 --port $PORT "$@" > "/tmp/dk_$label.log" 2>&1 &
  for i in $(seq 1 40); do
    curl -s -m 3 "$EP/v1/models" | grep -q '"id"' && return 0
    pgrep -f "port $PORT" >/dev/null || { echo "$label: УПАЛ" | tee -a "$OUT"; tail -8 "/tmp/dk_$label.log" | tee -a "$OUT"; return 1; }
    sleep 3
  done
  echo "$label: не поднялся" | tee -a "$OUT"; return 1
}

perf() {  # последняя строка perf из лога: accept и decode
  local label=$1
  grep 'seppia:perf' "/tmp/dk_$label.log" | tail -1 | \
    sed -E 's/.*prefilled=([0-9]+) generated=([0-9]+) accept=([0-9.]+).*decode=([0-9.]+)s.*/  prefilled=\1 gen=\2 accept=\3 decode_s=\4/'
}

run() {  # run <label> <kv> <depth> [доп флаги]
  local label=$1 kv=$2 depth=$3; shift 3
  if start "$label" "$kv" "$@"; then
    printf '%-22s kv=%-6s depth=%-6s' "$label" "$kv" "$depth" | tee -a "$OUT"
    /usr/bin/python3 "$BENCH/needle.py" "$EP" "$MODEL" "$depth" > "/tmp/dn_$label.txt" 2>&1
    local tps
    tps=$(grep -oE 'декод:? [0-9]+' "/tmp/dn_$label.txt" | head -1 | grep -oE '[0-9]+')
    local ok
    ok=$(grep -c 'OK' "/tmp/dn_$label.txt")
    echo " decode=${tps} tok/s needles=${ok}" | tee -a "$OUT"
    perf "$label" | tee -a "$OUT"
  fi
}

echo "=== 100K: форматы KV (dflash2, ctx 524288) ===" | tee -a "$OUT"
run seal2_100k seal2 100000
run seal3_100k seal3 100000
run seal4_100k seal4 100000
run k8v4_100k k8v4 100000

echo "=== 100K: без драфтера и с MTP (контроль спекуляции) ===" | tee -a "$OUT"
run nodraft_100k seal2 100000 --drafter none
run mtp_100k seal2 100000 --drafter mtp

stop
echo "=== готово ==="
cat "$OUT"
