#!/usr/bin/env bash
# QEngine 2.2+, тензор-параллель на ДВУХ картах: 0,1 (пара PHB, 262K, DFlash2 + авто-P2P/D3).
set -uo pipefail
LOG=/tmp/qe_tp2.log
DFLASH_MODEL="${FLASH_DFLASH_MODEL:-/srv/models/weights/coding/dflash2-radix/model.safetensors}"
QE_MODEL="${QE_MODEL:-/srv/models/qengine-build/models/Qwen4-35B-A3B-KF4-DenseINT8-QEngine}"

echo "--- гашу старый QEngine и процессы на GPU0/GPU1 ---"
pkill -f 'QEngine/server/app[.]py' 2>/dev/null || true
pkill -f 'seppia serv[e]' 2>/dev/null || true
sleep 6

free_mib() { nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i "$1"; }
for g in 0 1; do
  used=$(free_mib "$g")
  if [ "${used:-99999}" -gt 800 ]; then
    echo "СТОП: GPU$g занята (${used} MiB)."
    exit 3
  fi
done

echo "--- QEngine TP2 + DFlash2 на GPU 0,1 ---"
LD_LIBRARY_PATH=/srv/models/qengine-build/cuda13/lib \
CUDA_VISIBLE_DEVICES=0,1 \
FLASH_DFLASH=1 \
FLASH_DFLASH_MODEL="$DFLASH_MODEL" \
nohup /srv/models/qengine-build/venv/bin/python \
  /srv/models/qengine-build/QEngine/server/app.py \
  --host 127.0.0.1 --port 8080 --devices 0,1 \
  --model "$QE_MODEL" \
  --max-ctx 262144 > "$LOG" 2>&1 &

for i in $(seq 1 120); do
  if curl -s -m 3 http://127.0.0.1:8080/v1/models | grep -q '"id"'; then
    echo "ПОДНЯЛСЯ на $((i*5))с"
    if grep -q 'MTP drafts' "$LOG"; then
      echo "ВНИМАНИЕ: DFlash2 не загрузился, откат на MTP!"
      grep -iE 'dflash|mtp' "$LOG" | head -10
      exit 4
    fi
    grep -iE 'dflash|drafter|parallel|pool|d3' "$LOG" | head -10
    nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
    exit 0
  fi
  if ! pgrep -f 'QEngine/server/app[.]py' >/dev/null; then
    echo "УПАЛ, хвост лога:"; tail -40 "$LOG"; exit 1
  fi
  sleep 5
done
echo "не поднялся за 10 минут:"; tail -35 "$LOG"; exit 2
