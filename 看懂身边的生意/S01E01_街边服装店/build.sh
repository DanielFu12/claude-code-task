#!/usr/bin/env bash
# S01E01《街边服装店，为什么这么难开？》一键重建：素材 → 旁白 → 渲染 → 混音 → 机检。
# 在「看懂身边的生意/」目录下运行：bash S01E01_街边服装店/build.sh
# 旁白已合成时跳过 TTS（work/voice.wav 存在），要重合成先删 work/voice.*。密钥只走代理注入，脚本里没有任何密钥。
set -euo pipefail
cd "$(dirname "$0")/.."
EP=S01E01_街边服装店
for f in cm0 cm1_2160 cm2 cm5; do
  [ -f $EP/work/src_dl/$f.webm ] || [ -n "$(ls $EP/assets/clips/*.mp4 2>/dev/null)" ] || { echo "缺原片 $f.webm：按 media.json 的 url 从维基共享资源下载到 $EP/work/src_dl/"; exit 1; }
done
python3 kit/media.py $EP prepare
python3 kit/media.py $EP list
[ -f $EP/work/voice.wav ] || python3 kit/voice.py $EP synth
python3 kit/voice.py $EP check
rm -rf $EP/work/segs $EP/work/audit
python3 kit/render.py $EP chunks ${JOBS:-4}
python3 kit/mix.py $EP
python3 kit/audit.py $EP
