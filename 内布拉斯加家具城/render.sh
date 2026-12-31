#!/usr/bin/env bash
# 全片渲染：竖版（1080×1920）与横版（1920×1080）各自原生渲染 → 直接合成 deliver/ 里的两条成片（单条 ≤ 400 MiB）
# ONLY=v / h 只做一版；分 12 小段、4 进程并行，已渲染好的小段（seg*.ok）跳过，可断点续跑；FRESH=1 全部重渲；TWOPASS=1 直接按目标体积两遍编码（省磁盘）
# LOWDISK=1：K=24 分 6 组，每组 4 小段渲完就两遍编码成一段成片码流、删掉中间件，最后无损拼接（磁盘不足 2 GB 时用，可断点续跑）
set -euo pipefail
cd "$(dirname "$0")"; W=work; MIX=${MIX:-work/mix.wav};      # 混音只认 audio_mix.py 刚写出的 mix.wav（work/mix.wv 是上一版的留底，误用过一次）
 mkdir -p deliver $W/seg
N=$(python3 -c "import json;print(int(round(json.load(open('$W/timeline.json'))['total']*30)))"); K=${K:-12}; STEP=$(( (N + K - 1) / K )); NAME="一张支票换一个承诺_巴菲特与内布拉斯加家具城"
len() { ffprobe -v error -select_streams "$2" -show_entries stream=duration -of csv=p=0 "$1"; }
chk() { python3 -c "import sys; n,*t=map(float,sys.argv[1:]); print('时长', t); sys.exit(any(abs(x-n/30)>.6 for x in t))" $N "$(len "$1" v:0)" "$(len "$1" a:0)" || { echo "画面或音轨时长与时间线不符：$1"; exit 1; }; }
python3 -c "import sys; n,t=map(float,sys.argv[1:]); sys.exit(abs(t-n/30)>.6)" $N "$(len "$MIX" a:0)" || { echo "混音时长与时间线不符：$MIX"; exit 1; }
for O in ${ONLY:-v h}; do
  ORIENT=$O python3 -c "import sys,os; sys.path.insert(0,'src'); import film,kit; b=[s[2] for s in film.SH if s[2].startswith('i:') and kit.still(s[2][2:]) is None]; sys.exit('缺图：%s'%b if b else 0)"      # 渲染前两版都要确认图片齐全
  [ -n "${FRESH:-}" ] && rm -f work/seg/${O}_*.ok
  if [ -n "${LOWDISK:-}" ]; then
    L=$([ "$O" = h ] && echo 横版 || echo 竖版); OUT="deliver/${NAME}_$L.mp4"; VB=$(python3 -c "print(int(388000000*8/($N/30)/1000-192))"); : > $W/seg/gl_$O.txt
    for g in $(seq 0 $((K/4-1))); do
      G=$W/seg/${O}_g$g; echo "file '$PWD/$G.mp4'" >> $W/seg/gl_$O.txt; [ -f $G.ok ] && continue; : > $G.txt
      seq $((g*4)) $((g*4+3)) | xargs -P 4 -I{} bash -c 'O='$O'; k={}; f=work/seg/${O}_$(printf %02d $k); [ -f $f.ok ] || { ORIENT=$O python3 src/film.py work chunk $((k*'$STEP')) $(((k+1)*'$STEP')) $f.mp4 > $f.log 2>&1 && touch $f.ok; }'
      for k in $(seq $((g*4)) $((g*4+3))); do echo "file '$PWD/$W/seg/${O}_$(printf %02d $k).mp4'" >> $G.txt; done
      E="-c:v libx264 -b:v ${VB}k -preset medium -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -x264-params stitchable=1 -passlogfile $G"      # stitchable：各组参数头写成一样，拼接后任何播放器都能连续解码
      ffmpeg -loglevel error -y -f concat -safe 0 -i $G.txt $E -pass 1 -an -f mp4 /dev/null
      ffmpeg -loglevel error -y -f concat -safe 0 -i $G.txt $E -pass 2 -an $G.mp4
      for k in $(seq $((g*4)) $((g*4+3))); do rm -f $W/seg/${O}_$(printf %02d $k).mp4; done; rm -f $G-0.log $G-0.log.mbtree; touch $G.ok; df -h . | tail -1
    done
    ffmpeg -loglevel error -y -f concat -safe 0 -i $W/seg/gl_$O.txt -i $MIX -map 0:v -map 1:a -c:v copy -af aresample=192000,alimiter=limit=0.74:attack=2:release=60:level=disabled:latency=1,aresample=48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"; chk "$OUT"; ls -la "$OUT"; continue
  fi
  if [ -z "${SKIP_RENDER:-}" ]; then
    seq 0 $((K-1)) | xargs -P 4 -I{} bash -c 'O='$O'; k={}; f=work/seg/${O}_$(printf %02d $k); [ -f $f.ok ] || { ORIENT=$O python3 src/film.py work chunk $((k*'$STEP')) $(((k+1)*'$STEP')) $f.mp4 > $f.log 2>&1 && touch $f.ok; }'
  fi
  for k in $(seq 0 $((K-1))); do echo "file '$PWD/$W/seg/${O}_$(printf %02d $k).mp4'"; done > $W/seg/list_$O.txt
  L=$([ "$O" = h ] && echo 横版 || echo 竖版); OUT="deliver/${NAME}_$L.mp4"; IN="-f concat -safe 0 -i $W/seg/list_$O.txt -i $MIX -map 0:v -map 1:a -af aresample=192000,alimiter=limit=0.74:attack=2:release=60:level=disabled:latency=1,aresample=48000"
[ -n "${TWOPASS:-}" ] || ffmpeg -loglevel error -y $IN -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -maxrate 9M -bufsize 18M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
  if [ -n "${TWOPASS:-}" ] || [ $(stat -c %s "$OUT") -gt 415000000 ]; then       # 超出发送上限：按目标体积两遍编码
    VB=$(python3 -c "print(int(405000000*8/($N/30)/1000-192))")
    ffmpeg -loglevel error -y -f concat -safe 0 -i $W/seg/list_$O.txt -c:v libx264 -b:v ${VB}k -preset medium -pix_fmt yuv420p -pass 1 -passlogfile $W/seg/x264_$O -an -f mp4 /dev/null
    ffmpeg -loglevel error -y $IN -c:v libx264 -b:v ${VB}k -preset medium -pix_fmt yuv420p -pass 2 -passlogfile $W/seg/x264_$O -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
  fi
  chk "$OUT"; ls -la "$OUT"
done
