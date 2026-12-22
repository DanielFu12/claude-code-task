#!/usr/bin/env bash
# S01E06《直播间的白菜价衣服，从哪里来的？》一键重建：素材 → 旁白 → 渲染 → 混音 → 机检。
# 在「看懂身边的生意/」目录下运行：bash S01E06_直播间白菜价/build.sh
# 素材片段（assets/clips/）没有入库（大文件额度），按 media.json 的 url 下载原图 / 原片到 work/src_dl/ 后由 prepare 裁切。
# 旁白已合成时跳过 TTS（work/voice.wav 存在），要重合成先删 work/voice.*。密钥只走代理注入，脚本里没有任何密钥。
set -euo pipefail
cd "$(dirname "$0")/.."
EP=S01E06_直播间白菜价
python3 kit/media.py $EP prepare
python3 kit/media.py $EP list
[ -f $EP/work/voice.wav ] || python3 kit/voice.py $EP synth
python3 kit/voice.py $EP check
python3 kit/listen.py $EP
rm -rf $EP/work/segs $EP/work/audit
python3 kit/render.py $EP chunks ${JOBS:-4}
python3 kit/mix.py $EP
python3 kit/audit.py $EP
