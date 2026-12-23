#!/usr/bin/env bash
# S01E07《一杯20块的奶茶，老板到底赚多少？》一键重建：素材 → 旁白 → 渲染 → 混音 → 机检。
# 在「看懂身边的生意/」目录下运行：bash S01E07_一杯奶茶/build.sh
# 素材片段（assets/clips/）没有入库（大文件额度），按 media.json 的 url 下载原图 / 原片到 work/src_dl/ 后由 prepare 裁切。
# 旁白已合成时跳过 TTS（work/voice.wav 存在），要重合成先删 work/voice.*。密钥只走代理注入，脚本里没有任何密钥。
set -euo pipefail
cd "$(dirname "$0")/.."
EP=S01E07_一杯奶茶
python3 kit/media.py $EP prepare
python3 kit/media.py $EP list
[ -f $EP/work/voice.wav ] || python3 kit/voice.py $EP synth
# 加了“好好告个别”热点的新稿整篇重合成；接口返回的字时间戳只覆盖前 1,300 字（全文 3,685 字，音频完整），时间轴由离线听写重建：见 research/重建时间轴.py
# 连麦镜头里“原地转一圈”的画面由一张 360° 照片生成：python3 S01E07_一杯奶茶/research/全景转一圈.py 3.9 8.3 11
python3 kit/voice.py $EP check
python3 kit/listen.py $EP
rm -rf $EP/work/segs $EP/work/audit
python3 kit/render.py $EP segs ${JOBS:-4}          # 每 30 秒一段，内存占用小
python3 kit/mix.py $EP
python3 kit/audit.py $EP
