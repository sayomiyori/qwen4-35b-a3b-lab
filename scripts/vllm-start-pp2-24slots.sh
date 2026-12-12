#!/usr/bin/env bash
# vLLM W4A16 PP2 с широкой параллельностью. Запуск: bash /tmp/vllm_start_pp2_big.sh [MAXLEN] [MAXSEQS]
set -uo pipefail
MAXLEN="${1:-32768}"
MAXSEQS="${2:-32}"
MODEL=/srv/models/weights/vllm/qwen4-w4a16
PY="${VLLM_PYTHON:-$HOME/.local/share/ailab/vllm/bin/python}"
LOG=/tmp/vllm_pp2big.log
CHAT_TEMPLATE=/tmp/chat_template_c1.jinja

pgrep -f "entrypoints.openai.api_serve[r]" >/dev/null && { echo "движок уже запущен"; exit 0; }

export CUDA_DEVICE_ORDER=PCI_BUS_ID
export CUDA_VISIBLE_DEVICES=1,2
export NCCL_P2P_DISABLE=1
export NCCL_CUMEM_ENABLE=0
export VLLM_WORKER_MULTIPROC_METHOD=spawn

nohup $PY -m vllm.entrypoints.openai.api_server \
  --model "$MODEL" \
  --served-model-name qwen4-35b-a3b-w4a16 \
  --trust-remote-code \
  --chat-template "$CHAT_TEMPLATE" \
  --tensor-parallel-size 1 \
  --pipeline-parallel-size 2 \
  --engram-config.disk_offload true \
  --max-model-len "$MAXLEN" \
  --gpu-memory-utilization 0.94 \
  --max-num-seqs "$MAXSEQS" \
  --max-num-batched-tokens 8192 \
  --enable-prefix-caching \
  --language-model-only \
  --speculative-config '{"method":"mtp","num_speculative_tokens":2,"index_share_for_mtp_iteration":true}' \
  --host 127.0.0.1 --port 8017 > "$LOG" 2>&1 &

echo "запускаю PP2 big: maxlen=$MAXLEN seqs=$MAXSEQS, лог $LOG"
for i in $(seq 1 120); do
  if curl -s -m 3 http://127.0.0.1:8017/v1/models | grep -q '"id"'; then
    echo "ПОДНЯЛСЯ"
    grep -E 'GPU KV cache size|Maximum concurrency' "$LOG" | tail -3
    nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
    exit 0
  fi
  if ! pgrep -f "entrypoints.openai.api_serve[r]" >/dev/null; then
    echo "УПАЛ, хвост лога:"; tail -40 "$LOG"; exit 1
  fi
  sleep 5
done
echo "не поднялся за 10 минут:"; tail -30 "$LOG"
