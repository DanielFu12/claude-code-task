#!/usr/bin/env bash
# S01E02《一件优衣库T恤，你的钱被谁赚走了？》一键重建：素材 → 旁白 → 渲染 → 混音 → 机检。
# 在「看懂身边的生意/」目录下运行：bash S01E02_优衣库T恤/build.sh
# 素材片段已入库（assets/clips/），缺哪段才需要按 media.json 的 url 下载原图 / 原片到 work/src_dl/ 再 prepare。
# 旁白已合成时跳过 TTS（work/voice.wav 存在），要重合成先删 work/voice.*。密钥只走代理注入，脚本里没有任何密钥。
set -euo pipefail
cd "$(dirname "$0")/.."
EP=S01E02_优衣库T恤
python3 kit/media.py $EP prepare
python3 kit/media.py $EP list
[ -f $EP/work/voice.wav ] || python3 kit/voice.py $EP synth
python3 kit/voice.py $EP check
rm -rf $EP/work/segs $EP/work/audit
python3 kit/render.py $EP chunks ${JOBS:-4}
python3 kit/mix.py $EP
python3 kit/audit.py $EP
