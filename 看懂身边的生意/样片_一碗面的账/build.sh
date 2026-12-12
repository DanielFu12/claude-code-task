#!/usr/bin/env bash
# 样片《一碗面的账》一键重建：素材 → 旁白 → 渲染 → 混音 → 机检。在「看懂身边的生意/」目录下运行：bash 样片_一碗面的账/build.sh
# 旁白已合成时跳过 TTS（work/voice.wav 存在），要重合成先删 work/voice.*。密钥只走代理注入，脚本里没有任何密钥。
set -euo pipefail
cd "$(dirname "$0")/.."
EP=样片_一碗面的账
[ -f $EP/work/src_dl/coldnoodle.webm ] || { echo "缺原片：从 Commons 下载 Making_hot_and_sour_cold_noodles_(20240709).webm 的 1080p 转码版到 $EP/work/src_dl/coldnoodle.webm（见 $EP/media.json url）"; exit 1; }
python3 kit/media.py $EP prepare
python3 kit/media.py $EP list
[ -f $EP/work/voice.wav ] || python3 kit/voice.py $EP synth
python3 kit/voice.py $EP check
rm -rf $EP/work/segs $EP/work/audit
python3 kit/render.py $EP chunks 4
python3 kit/mix.py $EP
python3 kit/audit.py $EP
