#!/usr/bin/env bash
# Сборка seppia из main: нужен фикс QSA radix-select (#94), которого нет в v0.6.4.
# Баг бьёт именно в рабочем диапазоне >192K на 3090: неверный top-k или cudaErrorIllegalAddress.
set -uo pipefail
SRC=/srv/models/seppia-src
OV=/srv/models/qengine-build/cuda13
LOG=/tmp/seppia_build.log
: > "$LOG"

echo "=== clone $(date -Is) ===" >> "$LOG"
if [ -d "$SRC/.git" ]; then
  git -C "$SRC" fetch --depth 1 origin main >> "$LOG" 2>&1
  git -C "$SRC" reset --hard origin/main >> "$LOG" 2>&1
else
  git clone --depth 1 https://github.com/sfumato-ai/seppia.git "$SRC" >> "$LOG" 2>&1 || { echo "CLONE FAILED" >> "$LOG"; exit 1; }
fi
git -C "$SRC" log --oneline -1 >> "$LOG" 2>&1

echo "=== configure $(date -Is) ===" >> "$LOG"
cmake -S "$SRC" -B "$SRC/build" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CUDA_COMPILER="$OV/bin/nvcc" \
  -DCMAKE_CUDA_ARCHITECTURES=86 \
  -DCMAKE_CXX_COMPILER=/usr/bin/g++-13 \
  -DCMAKE_CUDA_HOST_COMPILER=/usr/bin/g++-13 \
  -DCUDAToolkit_ROOT="$OV" \
  -DCMAKE_CXX_FLAGS="-I$OV/include_extra" \
  -DCMAKE_CUDA_FLAGS="-I$OV/include_extra -DCCCL_DISABLE_CTK_COMPATIBILITY_CHECK" >> "$LOG" 2>&1 \
  || { echo "CONFIGURE FAILED" >> "$LOG"; tail -30 "$LOG"; exit 1; }

echo "=== build $(date -Is) ===" >> "$LOG"
cmake --build "$SRC/build" -j "$(nproc)" --target seppia >> "$LOG" 2>&1 \
  || { echo "BUILD FAILED" >> "$LOG"; tail -40 "$LOG"; exit 1; }

BIN=$(find "$SRC/build" -type f -name seppia -perm -u+x | head -1)
echo "=== built: $BIN ===" >> "$LOG"
"$BIN" --version >> "$LOG" 2>&1
"$BIN" doctor --json /srv/models/weights/coding/Qwen4-35B-A3B-UD-IQ4_XS/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf >> "$LOG" 2>&1
echo "=== DONE $(date -Is) ===" >> "$LOG"
grep -E 'built:|version|l2_hints' "$LOG" | tail -5
