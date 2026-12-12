#!/usr/bin/env bash
# Публикация 8013 в WireGuard и дымовой тест обоих серверов.
set -uo pipefail
WG_SUBNET="${WG_SUBNET:-10.0.0.0/24}"
WG_HOST="${WG_HOST:-10.0.0.1}"

echo "=== ufw: 8013 из WG ($WG_SUBNET) ==="
sudo -n ufw allow from "$WG_SUBNET" to any port 8013 proto tcp >/dev/null 2>&1 \
  && echo "правило добавлено" || echo "ufw: нет прав или правило уже есть"
sudo -n ufw status 2>/dev/null | grep -E '8003|8013|8095'

echo
echo "=== модели ==="
for p in 8003 8013 8095; do
  printf '%s: ' "$p"
  curl -s -m 5 "http://127.0.0.1:$p/v1/models" | head -c 200
  echo
done

echo
echo "=== дымовой тест (16 токенов) ==="
for p in 8003 8013; do
  printf '%s: ' "$p"
  curl -s -m 60 "http://127.0.0.1:$p/v1/chat/completions" \
    -H 'content-type: application/json' \
    -d '{"messages":[{"role":"user","content":"Назови столицу Франции одним словом."}],"max_tokens":16,"temperature":0,"chat_template_kwargs":{"enable_thinking":false}}' \
    | head -c 300
  echo
done

echo
echo "=== VRAM ==="
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
echo
echo "=== адреса из WG ($WG_HOST) ==="
echo "8003 stock    http://$WG_HOST:8003/   /v1  model=qwen4-35b-a3b"
echo "8013 unbound  http://$WG_HOST:8013/   /v1  model=qwen4-35b-a3b-unbound"
echo "8095 strata   http://$WG_HOST:8095/   /v1  model=qwen4-35b-unbound-strata"
