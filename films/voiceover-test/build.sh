#!/bin/sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB
OUT="$HERE/out"
mkdir -p "$OUT"
cd "$LIB"

ffmpeg -y -loglevel error -i "$HERE/vo/narration.wav" \
  -f lavfi -i "sine=frequency=55:duration=29.3" \
  -f lavfi -i "anoisesrc=color=brown:duration=29.3:amplitude=0.2" \
  -f lavfi -i "aevalsrc='0.8*sin(2*PI*90*t)*exp(-28*mod(t,0.28))':d=0.84" \
  -f lavfi -i "aevalsrc='0.9*sin(2*PI*75*t)*exp(-28*mod(t,0.22))':d=0.66" \
  -filter_complex "[0]aresample=44100[v];[1]volume=0.2[d];[2]lowpass=f=400,volume=0.35[n];[3]adelay=22300[k1];[4]adelay=27200[k2];[v][d][n][k1][k2]amix=inputs=5:duration=first:normalize=0,alimiter=limit=0.95" \
  -ar 44100 -ac 2 "$OUT/mix.wav"

node core/render/video.mjs "$HERE" --fps 30 --workers 3 --size 1080x1920 --out "$OUT/video.mp4"
sh core/render/mux.sh "$OUT/video.mp4" "$OUT/mix.wav" "$OUT/final.mp4" 30
ls -lh "$OUT/final.mp4"
