#!/bin/sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
SRC="$HERE/../dead-internet"
mkdir -p "$HERE/out" "$HERE/vo"
cp "$SRC/vo/voice.wav" "$HERE/vo/voice.wav"
python3 - "$SRC" "$HERE" <<'PY'
import sys,wave,array
src,here=sys.argv[1:]
h=open(src+'/index.html',encoding='utf-8').read()
def sub(a,b):
    global h
    assert a in h,a
    h=h.replace(a,b)
sub('h:host','h:()=>g.drawImage(window.H(t),0,0)')
sub("img.onload=()=>{render(0);window.READY=true};img.src='ref.png';",'')
h=h.replace('<canvas ','<script src="mouth.js"></script><canvas ',1)+'<script type="module" src="host3d.js"></script>'
open(here+'/index.html','w',encoding='utf-8').write(h)
w=wave.open(here+'/vo/voice.wav')
n=w.getframerate()//30
v=[]
while True:
    d=array.array('h',w.readframes(n))
    if not d: break
    v.append((sum(x*x for x in d)/len(d))**.5)
top=sorted(v)[int(len(v)*.95)] or 1
open(here+'/mouth.js','w').write('window.A=%s'%[round(min(1,x/top),2) if x>top*.08 else 0 for x in v])
PY
# musik + render pakai langkah yang sama dengan proyek lama
sed -n '/^cd "\$LIB"/,$p' "$SRC/build.sh" > "$HERE/out/run.sh"
OUT="$HERE/out"
. "$HERE/out/run.sh"
