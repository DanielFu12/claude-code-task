#!/bin/bash
# Mixkit 免许可费实拍：查许可页（Restricted 的不下），优先 1080p，下载后只留前 14 秒、统一 30fps。用法：get_mixkit.sh slug-ID
s=$1; id=${s##*-}; o=work/mx/$id.mp4; f=work/mx/c$id.mp4; [ -s $f ] && exit 0
mkdir -p work/mx/lic; h=work/mx/lic/$id.html; [ -s $h ] || curl -s -L -m 25 "https://mixkit.co/free-stock-video/$s/" > $h
if grep -q '"copyrightNotice":"Mixkit Restricted License"' $h; then echo "RESTRICTED $s"; exit 0; fi
grep -q videoFree $h || echo "UNVERIFIED $s"
if [ ! -s $o ]; then for q in 1080 720; do curl -sf -m 100 -o $o.part https://assets.mixkit.co/videos/$id/$id-$q.mp4 && { mv $o.part $o; break; }; done; fi
[ -s $o ] || { echo "FAIL $s"; exit 0; }
ffmpeg -v error -y -threads 2 -i $o -t 10 -an -vf fps=30 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p $f.tmp.mp4 && mv $f.tmp.mp4 $f && rm $o && echo "ok $(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 $f) $(($(stat -c%s $f)/1000000))MB $s"
