#!/bin/sh
# Renders the evidence in docs/ingang from the built scene and the built site. PY must have assets/requirements.txt installed.
# Parts: entrance places compare screens (default: all, one after another).
set -e
cd "$(dirname "$0")"; PY=${PY:-python3}; T=.work/stills; O=../docs/ingang; mkdir -p $T $O
for part in ${*:-entrance places compare screens}; do case $part in
entrance)
  node test/shoot.mjs $T/breed 990x660 in=.8 in=2.2 in=3.4 in=4.5 in=5.4 in=6.2 in=6.8 in=7.4 in=9.2 &
  LOW=1 node test/shoot.mjs $T/staand 390x844 in=.8 in=3.4 in=4.5 in=5.8 in=6.8 in=9.2 & wait ;;
places)
  node test/shoot.mjs $T/plek 990x660 plek=tualu plek=kamp plek=spar plek=borealis plek=sculptor plek=grus &
  node test/shoot.mjs $T/meer 990x660 plek=berg-en-dal plek=telios plek=runevaar plek=moeras plek=eloria plek=koningsboom & 
  node test/shoot.mjs $T/kaart 768x512 kaart=0 kaart=.3 kaart=.45 kaart=.6 & wait ;;
compare) PNG=1 node test/shoot.mjs $T/gelijk 1536x1024 "cam=0,100,128,0,0,0,35"; $PY assets/compare.py $T/gelijk0.png $O ;;
screens) node test/screens.mjs $T phone kamp wereld otis boek tualu; node test/screens.mjs $T desktop kamp wereld spar boek ;;
esac; done
$PY assets/evidence.py $T $O
