#!/bin/sh
# Guna: sh scripts/sheet.sh "masa,masa" hasil.png
cd "$(dirname "$0")/.." && D=../../output/bentong-langkah-pertama-v1/pratonton && rm -rf $D && node scripts/render.mjs stills "$1" && ffmpeg -y -loglevel error -pattern_type glob -i "$D/*.png" -vf scale=360:640,tile=7x2:padding=6 -frames:v 1 "$2"
