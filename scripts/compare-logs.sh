#!/usr/bin/env bash
# Разбор логов двух сессий seppia: построчное сравнение по одинаковым промптам.
set -uo pipefail
A=/tmp/seppia_stock_8003.log
B=/tmp/seppia_unbound_8013.log

parse() {
  awk '
    /^chat id=/ {
      p=""; c=""; t=""
      for (i=1;i<=NF;i++) {
        if ($i ~ /^prompt=/)     p=substr($i,8)
        if ($i ~ /^completion=/) c=substr($i,12)
        if ($i ~ /^tok_s=/)      t=substr($i,7)
      }
      n++; P[n]=p; C[n]=c; T[n]=t
    }
    /seppia:perf/ {
      a=""; d=""
      if (match($0, /accept=[0-9.]+/))  a=substr($0,RSTART+7,RLENGTH-7)
      if (match($0, /decode=[0-9.]+/))  d=substr($0,RSTART+7,RLENGTH-7)
      A[n]=a; D[n]=d
    }
    END {
      for (i=1;i<=n;i++)
        printf "%d %s %s %s %s %s\n", i, P[i], C[i], T[i], A[i], D[i]
    }
  ' "$1"
}

parse "$A" > /tmp/_a.txt
parse "$B" > /tmp/_b.txt

echo "=== поштучно (prompt / completion / tok_s / accept / decode_s) ==="
printf "%-3s | %-32s | %-32s\n" "N" "STOCK 8003" "UNBOUND 8013"
join -j 1 -o 1.1,1.2,1.3,1.4,1.5,1.6,2.2,2.3,2.4,2.5,2.6 /tmp/_a.txt /tmp/_b.txt \
| awk '{printf "%-3s | p=%-4s out=%-6s %-6s acc=%-5s %.2fs | p=%-4s out=%-6s %-6s acc=%-5s %.2fs\n", $1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11}'

echo
echo "=== итоги по сессиям ==="
for f in "$A" "$B"; do
  awk -v name="$(basename "$f")" '
    /^chat id=/ {
      for (i=1;i<=NF;i++) {
        if ($i ~ /^completion=/) { c=substr($i,12); tok+=c; n++ }
        if ($i ~ /^tok_s=/)      { t=substr($i,7);  wsum+=t*c }
        if ($i ~ /^prompt=/)     { p=substr($i,8);  psum+=p }
      }
    }
    /seppia:perf/ {
      if (match($0,/decode=[0-9.]+/)) { d=substr($0,RSTART+7,RLENGTH-7); dsum+=d }
      if (match($0,/accept=[0-9.]+/)) { a=substr($0,RSTART+7,RLENGTH-7); asum+=a; an++ }
    }
    END {
      printf "%-28s запросов=%d  сгенерировано=%d ток  промпт=%d ток\n", name, n, tok, psum
      printf "%-28s средневзвешенный декод=%.1f tok/s  чистое время декода=%.2f с\n", "", (tok>0? wsum/tok:0), dsum
      printf "%-28s средний accept=%.2f ток/раунд\n", "", (an>0? asum/an:0)
    }
  ' "$f"
  echo
done
