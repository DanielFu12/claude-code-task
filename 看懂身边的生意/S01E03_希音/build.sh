#!/usr/bin/env bash
# S01E03《几十块一件的衣服，希音怎么赚钱？》一键重建：素材 → 旁白 → 渲染 → 混音 → 机检。
# 在「看懂身边的生意/」目录下运行：bash S01E03_希音/build.sh
# 素材片段（assets/clips/）没有入库（大文件额度），按 media.json 的 url 下载原图 / 原片到 work/src_dl/ 后由 prepare 裁切。
# 旁白已合成时跳过 TTS（work/voice.wav 存在），要重合成先删 work/voice.*。密钥只走代理注入，脚本里没有任何密钥。
set -euo pipefail
cd "$(dirname "$0")/.."
EP=S01E03_希音
python3 kit/media.py $EP prepare
python3 kit/media.py $EP list
[ -f $EP/work/voice.wav ] || python3 kit/voice.py $EP parts
python3 kit/voice.py $EP check
python3 kit/voice.py $EP drift            # 声音前后是否一致
python3 kit/listen.py $EP
rm -rf $EP/work/segs $EP/work/audit
python3 kit/render.py $EP segs ${JOBS:-4}          # 每 30 秒一段，内存占用小
python3 kit/mix.py $EP
python3 kit/audit.py $EP
python3 $EP/docs/生成文档.py                      # 数字出处表、SOURCES、发布包（章节时间随时间轴更新）
