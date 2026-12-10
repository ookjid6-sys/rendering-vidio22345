#!/bin/sh
set -e
V="$1"
W=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$V")
H=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$V")
echo "UKURAN RENDER: ${W}x${H}"
F="scale=1080:1920,setsar=1"
[ "$W" -gt "$H" ] && F="transpose=2,$F"
ffmpeg -y -i "$V" -vf "$F" -c:v libx264 -crf 18 -pix_fmt yuv420p -r 30 "$V.tmp.mp4"
mv "$V.tmp.mp4" "$V"
