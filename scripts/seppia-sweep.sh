#!/usr/bin/env bash
# Свип конфига seppia на GPU1 (порт 8013). Прод на 8003/8095 не трогается.
# Использование: bash /tmp/seppia-sweep.sh
#
# Ранжируем на дешёвой метрике (короткий код + глубина 100K), победителя
# подтверждаем дорогой (487K) отдельным прогоном.
#
# Первая пара — A/B сборок на одинаковых весах и флагах: cu128 (штатный v0.6.3,
# l2_hints:false) против cu134 (v0.6.4, l2_hints:true). Драйвер 13.0, так что cu134 валиден.
set -uo pipefail
BENCH="$(cd "$(dirname "${BASH_SOURCE[0]}")/../bench" && pwd)"
NEW=/tmp/seppia134/bin/seppia
OLD=/srv/models/weights/seppia/bin/seppia
GGUF=/srv/models/weights/coding/Qwen4-35B-A3B-UD-IQ4_XS/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf
DRAFT=/srv/models/weights/coding/dflash2-radix
PORT=8013
EP=http://127.0.0.1:$PORT
MODEL=qwen4-35b-a3b
OUT=/tmp/sweep_results.txt
: > "$OUT"

stop_server() { pkill -f "port $PORT" 2>/dev/null; sleep 4; }

start_server() {
  local label=$1 bin=$2; shift 2
  stop_server
  echo "--- $label ---" | tee -a "$OUT"
  CUDA_VISIBLE_DEVICES=1 nohup "$bin" serve "$GGUF" \
    --drafter dflash2 --drafter-path "$DRAFT" \
    --quant kv=seal2 --embed-host --ctx 524288 \
    --host 127.0.0.1 --port $PORT "$@" > "/tmp/seppia_$label.log" 2>&1 &
  for i in $(seq 1 40); do
    if curl -s -m 3 "$EP/v1/models" | grep -q '"id"'; then
      echo "  поднялся на $((i*3))с" | tee -a "$OUT"
      return 0
    fi
    sleep 3
  done
  echo "  НЕ ПОДНЯЛСЯ, хвост лога:" | tee -a "$OUT"
  tail -12 "/tmp/seppia_$label.log" | tee -a "$OUT"
  return 1
}

probe() {
  local label=$1
  /usr/bin/python3 "$BENCH/short_code.py" "$EP" "$MODEL" "sweep-$label" 2>&1 | tail -1 | tee -a "$OUT"
  /usr/bin/python3 "$BENCH/needle.py" "$EP" "$MODEL" 100000 2>&1 | tail -2 | tee -a "$OUT"
}

# 0. контроль: старый бинарь cu128 на тех же стоковых весах
if start_server old_cu128 "$OLD"; then probe old_cu128; fi

# 1. новый бинарь cu134, дефолтные флаги
if start_server new_cu134 "$NEW"; then probe new_cu134; fi

# 2. явный профиль 3090
if start_server prof3090 "$NEW" --profile 3090; then probe prof3090; fi

# 3. окно драфтера на максимум для dflash2 (клампится к block_size-1)
if start_server dt7 "$NEW" --profile 3090 --draft-tokens 7; then probe dt7; fi

# 4. плюс адаптивный порог 0.35
if start_server dt7_mc35 "$NEW" --profile 3090 --draft-tokens 7 --min-confidence 0.35; then probe dt7_mc35; fi

# 5. порог ниже - драфтуем больше, риск отказа выше
if start_server dt7_mc20 "$NEW" --profile 3090 --draft-tokens 7 --min-confidence 0.2; then probe dt7_mc20; fi

# 6. контроль: окно 5
if start_server dt5 "$NEW" --profile 3090 --draft-tokens 5; then probe dt5; fi

stop_server
echo "=== свип закончен ==="
cat "$OUT"
