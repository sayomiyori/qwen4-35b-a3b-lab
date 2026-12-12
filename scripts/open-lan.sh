#!/usr/bin/env bash
# Открывает 8003 и 8013 для локальной подсети LAN_SUBNET и проверяет доступ по LAN_HOST.
set -uo pipefail
LAN_SUBNET="${LAN_SUBNET:-192.168.0.0/24}"
LAN_HOST="${LAN_HOST:-127.0.0.1}"

echo "=== кто сейчас подключён по ssh ==="
ss -tn 2>/dev/null | awk '$4 ~ /:22$/ {print $5}' | sed 's/:[0-9]*$//' | sort -u | grep -v '^$'

echo
echo "=== ufw: 8003 и 8013 для LAN ($LAN_SUBNET) ==="
for port in 8003 8013; do
  sudo -n ufw allow from "$LAN_SUBNET" to any port "$port" proto tcp >/dev/null 2>&1 \
    && echo "  $port: правило добавлено" || echo "  $port: не добавлено (нет прав или уже есть)"
done
sudo -n ufw status 2>/dev/null | grep -E '8003|8013|8095'

echo
echo "=== проверка по LAN-адресу (с самой машины) ==="
for port in 8003 8013; do
  printf '%s: ' "$port"
  curl -s -m 5 "http://$LAN_HOST:$port/v1/models" -o /dev/null -w 'HTTP %{http_code}\n'
done

echo
echo "=== адреса ==="
echo "http://$LAN_HOST:8003/   сток, чат-UI"
echo "http://$LAN_HOST:8003/v1 model=qwen4-35b-a3b"
echo "http://$LAN_HOST:8013/   Unbound, чат-UI"
echo "http://$LAN_HOST:8013/v1 model=qwen4-35b-a3b-unbound"
echo "http://$LAN_HOST:8095/v1 Strata, model=qwen4-35b-unbound-strata"
