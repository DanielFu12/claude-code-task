#!/usr/bin/env bash
# 横版（1920×1080 · 30fps）：与竖版共用旁白、配乐、混音和时间线，按 16:9 重新构图，只重新渲染画面。
# 先跑过 ./build.sh（生成 work/ 里的 timeline、hits.json、mix.wav），再跑本脚本。
set -euo pipefail
cd "$(dirname "$0")"; WORK=work
[ -f $WORK/mix.wav ] && [ -f $WORK/hits.json ] || { echo "先运行 ./build.sh"; exit 1; }
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
NF=$(python3 src/video_h.py $WORK nf); P=12; STEP=$(( (NF + P - 1) / P ))
# 分 12 块、4 进程并行渲染
seq 0 $((P-1)) | xargs -P 4 -I{} sh -c "python3 src/video_h.py $WORK chunk \$(({}*$STEP)) \$((({}+1)*$STEP)) $WORK/hseg{}.mp4 > $WORK/hseg{}.log 2>&1"
for k in $(seq 0 $((P-1))); do echo "file 'hseg$k.mp4'"; done > $WORK/hlist.txt
ffmpeg -v error -y -f concat -safe 0 -i $WORK/hlist.txt -i $WORK/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 \
  -shortest $WORK/hmaster_crf20.mp4
# 片尾同竖版：最后一句金句完整显示时（hits.json 的 logo 前 0.55 秒）接 brand/outro.py；两遍编码，控制在 95MB 内
T0=$(python3 -c "import json;print(json.load(open('$WORK/hits.json'))['logo'] - 0.55)")
KBPS=$(python3 -c "print(int(93 * 8192 / ($T0 + 12)) - 200)")
python3 ../brand/outro.py apply $WORK/hmaster_crf20.mp4 $T0 "为什么它的原料和资金比别人便宜_横版.mp4" --audio $WORK/mix.wav --kbps $KBPS
echo "done -> 为什么它的原料和资金比别人便宜_横版.mp4"
