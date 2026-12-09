#!/usr/bin/env bash
D=/srv/models/weights/coding/unbound/IQ4_XS
E=/srv/models/weights/coding/unbound/engram/Qwen4-35B-A3B-Unbound-engram-IQ4_NL.gguf_file
ln -sfn "$E" "$D/Qwen4-35B-A3B-Unbound-IQ4_XS-00002-of-00002.gguf"
ls -la "$D" | grep -E "0000[12]"
pkill -f "bin/seppia" 2>/dev/null || true
sleep 2
SP=$(find /srv/models/weights/seppia -maxdepth 3 -name seppia -type f | head -1)
cd /srv/models/weights/seppia
export CUDA_DEVICE_ORDER=PCI_BUS_ID
export CUDA_VISIBLE_DEVICES=0
nohup "$SP" serve "$D/Qwen4-35B-A3B-Unbound-IQ4_XS-00001-of-00002.gguf" \
  --drafter dflash2 --drafter-path /srv/models/weights/coding/dflash2-radix \
  --quant kv=int8 --embed-host --ctx 262144 --port 8003 \
  > /tmp/seppia_unbound.log 2>&1 &
for i in $(seq 1 45); do ss -ltn | grep -q 8003 && break; sleep 2; done
if ss -ltn | grep -q 8003; then
  echo "ПОДНЯТ: seppia + Unbound IQ4_XS на GPU0"
  curl -s -m 5 http://127.0.0.1:8003/v1/models | head -c 200; echo
else
  echo "НЕ ПОДНЯЛСЯ:"; tail -8 /tmp/seppia_unbound.log
fi
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
