#!/bin/sh
set -eu
cd ../..
work=$(mktemp -d)
export OTIS_SCRIPT="$work/legacy.py" LOOK="$work/otis.py"
git show ed946af2884c6c19209496e0a887f13752ab0034:research/otis/blender_otis.py > "$OTIS_SCRIPT"
git show 9deb5e4cf8096a8dc4df379ce87993bfd63345be:research/vormstudies/otis.py | sed '/^runpy.run_path.*clay.py/d' > "$LOOK"
blender --factory-startup -b -t 4 --python-exit-code 1 -P research/otis/compare13.py
