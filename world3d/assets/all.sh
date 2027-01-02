#!/bin/sh
# Rebuilds every asset of the 3D world (about three minutes). PY must have requirements.txt installed.
set -e
cd "$(dirname "$0")"; PY=${PY:-python3}; OUT=../../source/public/assets/wereld
node trees.mjs > /dev/null
for s in terrain surface export_surface foliage_atlas tiles plants map_trees water landmarks camp things meadow strand glacier; do echo "== $s"; $PY $s.py > /dev/null; done
cp ../.work/foliage.webp $OUT/blad.webp
node pack.mjs
node plain_grass.mjs ../.. $OUT/vlakte.bin   # needs Chromium; cliff.py is run by hand, its source files are not in this repository
