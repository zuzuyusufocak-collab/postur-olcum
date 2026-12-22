#!/bin/bash
# hepsi.sh <assets> <three> <kıyafet.png> <sesler> <iş klasörü> egzersiz... : 3 boyutlu kareler + birleştirme + mp4
A=$1; T=$2; K=$3; S=$4; I=$5; shift 5; cd "$(dirname "$0")"
bir() { set -e; W=$I/$1; rm -rf $W; mkdir -p $W/r/ozel; cp $K $W/r/ozel/kiyafet.png
  python3 uret.py $A $1 $W/k $S; node render.cjs $T $A/textures $W/k $W/r; rm -f $W/k/*.bin
  node birlestir2.cjs $W/k $W/r ../../fonts $W/f; python3 ses2.py $S $1 $W/k/plan.json $W/ses.wav; mkdir -p ../../egzersiz
  ffmpeg -v error -y -framerate 25 -i $W/f/%04d.jpg -i $W/ses.wav -c:v libx264 -crf 24 -preset medium -threads 2 -pix_fmt yuv420p -c:a aac -b:a 80k -shortest -movflags +faststart ../../egzersiz/$1.mp4; }
for e in "$@"; do ( bir $e 2>&1 | grep -v '^$' ) & [ $(jobs -r | wc -l) -ge 4 ] && wait -n; done; wait
