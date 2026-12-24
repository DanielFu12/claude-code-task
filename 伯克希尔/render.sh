#!/usr/bin/env bash
# 全片渲染：竖版（1080×1920）与横版（1920×1080）各自原生渲染 → 直接合成 deliver/ 里的两条成片（单条 ≤ 400 MiB）
# ONLY=v / h 只做一版；分 24 小段、4 进程并行，已渲染好的小段（seg*.ok）跳过，可断点续跑；FRESH=1 全部重渲；TWOPASS=1 直接按目标体积两遍编码（省磁盘）
set -euo pipefail
cd "$(dirname "$0")"; W=work; mkdir -p deliver $W/seg
N=$(python3 -c "import json;print(int(round(json.load(open('$W/timeline.json'))['total']*30)))"); K=24; STEP=$(( (N + K - 1) / K )); NAME="八分之一美元_巴菲特芒格与伯克希尔"
for O in ${ONLY:-v h}; do                                  # 磁盘紧时先 ONLY=v，发出后清掉 work/seg/v_* 再 ONLY=h
  [ -n "${FRESH:-}" ] && rm -f work/seg/${O}_*.ok
  if [ -z "${SKIP_RENDER:-}" ]; then
    seq 0 $((K-1)) | xargs -P 4 -I{} bash -c 'O='$O'; k={}; f=work/seg/${O}_$(printf %02d $k); [ -f $f.ok ] || { ORIENT=$O python3 src/film.py work chunk $((k*'$STEP')) $(((k+1)*'$STEP')) $f.mp4 > $f.log 2>&1 && touch $f.ok; }'
  fi
  for k in $(seq 0 $((K-1))); do echo "file '$PWD/$W/seg/${O}_$(printf %02d $k).mp4'"; done > $W/seg/list_$O.txt
  L=$([ "$O" = h ] && echo 横版 || echo 竖版); OUT="deliver/${NAME}_$L.mp4"; IN="-f concat -safe 0 -i $W/seg/list_$O.txt -i $W/mix.wav -map 0:v -map 1:a -af aresample=192000,alimiter=limit=0.74:attack=2:release=60:level=disabled:latency=1,aresample=48000"
[ -n "${TWOPASS:-}" ] || ffmpeg -loglevel error -y $IN -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -maxrate 9M -bufsize 18M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
  if [ -n "${TWOPASS:-}" ] || [ $(stat -c %s "$OUT") -gt 415000000 ]; then       # 超出发送上限：按目标体积两遍编码
    VB=$(python3 -c "print(int(405000000*8/($N/30)/1000-192))")
    ffmpeg -loglevel error -y -f concat -safe 0 -i $W/seg/list_$O.txt -c:v libx264 -b:v ${VB}k -preset medium -pix_fmt yuv420p -pass 1 -passlogfile $W/seg/x264_$O -an -f mp4 /dev/null
    ffmpeg -loglevel error -y $IN -c:v libx264 -b:v ${VB}k -preset medium -pix_fmt yuv420p -pass 2 -passlogfile $W/seg/x264_$O -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
  fi
  ls -la "$OUT"
done
