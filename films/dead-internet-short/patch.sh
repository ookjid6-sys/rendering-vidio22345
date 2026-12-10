# kalau viewport renderer landscape, putar canvas supaya tetap terisi penuh
echo '<style>@media (orientation:landscape){canvas{position:absolute;left:0;top:0;width:100vh;height:100vw;transform-origin:0 0;transform:rotate(90deg) translateY(-100%)}}</style>' >> "$HERE/index.html"
sed -i 's|^sh core/render/mux.sh|sh "$HERE/fix.sh" "$OUT/video.mp4"\n&|' "$OUT/run.sh"
grep -q fix.sh "$OUT/run.sh"
. "$OUT/run.sh"
SIZE=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$OUT/final.mp4")
echo "UKURAN FINAL: $SIZE"
[ "$SIZE" = "1080x1920" ]
