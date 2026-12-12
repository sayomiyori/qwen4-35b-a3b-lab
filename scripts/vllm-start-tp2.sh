#!/usr/bin/env bash
# vLLM W4A16 TP2 на GPU 1+2. Запуск: bash /tmp/vllm_start.sh [MAXLEN] [KV]
set -uo pipefail
MAXLEN="${1:-262144}"
KV="${2:-auto}"
MODEL=/srv/models/weights/vllm/qwen4-w4a16
PY="${VLLM_PYTHON:-$HOME/.local/share/ailab/vllm/bin/python}"
LOG=/tmp/vllm_tp2.log
CHAT_TEMPLATE=/tmp/chat_template_c1.jinja

pgrep -f "vllm.entrypoints.openai.api_server" >/dev/null && { echo "уже запущен"; exit 0; }

grep -q '"model_type": "qwen4_exp"' "$MODEL/config.json" || {
  echo "конфиг не пропатчен"; exit 1; }

[ -f "$CHAT_TEMPLATE" ] || { echo "нет chat template $CHAT_TEMPLATE"; exit 1; }

export CUDA_DEVICE_ORDER=PCI_BUS_ID
export CUDA_VISIBLE_DEVICES=1,2
export NCCL_P2P_DISABLE=1
export NCCL_CUMEM_ENABLE=0
export VLLM_WORKER_MULTIPROC_METHOD=spawn

EXTRA=()
if [ "$KV" != "auto" ]; then EXTRA+=(--kv-cache-dtype "$KV"); fi

nohup $PY -m vllm.entrypoints.openai.api_server \
  --model "$MODEL" \
  --served-model-name qwen4-35b-a3b-w4a16 \
  --trust-remote-code \
  --chat-template "$CHAT_TEMPLATE" \
  --tensor-parallel-size 2 \
  --disable-custom-all-reduce \
  --engram-config.disk_offload true \
  --max-model-len "$MAXLEN" \
  --gpu-memory-utilization 0.94 \
  --max-num-seqs 8 \
  --max-num-batched-tokens 8192 \
  --enable-prefix-caching \
  --language-model-only \
  --speculative-config '{"method":"mtp","num_speculative_tokens":2,"index_share_for_mtp_iteration":true}' \
  "${EXTRA[@]}" \
  --host 127.0.0.1 --port 8017 > "$LOG" 2>&1 &

echo "запускаю, maxlen=$MAXLEN kv=$KV, лог $LOG"
for i in $(seq 1 120); do
  if curl -s -m 3 http://127.0.0.1:8017/v1/models | grep -q '"id"'; then
    echo "ПОДНЯЛСЯ"
    curl -s -m 5 http://127.0.0.1:8017/v1/models | head -c 260; echo
    nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
    exit 0
  fi
  if ! pgrep -f "vllm.entrypoints.openai.api_server" >/dev/null; then
    echo "УПАЛ, хвост лога:"; tail -25 "$LOG"; exit 1
  fi
  sleep 5
done
echo "не поднялся за 10 минут:"; tail -25 "$LOG"
