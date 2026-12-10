#!/bin/sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
BASE="$HERE/../dead-internet-3d"
cp "$BASE/host3d.js" "$HERE/host3d.js"
sed 's|^\. "$HERE/out/run.sh"|. "$HERE/patch.sh"|' "$BASE/build.sh" > "$HERE/base.sh"
grep -q patch.sh "$HERE/base.sh"
sh "$HERE/base.sh"
