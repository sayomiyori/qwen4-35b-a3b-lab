#!/usr/bin/env bash
# Ставит сборку из main (v0.6.4 + фикс QSA radix-select #94) как дефолтную.
# Порядок важен: бинарь занят работающими серверами, поэтому сначала гасим, потом копируем.
set -uo pipefail
BIN=/srv/models/seppia134/bin/seppia
NEW=/srv/models/seppia-src/build/seppia

echo "=== гашу серверы ==="
pkill -f 'port 8003' 2>/dev/null || true
pkill -f 'port 8013' 2>/dev/null || true
sleep 6
pgrep -af 'seppia serve' | head -3 || echo "сеппия не запущена"

echo "=== ставлю новый бинарь ==="
[ -f "$BIN.v064-release" ] || cp "$BIN" "$BIN.v064-release"
cp "$NEW" "$BIN"
chmod +x "$BIN"
"$BIN" --version
git -C /srv/models/seppia-src log --oneline -1

echo "=== поднимаю штатный режим ==="
bash /tmp/start-seppia.sh 0 8003 stock 524288 2>&1 | tail -4
bash /tmp/start-seppia.sh 1 8013 unbound 524288 2>&1 | tail -4

echo "=== дымовой тест ==="
for p in 8003 8013; do
  printf '%s: ' "$p"
  curl -s -m 90 "http://127.0.0.1:$p/v1/chat/completions" \
    -H 'content-type: application/json' \
    -d '{"messages":[{"role":"user","content":"Скажи одно слово: работает."}],"max_tokens":12,"temperature":0,"chat_template_kwargs":{"enable_thinking":false}}' \
    | head -c 160
  echo
done
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
