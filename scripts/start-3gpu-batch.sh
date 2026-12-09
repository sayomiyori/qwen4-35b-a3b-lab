#!/usr/bin/env bash
# Три карты + батч-слоты: 8 стримов = 829 tok/s (этап 18). Гасит всё на 8095 и 8003.
# Запуск: BATCH=8 CTX=32768 bash /srv/models/strata-build/start-3gpu-batch.sh
set -euo pipefail
BATCH="${BATCH:-8}"
CTX="${CTX:-32768}"
CFG=/srv/models/weights/strata/qwen4-gsq/configs/unbound-3gpu-mtp.json
cd /srv/models/strata-build/Strata

pkill -9 -f "build/strata" 2>/dev/null || true
pkill -9 -f "terminal/serve/server.py" 2>/dev/null || true
pkill -9 -f "bin/seppia" 2>/dev/null || true
for i in $(seq 1 30); do
  ss -ltn | grep -q 8095 || break
  fuser -k 8095/tcp 2>/dev/null || true
  sleep 1
done
sleep 2

python3 - "$CFG" "$BATCH" "$CTX" <<'PY'
import json, sys
path, batch, ctx = sys.argv[1], sys.argv[2], sys.argv[3]
cfg = json.load(open(path))
args = cfg["args"]
for name, value in (("--batch", batch), ("--max-context", ctx)):
    if name in args:
        args[args.index(name) + 1] = value
    else:
        args += [name, value]
cfg["args"] = args
json.dump(cfg, open(path, "w"), ensure_ascii=False, indent=1)
print("batch =", batch, "| ctx =", ctx)
PY

export LD_LIBRARY_PATH="/srv/models/strata-build/cf/lib:${LD_LIBRARY_PATH:-}"
export PATH="/srv/models/strata-build/cf/bin:$PATH"
export CUDA_DEVICE_ORDER=PCI_BUS_ID
export CUDA_VISIBLE_DEVICES=0,1,2     # у serve нет --gpus: карты только здесь
nohup /srv/models/strata-build/venv/bin/python3 terminal/serve/server.py \
  --engine strata --config "$CFG" > /tmp/strata_3gpu_batch.log 2>&1 &

for i in $(seq 1 90); do
  ss -ltn | grep -q 8095 && break
  sleep 4
done
if ss -ltn | grep -q 8095; then
  echo "поднят: 3 карты, батч $BATCH, ctx $CTX -> http://127.0.0.1:8095"
  nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
else
  echo "НЕ ПОДНЯЛСЯ:"; tail -15 /tmp/strata_3gpu_batch.log
  exit 1
fi
