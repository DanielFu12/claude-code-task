#!/usr/bin/env bash
# 一键重建《社会地位象征型护城河》视频（无配音：原创配乐 + 动态视觉 + 关键文字 + 数据可视化）
# 依赖: ffmpeg, python3 (numpy scipy opencv-python-headless pillow soundfile)
# 品牌角标取自仓库根目录 brand/（见 brand/BRAND.md）
set -euo pipefail
cd "$(dirname "$0")"
ROOT=$(pwd); WORK="$ROOT/work"; mkdir -p "$WORK" fonts
OUT="$ROOT/社会地位象征型护城河.mp4"
# 1) 字体（Google Fonts）
get(){ [ -f "fonts/$3.ttf" ] && return; url=$(curl -sSf "https://fonts.googleapis.com/css2?family=$1:wght@$2" | grep -o 'https://[^)]*\.ttf' | head -1); curl -sSfL -o "fonts/$3.ttf" "$url"; }
get Noto+Serif+SC 300 serif_light; get Noto+Serif+SC 500 serif_med; get Noto+Serif+SC 900 serif_black
get Noto+Sans+SC 300 sans_light; get Noto+Sans+SC 500 sans_med; get Noto+Sans+SC 900 sans_black
get Cormorant+Garamond 500 corm; get Orbitron 700 orb; get JetBrains+Mono 400 mono; get Bebas+Neue 400 bebas
# 2) 原创配乐（程序化合成，120 BPM，与画面逐小节对齐）
(cd src && python3 music.py "$WORK/bgm.wav")
# 3) 逐帧渲染（4 进程并行）：正片到 362.5 秒（五句话全部显示）为止，之后交给共用片尾
N=10875; K=4; S=$(( (N + K - 1) / K ))
for k in $(seq 0 $((K-1))); do (cd src && python3 video.py chunk $((k*S)) $(( (k+1)*S < N ? (k+1)*S : N )) "$WORK/seg$k.mp4") & done; wait
for k in $(seq 0 $((K-1))); do echo "file '$WORK/seg$k.mp4'"; done > "$WORK/list.txt"
ffmpeg -loglevel error -y -f concat -safe 0 -i "$WORK/list.txt" -c copy "$WORK/master.mp4"
# 4) 片尾换成 brand/outro.py 的电影级品牌片尾（画面元素汇聚成 logo → 金字重拍 + 流光 → 金线引出关注语 → 淡出，12 秒，配乐 brand/outro_sting.wav），
#    同一步两遍编码出成片（仓库 LFS 额度已满，按普通文件入库，须小于 100MB：约 1.77 Mbps）
python3 ../brand/outro.py apply "$WORK/master.mp4" 362.5 "$OUT" --audio "$WORK/bgm.wav" --kbps 1770 --abitrate 192k
echo "done -> $OUT"
