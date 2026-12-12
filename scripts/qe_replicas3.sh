#!/usr/bin/env bash
# QEngine 2.2+, три независимые реплики на GPU 0,1,2 (--replicas 3, 262K, DFlash2, общая таблица n-gram в RAM).
set -uo pipefail
LOG=/tmp/qe_rep3.log
DFLASH_MODEL="${FLASH_DFLASH_MODEL:-/srv/models/weights/coding/dflash2-radix/model.safetensors}"
QE_MODEL="${QE_MODEL:-/srv/models/qengine-build/models/Qwen4-35B-A3B-KF4-DenseINT8-QEngine}"

echo "--- освобождаю все три карты ---"
pkill -f 'QEngine/server/app[.]py' 2>/dev/null || true
pkill -f 'seppia serv[e]' 2>/dev/null || true
pkill -9 -f 'build/strata' 2>/dev/null || true
pkill -9 -f 'terminal/serve/server.py' 2>/dev/null || true
sleep 8

free_mib() { nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i "$1"; }
for g in 0 1 2; do
  used=$(free_mib "$g")
  if [ "${used:-99999}" -gt 800 ]; then
    echo "СТОП: GPU$g занята (${used} MiB)."
    exit 3
  fi
done

echo "--- QEngine --replicas 3 на GPU 0,1,2 ---"
LD_LIBRARY_PATH=/srv/models/qengine-build/cuda13/lib \
CUDA_VISIBLE_DEVICES=0,1,2 \
FLASH_DFLASH=1 \
FLASH_DFLASH_MODEL="$DFLASH_MODEL" \
nohup /srv/models/qengine-build/venv/bin/python \
  /srv/models/qengine-build/QEngine/server/app.py \
  --host 127.0.0.1 --port 8080 --devices 0,1,2 --replicas 3 \
  --model "$QE_MODEL" \
  --max-ctx 262144 > "$LOG" 2>&1 &

for i in $(seq 1 120); do
  if curl -s -m 3 http://127.0.0.1:8080/v1/models | grep -q '"id"'; then
    echo "ПОДНЯЛСЯ на $((i*5))с"
    grep -iE 'dflash|replica|pool|mode' "$LOG" | head -12
    nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
    exit 0
  fi
  if ! pgrep -f 'QEngine/server/app[.]py' >/dev/null; then
    echo "УПАЛ, хвост лога:"; tail -40 "$LOG"; exit 1
  fi
  sleep 5
done
echo "не поднялся за 10 минут:"; tail -35 "$LOG"; exit 2
