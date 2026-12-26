#!/usr/bin/env bash
# Bangun ulang model 3D. Sumber yang harus diunduh dulu ada di tools/README.md.
#   tools/build.sh lib       kompilasi pembantu C saja
#   tools/build.sh pakaian   badan, pakaian, rambut, kerutan
#   tools/build.sh kepala    wajah, rambut, dan bentuk tubuh
set -euo pipefail
T="$(cd "$(dirname "$0")" && pwd)"; export FR_WORK="${FR_WORK:-$T/../.work}"; mkdir -p "$FR_WORK"; FR_WORK="$(cd "$FR_WORK" && pwd)"
for x in pipe/cloth pipe/wr head/rs; do gcc -O3 -march=native -ffast-math -shared -fPIC -o "$T/$x.so" "$T/$x.c" -lm; done
if [ "${1:-}" = pakaian ]; then
  cd "$T/pipe"
  for g in male female; do python3 clothes.py $g; python3 extras.py $g; done
  python3 lash0.py; python3 strands.py m f
  python3 wrinkle.py $(ls "$T/../w" | sed 's/\.[^.]*$//' | sort -u)
elif [ "${1:-}" = kepala ]; then
  cd "$FR_WORK"; H="$T/head"; A="Male_10 Male_09 Male_07 Medical_Female_01 Business_Female_04 Female_Adult_07"
  python3 "$H/rbget.py"; python3 "$H/rbload.py" $A; python3 "$H/v0.py" $A; python3 "$H/mh.py"
  node "$T/web/titik-wajah.mjs" $(for a in $A; do echo "$FR_WORK/${a}_front.png"; done) "$FR_WORK/mh_m.png" "$FR_WORK/mh_f.png"
  for s in mhuv param param2 hand pack hairpack facekit reexp shape; do python3 "$H/$s.py"; done
  node "$T/web/gambar-kepala.mjs"
fi
