#!/usr/bin/env bash
# 一键重建《人为什么会感到不开心》视频
# 依赖: ffmpeg, python3 (numpy opencv-python-headless pillow soundfile librosa)
# 品牌角标取自仓库根目录 brand/（见 brand/BRAND.md）
set -euo pipefail
cd "$(dirname "$0")"
ROOT=$(pwd); WORK="$ROOT/work"; mkdir -p "$WORK" fonts
# 1) 字体（Google Fonts: Noto Serif SC / Noto Sans SC / Cormorant Garamond / Orbitron / JetBrains Mono）
get(){ [ -f "fonts/$3.ttf" ] && return; url=$(curl -sSf "https://fonts.googleapis.com/css2?family=$1:wght@$2" | grep -o 'https://[^)]*\.ttf' | head -1); curl -sSfL -o "fonts/$3.ttf" "$url"; }
get Noto+Serif+SC 300 serif_light; get Noto+Serif+SC 500 serif_med; get Noto+Serif+SC 900 serif_black
get Noto+Sans+SC 300 sans_light; get Noto+Sans+SC 500 sans_med; get Noto+Sans+SC 900 sans_black
get Cormorant+Garamond 500 corm; get Orbitron 700 orb; get JetBrains+Mono 400 mono
# 2) 背景音乐：取自参考视频，按节拍无缝拼接到 180 秒
ffmpeg -loglevel error -y -i "../opus5.5涌现.mp4" -vn -ac 2 -ar 44100 "$WORK/bgm.wav"
python3 - "$WORK" <<'PY'
import sys, numpy as np, librosa
y, sr = librosa.load(sys.argv[1] + '/bgm.wav', sr=22050)
_, b = librosa.beat.beat_track(y=y, sr=sr, hop_length=512)
np.save(sys.argv[1] + '/beats.npy', librosa.frames_to_time(b, sr=sr, hop_length=512))
PY
python3 src/audio.py "$WORK"
# 3) 逐帧渲染（4 进程并行）：正片到 175 秒（结语四句全部显示）为止，之后交给共用片尾
for k in 0 1 2 3; do python3 src/video.py chunk $((k*1313)) $(( (k+1)*1313 < 5250 ? (k+1)*1313 : 5250 )) "$WORK/seg$k.mp4" & done; wait
printf "file '%s'\n" "$WORK"/seg{0,1,2,3}.mp4 > "$WORK/list.txt"
ffmpeg -loglevel error -y -f concat -safe 0 -i "$WORK/list.txt" -c copy "$WORK/master.mp4"
# 4) 片尾换成 brand/outro.py 的电影级品牌片尾（画面元素汇聚成 logo → 金字重拍 + 流光 → 金线引出关注语 → 淡出，12 秒，配乐 brand/outro_sting.wav）
python3 ../brand/outro.py apply "$WORK/master.mp4" 175.0 "$ROOT/人为什么会感到不开心.mp4" --audio "$WORK/bgm180.wav" --crf 18 --abitrate 192k
echo "done -> $ROOT/人为什么会感到不开心.mp4"
