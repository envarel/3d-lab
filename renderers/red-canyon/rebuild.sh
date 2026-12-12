#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
ridge=$(mktemp)
trap 'rm -f "$ridge"' EXIT
python3 tools/build.py ridge | tee "$ridge"
job=$(head -1 "$ridge")
test -s "$job/film/frames"
assets="$root/experiments/environments/red-canyon"
cp "$root"/renderers/red-canyon/*.cpp "$job/film/"
cd "$job"
blender -b --disable-autoexec "$assets/blender/Bronco-Red-Canyon.blend" --python-exit-code 1 -P "$root/renderers/red-canyon/land.py"
convert DR.png -depth 8 rgb:film/livery
for name in rock_boulder_dry rock_face_03 rocky_trail_02; do
    convert "$assets/src/$name.jpg" -depth 8 "rgb:film/$name"
done
convert "$assets/src/sky.hdr" -depth 8 rgb:film/sky
(
 cd film
 g++ -O3 -march=native -ffast-math -fopenmp bake.cpp -o bake
 ./bake
)
bash "$root/renderers/red-canyon/movie"
