#!/usr/bin/env bash
pkill -f "build/strata" 2>/dev/null || true
pkill -f "serve/server.py" 2>/dev/null || true
sleep 3
cd /srv/models/strata-build/Strata
export LD_LIBRARY_PATH="/srv/models/strata-build/cf/lib:${LD_LIBRARY_PATH:-}"
export PATH="/srv/models/strata-build/cf/bin:$PATH"
export CUDA_DEVICE_ORDER=PCI_BUS_ID
export CUDA_VISIBLE_DEVICES=2
PY=/srv/models/strata-build/venv/bin/python3
nohup $PY terminal/serve/server.py --engine strata \
  --config /srv/models/weights/strata/qwen4-gsq/configs/unbound-512.json \
  > /tmp/strata_512.log 2>&1 &
for i in $(seq 1 60); do ss -ltn | grep -q 8095 && break; sleep 3; done
if ss -ltn | grep -q 8095; then
  echo "ПОДНЯТ: Strata Unbound 512K"
  curl -s -m 5 http://127.0.0.1:8095/v1/models | head -c 260; echo
else
  echo "НЕ ПОДНЯЛСЯ:"; tail -12 /tmp/strata_512.log
fi
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
