#!/bin/sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB
OUT="$HERE/out"
mkdir -p "$OUT"
cd "$LIB"
VO="$HERE/vo/narration.wav"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VO")
SIL=$(ffmpeg -i "$VO" -af silencedetect=n=-35dB:d=0.25 -f null - 2>&1 | grep -o 'silence_end: [0-9.]*' | awk '{printf "%s,", $2}')
TOT=$(awk "BEGIN{printf \"%.2f\", $DUR+1.2}")
echo "window.DUR=$TOT;window.VOD=$DUR;window.SIL=[$SIL];" > "$HERE/timing.js"
cat "$HERE/timing.js"

ffmpeg -y -loglevel error -i "$VO" \
  -f lavfi -i "aevalsrc='0.5*sin(2*PI*55*t)+0.35*sin(2*PI*58.3*t)+0.2*sin(2*PI*110*t)*(0.5+0.5*sin(2*PI*0.07*t))':d=$TOT" \
  -f lavfi -i "anoisesrc=color=brown:amplitude=0.5:duration=$TOT" \
  -f lavfi -i "aevalsrc='(random(0)-0.5)*(exp(-40*mod(t,0.92))+exp(-40*mod(t+0.72,0.92)))':d=$TOT" \
  -f lavfi -i "aevalsrc='(sin(2*PI*311*t)+sin(2*PI*370*t))*0.3*between(mod(t,37),0.2,1.8)':d=$TOT" \
  -filter_complex "[0]aresample=44100,apad[v];[1]volume=0.12[a];[2]lowpass=f=300,volume=0.3[r];[3]lowpass=f=2500,volume=0.22[c];[4]aecho=0.8:0.7:300:0.4,volume=0.08[h];[v][a][r][c][h]amix=inputs=5:duration=shortest:normalize=0,alimiter=limit=0.95" \
  -t $TOT -ar 44100 -ac 2 "$OUT/mix.wav"

node core/render/video.mjs "$HERE" --fps 30 --workers 3 --size 1080x1920 --out "$OUT/video.mp4"
sh core/render/mux.sh "$OUT/video.mp4" "$OUT/mix.wav" "$OUT/final.mp4" 30
ls -lh "$OUT/final.mp4"
