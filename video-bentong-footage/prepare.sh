#!/bin/sh
# Sediakan klip (wajah pelanggan dikaburkan) dan audio satu ayat. Guna: sh prepare.sh rakaman.mp4
set -e
ffmpeg -v error -y -f lavfi -i color=black:s=576x1024 -frames:v 1 -vf "format=gray,geq=lum='if(lte(hypot((X-360)/150,(Y-925)/140),1),255,0)',gblur=sigma=6,format=gbrp" assets/mask.png
ffmpeg -v error -y -ss 104.8 -t 11 -i "$1" -loop 1 -framerate 30 -i assets/mask.png -filter_complex "[0:v]fps=30,format=gbrp,split[a][b];[b]scale=36:64,scale=576:1024:flags=bilinear,gblur=sigma=8,format=gbrp[bl];[1:v]format=gbrp[m];[a][bl][m]maskedmerge,crop=510:906:33:80,scale=1080:1920:flags=lanczos,format=yuv420p" -an -r 30 -g 30 -c:v libx264 -crf 17 -t 11 assets/klip.mp4
ffmpeg -v error -y -ss 105.78 -t 2.1 -i "$1" -vn -af "afade=t=in:d=0.06,afade=t=out:st=2.0:d=0.1,loudnorm=I=-16:TP=-1.5" -ar 48000 assets/ayat.wav
