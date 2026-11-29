#!/usr/bin/env bash
# 横版（1920×1080 · 30fps）：与竖版共用旁白、配乐、混音和时间线，只重新渲染画面。
# 先跑过 ./build.sh（生成 work/ 里的 timeline、hits.json、mix.wav），再跑本脚本。
set -euo pipefail
cd "$(dirname "$0")"; WORK=work
[ -f $WORK/mix.wav ] && [ -f $WORK/hits.json ] || { echo "先运行 ./build.sh"; exit 1; }
[ -f media/clips/abc_fork.mp4 ] || src/fetch_clips.sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
NF=$(python3 src/video_h.py $WORK nf); P=4; STEP=$(( (NF + P - 1) / P ))
for k in $(seq 0 $((P-1))); do python3 src/video_h.py $WORK chunk $((k*STEP)) $(((k+1)*STEP)) $WORK/hseg$k.mp4 > $WORK/hseg$k.log 2>&1 & done; wait
printf "file '%s'\n" hseg0.mp4 hseg1.mp4 hseg2.mp4 hseg3.mp4 > $WORK/hlist.txt
ffmpeg -v error -y -f concat -safe 0 -i $WORK/hlist.txt -i $WORK/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 \
  -shortest $WORK/hmaster_crf20.mp4
# 片尾：从最后一句金句完整显示时（hits.json 的 logo 前 0.55 秒）起，换成 brand/outro.py 的电影级品牌片尾（12 秒，配乐 brand/outro_sting.wav），
# 并在同一步两遍编码出成片（仓库 LFS 额度已满，按普通文件入库，须小于 100MB）；只出成片，不出预览版
T0=$(python3 -c "import json;print(json.load(open('$WORK/hits.json'))['logo'] - 0.55)")
python3 ../brand/outro.py apply $WORK/hmaster_crf20.mp4 $T0 "便宜不等于护城河_横版.mp4" --audio $WORK/mix.wav --kbps 1850
echo "done -> 便宜不等于护城河_横版.mp4"
