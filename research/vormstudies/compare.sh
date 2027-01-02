#!/usr/bin/env bash
set -eu
d=$(mktemp -d)
export XDG_CACHE_HOME="$d"
pair() {
    convert '(' "../../references/$1-reference.jpg" -crop "$3" +repage -resize 440x414 -gravity center -background '#f4dfca' -extent 442x424 ')' '(' "$2.png" -resize 424x424 ')' +append "$d/$2.png"
}
pair lio Lio 348x392+103+45
pair uliya Uliya 304x430+22+12
pair otis Otis 247x315+113+18
convert "$d/Lio.png" "$d/Uliya.png" "$d/Otis.png" -append -quality 94 vergelijking.jpg
