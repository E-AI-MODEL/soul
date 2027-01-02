#!/bin/bash
set -euo pipefail
mkdir -p work
rev=$(python -c 'import json;print(json.load(open("targets.json"))["baseline"])')
if ! git cat-file -e "$rev^{commit}" 2>/dev/null; then
  git fetch --depth=1 origin "$rev"
fi
git show "$rev:research/vormstudies/Uliya.blend" >work/start.blend
blender -b work/start.blend -t 4 --python-exit-code 1 -P studio.py -- --baseline >work/old.log 2>&1 || { tail -30 work/old.log; exit 1; }
