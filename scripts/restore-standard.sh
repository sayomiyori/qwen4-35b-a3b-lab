#!/usr/bin/env bash
# Штатный режим: seppia 8003 на GPU0, Strata 512K на 8095 на GPU2.
set -uo pipefail

echo "--- гашу vLLM ---"
pkill -f 'entrypoints.openai.api_serve[r]' || true
sleep 6

echo "--- карты перед стартом ---"
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader

SEP_LOG=/tmp/seppia_unbound.log
STR_LOG=/tmp/strata_512.log

echo "--- seppia GPU0 ---"
cd /srv/models/weights/seppia
CUDA_VISIBLE_DEVICES=0 nohup ./bin/seppia serve \
  /srv/models/weights/coding/unbound/IQ4_XS/Qwen4-35B-A3B-Unbound-IQ4_XS-00001-of-00002.gguf \
  --drafter dflash2 --drafter-path /srv/models/weights/coding/dflash2-radix \
  --quant kv=int8 --embed-host --ctx 262144 --port 8003 > "$SEP_LOG" 2>&1 &
echo "seppia pid $!"

echo "--- Strata 512K GPU2 ---"
cd /srv/models/strata-build/Strata
CUDA_VISIBLE_DEVICES=2 LD_LIBRARY_PATH=/srv/models/strata-build/cf/lib nohup \
  /srv/models/strata-build/venv/bin/python3 terminal/serve/server.py --engine strata \
  --config /srv/models/weights/strata/qwen4-gsq/configs/unbound-512.json > "$STR_LOG" 2>&1 &
echo "strata pid $!"

echo "--- жду порты (до 8 минут) ---"
for i in $(seq 1 96); do
  S=$(curl -s -m 2 http://127.0.0.1:8003/v1/models | head -c 40)
  T=$(curl -s -m 2 http://127.0.0.1:8095/v1/models | head -c 40)
  if [ -n "$S" ] && [ -n "$T" ]; then
    echo "оба ответили на $((i*5))с"
    break
  fi
  sleep 5
done

echo "--- итог ---"
curl -s -m 4 http://127.0.0.1:8003/v1/models | head -c 120; echo
curl -s -m 4 http://127.0.0.1:8095/v1/models | head -c 120; echo
ss -ltnp 2>/dev/null | grep -E '8003|8095' || echo "портов нет"
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
