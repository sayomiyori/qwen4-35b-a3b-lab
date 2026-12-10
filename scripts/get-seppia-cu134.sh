#!/usr/bin/env bash
# Ставит сборку seppia cu134 рядом со штатной, не трогая рабочую.
# Причина: наш бинарь собран CUDA 12.8 -> doctor говорит l2_hints:false,
# а апстрим включает L2::cache_hint только в cu134. Драйвер у нас 13.0, то есть cu134 подходит.
# Качаем с докачкой: GitHub рвёт соединение на ~50%.
set -uo pipefail
URL=https://github.com/sfumato-ai/seppia/releases/download/v0.6.4/seppia-linux-x86_64-cu134.tar.gz
TAR=/tmp/seppia-cu134.tar.gz
DIR=/tmp/seppia134
LOG=/tmp/get_seppia134.log
SIZE=590465890

echo "=== download $(date -Is) ===" > "$LOG"
for attempt in 1 2 3 4 5 6; do
  have=$(stat -c%s "$TAR" 2>/dev/null || echo 0)
  echo "--- attempt $attempt, have $have / $SIZE ---" >> "$LOG"
  [ "$have" -ge "$SIZE" ] && break
  curl -sS -L -C - --retry 5 --retry-delay 5 --retry-all-errors \
       -o "$TAR" "$URL" >> "$LOG" 2>&1
  sleep 3
done
have=$(stat -c%s "$TAR" 2>/dev/null || echo 0)
echo "=== final size $have / $SIZE ===" >> "$LOG"
[ "$have" -ge "$SIZE" ] || { echo "INCOMPLETE" >> "$LOG"; tail -5 "$LOG"; exit 1; }

rm -rf "$DIR"; mkdir -p "$DIR"
tar xzf "$TAR" -C "$DIR" >> "$LOG" 2>&1 || { echo "EXTRACT FAILED" >> "$LOG"; exit 1; }

BIN=$(find "$DIR" -type f -name seppia -perm -u+x | head -1)
echo "=== binary: $BIN ===" >> "$LOG"
[ -n "$BIN" ] || { echo "NO BINARY IN ARCHIVE" >> "$LOG"; exit 1; }

"$BIN" --version >> "$LOG" 2>&1
echo "=== doctor ===" >> "$LOG"
"$BIN" doctor --json /srv/models/weights/coding/Qwen4-35B-A3B-UD-IQ4_XS/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf >> "$LOG" 2>&1

echo "=== DONE $(date -Is) ===" >> "$LOG"
grep -E 'final size|binary:|version|l2_hints|cuda_driver' "$LOG"
