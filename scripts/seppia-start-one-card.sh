#!/usr/bin/env bash
# ДЕФОЛТНЫЙ штатный режим: seppia на GPU0, порт 8003.
# Сборка: main (v0.6.4 + фикс QSA radix-select #94), cu134, l2_hints ON.
# Веса: сток UD-IQ4_XS. KV: seal2, окно 524288.
set -uo pipefail
BIN=/srv/models/seppia134/bin/seppia
export LD_LIBRARY_PATH=/srv/models/seppia134/lib:${LD_LIBRARY_PATH:-}
GGUF=/srv/models/weights/coding/Qwen4-35B-A3B-UD-IQ4_XS/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf
DRAFT=/srv/models/weights/coding/dflash2-radix
LOG=/tmp/seppia_default.log

pkill -f 'port 8003' 2>/dev/null || true
sleep 4

cd /srv/models/weights/seppia
CUDA_VISIBLE_DEVICES=0 nohup "$BIN" serve "$GGUF" \
  --drafter dflash2 --drafter-path "$DRAFT" \
  --quant kv=seal2 --embed-host --ctx 524288 \
  --host 0.0.0.0 --port 8003 > "$LOG" 2>&1 &

for i in $(seq 1 40); do
  curl -s -m 3 http://127.0.0.1:8003/v1/models | grep -q '"id"' && break
  sleep 3
done

unset LD_LIBRARY_PATH
if curl -s -m 5 http://127.0.0.1:8003/v1/models | grep -q '"id"'; then
  echo "поднялся: seppia main+cU134, сток UD-IQ4_XS, seal2 512K, GPU0"
  curl -s -m 5 http://127.0.0.1:8003/v1/models | head -c 200; echo
else
  echo "НЕ ПОДНЯЛСЯ:"; tail -10 "$LOG"
fi
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
