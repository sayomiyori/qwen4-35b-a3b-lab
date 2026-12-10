#!/usr/bin/env bash
# Запуск seppia на заданной карте с заданными весами. Один процесс = одна карта:
# у seppia нет TP/PP, вторая карта — это второй сервер, а не ускорение первого.
# Использование: start-seppia.sh <gpu> <port> <stock|unbound> [ctx]
set -uo pipefail
GPU=${1:?gpu}; PORT=${2:?port}; SET=${3:?stock|unbound}; CTX=${4:-524288}
BIN=/srv/models/seppia134/bin/seppia
export LD_LIBRARY_PATH=/srv/models/seppia134/lib:${LD_LIBRARY_PATH:-}
DRAFT=/srv/models/weights/coding/dflash2-radix

case "$SET" in
  stock)
    GGUF=/srv/models/weights/coding/Qwen4-35B-A3B-UD-IQ4_XS/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf
    NAME=qwen4-35b-a3b ;;
  unbound)
    GGUF=/srv/models/weights/coding/unbound/IQ4_XS/Qwen4-35B-A3B-Unbound-IQ4_XS-00001-of-00002.gguf
    NAME=qwen4-35b-a3b-unbound ;;
  *) echo "веса: stock или unbound"; exit 2 ;;
esac

LOG=/tmp/seppia_${SET}_${PORT}.log
pkill -f "port $PORT" 2>/dev/null || true
sleep 4

cd /srv/models/weights/seppia
CUDA_VISIBLE_DEVICES=$GPU nohup "$BIN" serve "$GGUF" \
  --drafter dflash2 --drafter-path "$DRAFT" \
  --quant kv=seal2 --embed-host --ctx "$CTX" \
  --model-id "$NAME" \
  --host 0.0.0.0 --port "$PORT" > "$LOG" 2>&1 &
echo "pid $! — $SET на GPU$GPU, порт $PORT, ctx $CTX, лог $LOG"

for i in $(seq 1 40); do
  if curl -s -m 3 "http://127.0.0.1:$PORT/v1/models" | grep -q '"id"'; then
    echo "поднялся на $((i*3))с"
    curl -s -m 5 "http://127.0.0.1:$PORT/v1/models" | head -c 300; echo
    nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
    exit 0
  fi
  sleep 3
done
echo "НЕ ПОДНЯЛСЯ:"; tail -20 "$LOG"; exit 1
