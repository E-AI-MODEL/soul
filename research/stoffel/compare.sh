#!/usr/bin/env bash
# Display only. The original source pixels and camera renders remain separate.
set -eu
d=$(mktemp -d)
export XDG_CACHE_HOME="$d"
font=DejaVu-Sans-Bold
row() {
 local n=$1 box=$2
 git show "67f3a6b938f44e47b80239ce968af53c679b7ae5:research/stoffel/$n.png" > "$d/old.png"
 convert '(' ../../references/stoffel-reference.jpg -crop "$box" +repage -resize 478x416 -gravity center -background '#f6e5d5' -extent 484x428 ')' \
 '(' "$d/old.png" -resize 428x428 -gravity center -background '#f6e5d5' -extent 484x428 ')' \
 '(' "$n.png" -resize 428x428 -gravity center -background '#f6e5d5' -extent 484x428 ')' +append "$d/$n.png"
}
row voor 316x356+101+92
row zij 574x355+536+92
row achter 270x315+87+490
row boven 268x338+453+459
row onder 267x338+820+459
convert -size 1452x68 xc:'#40261b' -font "$font" -pointsize 23 -fill '#fff8ec' -annotate +135+43 'Ontwerpplaat' -annotate +626+43 'Eerste versie' -annotate +1112+43 'Nu in Blender' "$d/voor.png" "$d/zij.png" "$d/achter.png" "$d/boven.png" "$d/onder.png" -append -quality 94 vergelijking.jpg
# Match the visible width of the head. All crops have uniform scale in x and y.
convert '(' ../../references/stoffel-reference.jpg -crop 205x180+157+96 +repage -resize 410x360 ')' '(' voor.png -crop 410x360+195+80 +repage ')' +append ogen-naast-bron.png
