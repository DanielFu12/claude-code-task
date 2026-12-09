#!/usr/bin/env bash
# 全片渲染：竖版（1080×1920）与横版（1920×1080）分别用原生画布渲染（ORIENT=h），各 4 进程并行分段 → 拼接 → 与混音合成
# → 竖版、横版两条成片（第二季第一期起不再出预览版；2026-12-06 起横版不再从竖版切块）
# ONLY=v / ONLY=h：只渲染其中一版
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p deliver
WORK=${WORK:-work}
N=$(python3 -c "import json;print(int(round(json.load(open('$WORK/timeline.json'))['total']*30)))")
P=${P:-4}; STEP=$(( (N + P - 1) / P ))
if [ -z "${SKIP_RENDER:-}" ]; then            # SKIP_RENDER=1：分段已渲染（或已用 src/patch_render.py 局部重渲染），只重新合成
rm -f $WORK/slow.log $WORK/loop.log
for O in ${ONLY:-v h}; do
  SUF=$([ "$O" = h ] && echo _h || echo "")
  for k in $(seq 0 $((P-1))); do
    ORIENT=$O SLOWLOG=$WORK/slow.log LOOPLOG=$WORK/loop.log python3 src/film.py $WORK chunk $((k*STEP)) $(((k+1)*STEP)) $WORK/seg$k$SUF.mp4 > $WORK/render$k$SUF.log 2>&1 &
  done
  wait
done
fi
NAME="一张支票换一句话_巴菲特与内布拉斯加家具城"
for O in ${ONLY:-v h}; do
  V=$([ "$O" = h ] && echo _h || echo "")
  printf "file '%s'\n" $(for k in $(seq 0 $((P-1))); do echo "$PWD/$WORK/seg$k$V.mp4"; done) > $WORK/list$V.txt
  ffmpeg -loglevel error -y -f concat -safe 0 -i $WORK/list$V.txt -i $WORK/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "$WORK/master$V.mp4"
done
# 成片：x264 CRF 17 + slow（画面不加颗粒、不降噪，字边锐利）
for O in ${ONLY:-v h}; do
  V=$([ "$O" = h ] && echo _h || echo ""); L=$([ "$O" = h ] && echo 横版 || echo 竖版)
  ffmpeg -loglevel error -y -i "$WORK/master$V.mp4" -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "deliver/${NAME}_$L.mp4"
  # 发送上限 400 MiB：超出时改用 CRF 18 重编码（肉眼几乎无差别）
  if [ $(stat -c %s "deliver/${NAME}_$L.mp4") -gt 419430400 ]; then
    ffmpeg -loglevel error -y -i "$WORK/master$V.mp4" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "deliver/${NAME}_$L.mp4"
  fi
  ls -la "deliver/${NAME}_$L.mp4"
done
[ -s $WORK/loop.log ] && { echo "素材不够、循环重放的镜头："; sort -u $WORK/loop.log; }
echo done; [ -s $WORK/slow.log ] && { echo "慢放镜头："; sort -u $WORK/slow.log; } || echo "无低于 0.62 倍的慢放镜头"
