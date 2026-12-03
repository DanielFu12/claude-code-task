#!/usr/bin/env bash
# 一键重建《巴菲特最后的礼物》：竖版 1080×1920（视频号），约 143 秒；ORIENTS="h v" 可同时出横版
# 依赖：ffmpeg、fluidsynth、fluid-soundfont-gm；python3（numpy opencv-python-headless pillow scipy soundfile pretty_midi）
# 部分字体与钢琴音色复用 ../巴菲特致敬视频（先在那里跑过一次 build.sh）；本片新增字体自动下载
set -euo pipefail
cd "$(dirname "$0")"
WORK=work; mkdir -p $WORK fonts
cp -n ../巴菲特致敬视频/fonts/*.ttf fonts/ 2>/dev/null || true
# 本片新增字体（Google Fonts）：Source Serif 4 等高数字与英文、思源宋体 Bold、思源黑体 Medium / Bold
get(){ [ -f "fonts/$2.ttf" ] && return; url=$(curl -sSf "https://fonts.googleapis.com/css2?family=$1" | grep -o 'https://[^)]*\.ttf' | head -1); curl -sSfL -o "fonts/$2.ttf" "$url"; }
get "Source+Serif+4:wght@600" num; get "Source+Serif+4:wght@700" num_bold; get "Source+Serif+4:wght@500" en
get "Source+Serif+4:ital,wght@1,500" num_it; get "Noto+Serif+SC:wght@700" serif_bold
get "Noto+Sans+SC:wght@500" sans_med; get "Noto+Sans+SC:wght@700" sans_bold
python3 src/fetch_assets.py                                  # 照片、原声片段、真实影像
SF=../巴菲特致敬视频/work/sf/YDP-GrandPiano-SF2-20160804/YDP-GrandPiano-20160804.sf2
python3 src/music.py $WORK $SF /usr/share/sounds/sf2/FluidR3_GM.sf2   # 配乐 + 原声混音
ffmpeg -loglevel error -y -i $WORK/mix_raw.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.79:attack=5:release=60:level=disabled" -ar 48000 $WORK/mix.wav
N=$(python3 -c "import sys; sys.path.insert(0,'src'); from timeline import *; print(round(DURATION*FPS))")
S=$(( (N + 3) / 4 ))
for O in ${ORIENTS:-v}; do   # 默认只出竖版；需要横版时：ORIENTS="h v" ./build.sh
  for k in 0 1 2 3; do ORIENT=$O python3 src/video.py chunk $((k*S)) $(((k+1)*S)) "$WORK/${O}_seg$k.mp4" & done; wait
  printf "file '%s'\n" ${O}_seg0.mp4 ${O}_seg1.mp4 ${O}_seg2.mp4 ${O}_seg3.mp4 > "$WORK/${O}_list.txt"
  OUT="巴菲特最后的礼物.mp4"; [ $O = v ] && OUT="巴菲特最后的礼物_竖版.mp4"
  ffmpeg -loglevel error -y -f concat -safe 0 -i "$WORK/${O}_list.txt" -i "$WORK/mix.wav" \
    -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
  echo "done -> $(pwd)/$OUT"
done
