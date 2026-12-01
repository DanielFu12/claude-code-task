#!/usr/bin/env bash
# 一键重建《守住所有人的必经之路｜渠道与关键节点》竖屏短视频（《企业的护城河》第 10 期 · 1080×1920 · 30fps）
# 依赖：ffmpeg、fluidsynth + FluidR3_GM、python3（numpy opencv-python-headless pillow soundfile scipy pretty_midi pyloudnorm fonttools parselmouth）
# 旁白：豆包 Seed-TTS 3.0（voice.cn-beijing.volces.com，X-Api-Key 由环境代理注入）；品牌角标取自仓库根目录 brand/
set -euo pipefail
cd "$(dirname "$0")"; WORK=work; mkdir -p $WORK
python3 src/get_fonts.py
# Wikimedia Commons 图片：从文件页取作者 / 许可，按页面列出的标准缩略图尺寸下载（原图常被限流；有缓存）
tr '\n' '\0' < src/media_list.txt | xargs -0 python3 src/fetch_embedded.py
LCAP=4 WIN=25 CAP=2.5 python3 src/tts_single.py $WORK 6   # 整篇一次合成（无接缝），一条一条合成、达标即停（最多 6 条）；时间戳不完整用 DTW 补，不重合成；残余漂移逐句 ≤2 半音修正；出干声试听 work/旁白试听.mp3（有缓存）
python3 src/voice_qc_single.py $WORK   # 旁白一致性验收：60 秒窗音高、斜率、响度、谐噪比
python3 src/tts.py usage || true   # 本期 TTS 实际消耗（work/tts_usage.tsv）
python3 src/timeline.py $WORK
python3 ../视频脚本/export_script.py . 10 "守住所有人的必经之路｜渠道与关键节点"   # 定稿脚本单独存档：视频脚本/10_*.md
python3 src/music.py $WORK
python3 src/mix.py $WORK
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
NF=$(python3 src/video.py $WORK nf); P=4; STEP=$(( (NF + P - 1) / P ))
for k in $(seq 0 $((P-1))); do python3 src/video.py $WORK chunk $((k*STEP)) $(((k+1)*STEP)) $WORK/seg$k.mp4 > $WORK/seg$k.log 2>&1 & done; wait
printf "file '%s'\n" seg0.mp4 seg1.mp4 seg2.mp4 seg3.mp4 > $WORK/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $WORK/list.txt -i $WORK/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 \
  -shortest $WORK/master_crf20.mp4
# 片尾：从最后一句金句完整显示时（hits.json 的 logo 前 0.55 秒）起，换成 brand/outro.py 的电影级品牌片尾（12 秒，配乐 brand/outro_sting.wav），
# 并在同一步两遍编码出成片（仓库 LFS 额度已满，按普通文件入库，控制在 95MB 内）；只出成片，不出预览版
T0=$(python3 -c "import json;print(json.load(open('$WORK/hits.json'))['logo'] - 0.55)")
KBPS=$(python3 -c "print(int(93 * 8192 / ($T0 + 12)) - 200)")
python3 ../brand/outro.py apply $WORK/master_crf20.mp4 $T0 "守住所有人的必经之路.mp4" --audio $WORK/mix.wav --kbps $KBPS
echo "done -> 守住所有人的必经之路.mp4"
