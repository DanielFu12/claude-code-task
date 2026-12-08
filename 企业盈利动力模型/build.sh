#!/usr/bin/env bash
# 一键重建《企业盈利动力模型》
# 依赖: ffmpeg, python3 (numpy scipy opencv-python-headless pillow soundfile librosa pyloudnorm numba)
# 品牌角标取自仓库根目录 brand/（见 brand/BRAND.md）
#   ./build.sh            用 assets/vo 里已录好的旁白
#   ./build.sh --tts      重新合成旁白（需要豆包语音服务）
set -euo pipefail
cd "$(dirname "$0")"
ROOT=$(pwd); WORK="$ROOT/work"; mkdir -p "$WORK/vo" "$WORK/chunks" fonts
# 1) 字体（Google Fonts）
get(){ [ -f "fonts/$3.ttf" ] && return; url=$(curl -sSf "https://fonts.googleapis.com/css2?family=$1:wght@$2" | grep -o 'https://[^)]*\.ttf' | head -1); curl -sSfL -o "fonts/$3.ttf" "$url"; }
get Noto+Serif+SC 500 serif_med; get Noto+Serif+SC 900 serif_black
get Noto+Sans+SC 400 sans_reg; get Noto+Sans+SC 700 sans_bold; get Noto+Sans+SC 900 sans_black
get Cormorant+Garamond 600 corm; get Oswald 600 num; get JetBrains+Mono 500 mono
# 2) 旁白
if [ "${1:-}" = "--tts" ]; then
  python3 src/tts.py "$WORK" --force && python3 src/check_vo.py "$WORK"
else
  for j in assets/vo/*.json; do k=$(basename "$j" .json)
    cp "$j" "$WORK/vo/"; ffmpeg -loglevel error -y -i "assets/vo/$k.flac" "$WORK/vo/$k.wav"; done
fi
# 3) 时间线 + 混音
python3 src/timeline.py "$WORK"
python3 src/mix.py "$WORK"
# 4) 逐帧渲染（4 进程并行，每段 700 帧）
N=$(python3 -c "import json;print(int(json.load(open('$WORK/timeline.json'))['dur']*30)+1)")
seq 0 700 $((N-1)) | xargs -P4 -I{} sh -c 'python3 src/video.py chunk {} $(({}+700)) "'"$WORK"'/chunks/c$(printf %05d {}).mp4" > /dev/null'
ls "$WORK"/chunks/c*.mp4 | sort | sed "s/.*/file '&'/" > "$WORK/chunks/list.txt"
# 5) 合成：控制在 95MB 以内（GitHub 单文件 100MB 上限）
ffmpeg -loglevel error -y -f concat -safe 0 -i "$WORK/chunks/list.txt" -c copy "$WORK/video_hq.mp4"
DUR=$(python3 -c "import json;print(json.load(open('$WORK/timeline.json'))['dur'])")
VB=$(python3 -c "print(int((93*8*1024*1024/$DUR - 192000)/1000))")
ffmpeg -loglevel error -y -i "$WORK/video_hq.mp4" -c:v libx264 -preset slow -b:v ${VB}k -pass 1 -an -f null /dev/null
ffmpeg -loglevel error -y -i "$WORK/video_hq.mp4" -i "$WORK/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -b:v ${VB}k -pass 2 \
  -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$ROOT/企业盈利动力模型.mp4"
rm -f ffmpeg2pass-0.log*
echo "done -> $ROOT/企业盈利动力模型.mp4"
