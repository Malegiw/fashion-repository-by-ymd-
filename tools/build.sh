#!/usr/bin/env bash
# Bangun ulang pakaian 3D. Sumber yang harus diunduh dulu ada di tools/README.md.
#   tools/build.sh lib       kompilasi pembantu C saja
#   tools/build.sh pakaian   pola, simulasi kain, kerutan: m/ dan w/
set -euo pipefail
T="$(cd "$(dirname "$0")" && pwd)"; export FR_WORK="${FR_WORK:-$T/../.work}"; mkdir -p "$FR_WORK"; FR_WORK="$(cd "$FR_WORK" && pwd)"
for x in pipe/cloth pipe/wr; do gcc -O3 -march=native -ffast-math -shared -fPIC -o "$T/$x.so" "$T/$x.c" -lm; done
if [ "${1:-}" = pakaian ]; then
  cd "$T/pipe"
  U="tee polo shirt shirts sweater hoodie tank jacket blazer cardigan straight slim jogger wide shorts"
  python3 clothes.py male $U
  python3 clothes.py female $U blouse skirta skirtp skirtm pencil
  python3 wrinkle.py $(ls "$T/../w" | sed 's/\.[^.]*$//' | sort -u)
fi
