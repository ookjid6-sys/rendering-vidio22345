#!/bin/sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
OUT="$HERE/out"
mkdir -p "$OUT"
for f in "$HERE/ref.png" "$HERE/vo/voice.wav"; do
  [ -f "$f" ] || { echo "ERROR: file belum ada: $f"; exit 1; }
done
cd "$LIB"
# musik dark ambient dibuat dengan ffmpeg, dicampur dengan narasi
ffmpeg -y -i "$HERE/vo/voice.wav" \
  -f lavfi -i "sine=f=55:d=118" -f lavfi -i "sine=f=82.4:d=118" -f lavfi -i "anoisesrc=color=brown:d=118:a=0.3" \
  -filter_complex "[1]tremolo=f=0.1:d=0.7,volume=0.5[a];[2]tremolo=f=0.13:d=0.8,volume=0.3[b];[3]lowpass=f=300,volume=0.35[c];[a][b][c]amix=inputs=3:normalize=0,afade=t=in:d=3,afade=t=out:st=114:d=3.5[m];[0]aresample=48000[v];[m]aresample=48000[n];[v][n]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95" \
  -ac 2 "$OUT/mix.wav"
node core/render/video.mjs "$HERE" --fps 30 --workers 3 --size 1080x1920 --out "$OUT/video.mp4"
sh core/render/mux.sh "$OUT/video.mp4" "$OUT/mix.wav" "$OUT/final.mp4" 30
ls -lh "$OUT/final.mp4"
