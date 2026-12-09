#!/usr/bin/env bash
# 横版成片（1920×1080，原生画布 ORIENT=h，逐镜头摆位）：3 进程并行分段渲染（每进程约 3.5 GB，4 进程会爆内存） → 拼接 → 套上原竖版成片的音轨（旁白 + 配乐，原样复制）
# 竖版保留 2026-11-10 的原片《东京下注_巴菲特与日本五大商社.mp4》不重做；横版与它共用旁白、配乐与时间线。
# SKIP_RENDER=1：分段已渲染，只重新合成
set -euo pipefail
cd "$(dirname "$0")"
WORK=${WORK:-work}
NAME="东京下注_巴菲特与日本五大商社"
N=$(python3 -c "import json;print(int(round(json.load(open('$WORK/timeline.json'))['total']*30)))")
P=${P:-3}; STEP=$(( (N + P - 1) / P ))
if [ -z "${SKIP_RENDER:-}" ]; then
  rm -f $WORK/slow.log $WORK/miss.log
  for k in $(seq 0 $((P-1))); do
    SLOWLOG=$PWD/$WORK/slow.log MISSLOG=$PWD/$WORK/miss.log ORIENT=h python3 src/film.py $WORK chunk $((k*STEP)) $(((k+1)*STEP)) $WORK/seg${k}_h.mp4 > $WORK/render${k}_h.log 2>&1 &
  done
  wait
fi
printf "file '%s'\n" $(for k in $(seq 0 $((P-1))); do echo "$PWD/$WORK/seg${k}_h.mp4"; done) > $WORK/list_h.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i $WORK/list_h.txt -c copy $WORK/video_h.mp4
# 成片：x264 CRF 17 + slow；音轨直接取原竖版成片（AAC 原样复制，横竖两版声音完全一致）
ffmpeg -loglevel error -y -i $WORK/video_h.mp4 -i "${NAME}.mp4" -map 0:v -map 1:a -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p \
  -c:a copy -shortest -movflags +faststart "${NAME}_横版.mp4"
ls -la "${NAME}_横版.mp4"
[ -s $WORK/miss.log ] && { echo "缺素材："; sort -u $WORK/miss.log; }
[ -s $WORK/slow.log ] && { echo "慢放镜头："; sort -u $WORK/slow.log; } || echo "无低于 0.62 倍的慢放镜头"
