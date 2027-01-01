#!/bin/sh
# Renders the evidence in docs/voorproef from the built scene. PY must have assets/requirements.txt installed.
set -e
cd "$(dirname "$0")"; PY=${PY:-python3}; T=.work/stills; O=../docs/voorproef; mkdir -p $T $O
node test/shoot.mjs $T/reis 990x660 0 .3 .45 .6 1 1.45 1.66 1.84 2 &
node test/shoot.mjs $T/draai 990x660 1.92 2:-.6 2:.8:.1 1:-.9 1:.9:.1 cam=-16,20,40,-14,8,0,40,1 &
node test/shoot.mjs $T/staand 390x844 0 .5 1 1.62 2 &
PNG=1 node test/shoot.mjs $T/gelijk 1536x1024 "cam=0,100,128,0,0,0,35,1" & wait
$PY assets/compare.py $T/gelijk0.png $O; $PY assets/evidence.py $T $O
