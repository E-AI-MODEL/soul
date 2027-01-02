#!/bin/bash
set -euo pipefail
mkdir -p work
python plumage.py
for pass in block bake low; do
  blender -b -t 6 --python-exit-code 1 -P model.py -- --"$pass" >work/"$pass".log 2>&1 || { tail -30 work/"$pass".log; exit 1; }
done
python pack.py
blender -b work/master.blend -t 4 --python-exit-code 1 -P portable.py >work/portable.log 2>&1 || { tail -30 work/portable.log; exit 1; }
node validate.mjs
python browser.py
blender -b Uliya.blend -t 4 --python-exit-code 1 -P check_blend.py >work/check.log 2>&1 || { tail -30 work/check.log; exit 1; }
