#!/usr/bin/env bash
# 一键重建《致敬 · 沃伦·巴菲特》（约 103 秒，30fps）：横版 1920×1080 + 竖版 1080×1920
# 依赖：ffmpeg、fluidsynth、fluid-soundfont-gm，python3（numpy opencv-python-headless pillow scipy soundfile pretty_midi）
# 品牌角标取自仓库根目录 brand/（见 brand/BRAND.md）
set -euo pipefail
cd "$(dirname "$0")"
WORK=work; mkdir -p "$WORK/sf" fonts photos

# 1) 字体（Google Fonts：思源宋体 / 思源黑体 / Cormorant Garamond）
get(){ [ -f "fonts/$2.ttf" ] && return; url=$(curl -sSf "https://fonts.googleapis.com/css2?family=$1" | grep -o 'https://[^)]*\.ttf' | head -1); curl -sSfL -o "fonts/$2.ttf" "$url"; }
get "Noto+Serif+SC:wght@400" serif_reg; get "Noto+Serif+SC:wght@600" serif_semi; get "Noto+Serif+SC:wght@900" serif_black
get "Noto+Sans+SC:wght@300" sans_light; get "Cormorant+Garamond:wght@500" corm
get "Cormorant+Garamond:ital,wght@1,500" corm_it; get "Cormorant+Garamond:wght@600" corm_semi

# 2) 照片（版权归原作者，不入库；按 src/photos.json 下载）
python3 src/fetch_photos.py

# 3) 原创配乐：YDP 三角钢琴音色（FreePats，CC-BY 3.0）+ FluidR3 GM 弦乐
SF=$WORK/sf/YDP-GrandPiano-SF2-20160804/YDP-GrandPiano-20160804.sf2
if [ ! -f "$SF" ]; then
  curl -sSL -o $WORK/sf/ydp.tar.bz2 https://freepats.zenvoid.org/Piano/YDP-GrandPiano/YDP-GrandPiano-SF2-20160804.tar.bz2
  tar xjf $WORK/sf/ydp.tar.bz2 -C $WORK/sf
fi
python3 src/music.py "$WORK" "$SF" /usr/share/sounds/sf2/FluidR3_GM.sf2
ffmpeg -loglevel error -y -i "$WORK/music_raw.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 "$WORK/music.wav"

# 4) 逐帧渲染（4 进程并行）+ 合成配乐：先横版，再竖版
N=$(python3 -c "import sys; sys.path.insert(0,'src'); from timeline import *; print(round(DURATION*FPS))")
S=$(( (N + 3) / 4 ))
for O in h v; do
  for k in 0 1 2 3; do ORIENT=$O python3 src/video.py chunk $((k*S)) $(((k+1)*S)) "$WORK/${O}_seg$k.mp4" & done; wait
  printf "file '%s'\n" ${O}_seg0.mp4 ${O}_seg1.mp4 ${O}_seg2.mp4 ${O}_seg3.mp4 > "$WORK/${O}_list.txt"
  OUT="致敬沃伦·巴菲特.mp4"; [ $O = v ] && OUT="致敬沃伦·巴菲特_竖版.mp4"
  ffmpeg -loglevel error -y -f concat -safe 0 -i "$WORK/${O}_list.txt" -i "$WORK/music.wav" \
    -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
  echo "done -> $(pwd)/$OUT"
done
