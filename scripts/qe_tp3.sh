#!/usr/bin/env bash
# QEngine, тензор-параллель на ТРЁХ картах: 0,1,2 (262K, 16 слотов).
# Правило 9.3 из HANDOFF: сплит молча садится на две карты, если третья занята,
# поэтому сначала гасим seppia (GPU0) и Strata (GPU2) и проверяем, что все три пусты.
set -uo pipefail
LOG=/tmp/qe_tp3.log

echo "--- гашу seppia и Strata (штатный режим вернётся через /tmp/restore_best.sh) ---"
pkill -f 'seppia serv[e]' 2>/dev/null || true
pkill -9 -f 'build/strata' 2>/dev/null || true
pkill -9 -f 'terminal/serve/server.py' 2>/dev/null || true
sleep 10

echo "--- карты перед стартом ---"
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader

free_mib() { nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i "$1"; }
for g in 0 1 2; do
  used=$(free_mib "$g")
  if [ "${used:-99999}" -gt 800 ]; then
    echo "СТОП: GPU$g занята (${used} MiB). Сплит на трёх не поднимется, цифры будут врать."
    exit 3
  fi
done
echo "все три карты свободны"

echo "--- QEngine TP3 на 0,1,2 (с DFlash2) ---"
DFLASH_MODEL="${FLASH_DFLASH_MODEL:-/srv/models/weights/coding/dflash2-radix/model.safetensors}"
QE_MODEL="${QE_MODEL:-/srv/models/qengine-build/models/Qwen4-35B-A3B-KF4-DenseINT8-QEngine}"
LD_LIBRARY_PATH=/srv/models/qengine-build/cuda13/lib \
CUDA_VISIBLE_DEVICES=0,1,2 \
FLASH_PAR=tp \
FLASH_DFLASH=1 \
FLASH_DFLASH_MODEL="$DFLASH_MODEL" \
nohup /srv/models/qengine-build/venv/bin/python \
  /srv/models/qengine-build/QEngine/server/app.py \
  --host 127.0.0.1 --port 8080 --devices 0,1,2 \
  --model "$QE_MODEL" \
  --max-ctx 262144 > "$LOG" 2>&1 &

echo "pid $!, лог $LOG"
for i in $(seq 1 120); do
  if curl -s -m 3 http://127.0.0.1:8080/v1/models | grep -q '"id"'; then
    echo "ПОДНЯЛСЯ на $((i*5))с"
    curl -s -m 5 http://127.0.0.1:8080/v1/models | head -c 240; echo
    grep -iE 'dflash|drafter|parallel|tensor|tp|mode' "$LOG" | head -10
    nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
    exit 0
  fi
  if ! pgrep -f 'QEngine/server/app[.]py' >/dev/null; then
    echo "УПАЛ, хвост лога:"; tail -40 "$LOG"; exit 1
  fi
  sleep 5
done
echo "не поднялся за 10 минут:"; tail -35 "$LOG"; exit 2
