#!/bin/bash
# Açılış filmi: Higgsfield A klibi (kavrum) + cezve ve Eminönü kareleri üzerinde kamera hareketi.
# Kaydırmayla sarılacağı için 6 karede bir anahtar kare.
set -e
cd "$(dirname "$0")"
H=higgsfield; O=../site/film; T=$(mktemp -d)
FPS=24
# A: 1924x1076 -> 1920x1080
ffmpeg -v error -y -i $H/klip-a-kavrum.mp4 -an -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=$FPS,format=yuv420p" -c:v libx264 -crf 14 -preset fast $T/a.mp4
# B: cezve, 4 sn, 1.00 -> 1.12 yavaş yaklaşma
NB=$((4*FPS))
ffmpeg -v error -y -loop 1 -i $H/kare-cezve.png -vf "scale=3840:2160:flags=lanczos,zoompan=z='1+0.12*(1-cos(PI*on/($NB-1)))/2':x='(iw-iw/zoom)*0.5':y='(ih-ih/zoom)*0.42':d=$NB:s=1920x1080:fps=$FPS,format=yuv420p" -frames:v $NB -c:v libx264 -crf 14 -preset fast $T/b.mp4
# C: Eminönü, fincandan geri çekilme 4.2 sn + 2 sn bekleme
NZ=$((42*FPS/10)); NC=$((62*FPS/10))
ffmpeg -v error -y -loop 1 -i $H/kare-eminonu.png -vf "scale=3840:2160:flags=lanczos,zoompan=z='1+0.55*(1-(1-cos(PI*min(on/($NZ-1),1)))/2)':x='(iw-iw/zoom)*0.86':y='(ih-ih/zoom)*0.78':d=$NC:s=1920x1080:fps=$FPS,format=yuv420p" -frames:v $NC -c:v libx264 -crf 14 -preset fast $T/c.mp4
LA=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $T/a.mp4)
OFF1=$(python3 -c "print(round($LA-1,3))"); OFF2=$(python3 -c "print(round($LA-1+4-1,3))")
ffmpeg -v error -y -i $T/a.mp4 -i $T/b.mp4 -i $T/c.mp4 -filter_complex \
 "[0][1]xfade=transition=fade:duration=1:offset=$OFF1[ab];[ab][2]xfade=transition=fade:duration=1:offset=$OFF2,format=yuv420p[v]" \
 -map "[v]" -c:v libx264 -crf 12 -preset slow $T/full.mp4
for W in 1920 1280; do
  HH=$((W*9/16))
  ffmpeg -v error -y -i $T/full.mp4 -vf "scale=$W:$HH:flags=lanczos" -c:v libx264 -preset slow -crf $([ $W = 1920 ] && echo 23 || echo 24) \
    -g 6 -keyint_min 6 -sc_threshold 0 -bf 0 -pix_fmt yuv420p -movflags +faststart -an $O/acilis-$W.mp4
done
ffmpeg -v error -y -i $T/full.mp4 -frames:v 1 -vf scale=1920:-1 -q:v 3 $O/acilis-poster.jpg
ffmpeg -v error -y -sseof -0.1 -i $T/full.mp4 -frames:v 1 -vf scale=1920:-1 -q:v 3 $O/acilis-son.jpg
echo "A=$LA OFF1=$OFF1 OFF2=$OFF2"
ffprobe -v error -show_entries format=duration -of csv=p=0 $O/acilis-1920.mp4
rm -rf $T
