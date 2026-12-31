#!/usr/bin/env bash
# 一键重建《一张支票，换一个承诺——巴菲特与内布拉斯加家具城》（竖版 1080×1920 + 横版 1920×1080，各自原生渲染）
# 依赖：ffmpeg；python3：numpy opencv-python-headless pillow soundfile librosa pyloudnorm praat-parselmouth scipy
#       （逐句核对另需 sherpa-onnx 与 Paraformer 中文模型，见 src/check_vo.py）
# 旁白：豆包语音合成 刘飞音色，按章整录（需代理注入 API Key，代码里只有占位符）；录音只在 work/ 里，不入库。
# 沿用素材：../GEICO、../怡安、../伯克希尔、../比亚迪 的 work_clips 与 src_dl（见 src/edit.py 里 r: 开头的引用）。
set -euo pipefail
cd "$(dirname "$0")"
WORK=work; mkdir -p $WORK/vo_take $WORK/vo_ref work_clips
python3 src/get_fonts.py                   # 字体（静态字重）
python3 src/tts_take.py $WORK              # 整篇录音（按章）与逐句参考；已有的跳过
python3 src/voice_build.py $WORK           # 分章声色统一 → 逐句对齐切句 → 校验
python3 src/scan_filler.py $WORK fix       # 停顿里的杂音 / 语气词清理（voice_build 每次重跑后都要再跑）
python3 src/cut_sot.py $WORK               # 巴菲特原声 3 段（CNBC 2026-07-15 两段、1994 股东会一段），尾段 1.5 秒单独核查
python3 src/timeline.py $WORK
python3 src/score2.py $WORK && python3 src/audio_mix.py $WORK   # 配乐：一章一首完整的曲子（Scott Buckley 原曲放在 work/music_sb/，曲目与署名见 docs/SOURCES.md）
python3 src/music_hits.py $WORK; python3 src/music_clash.py $WORK; python3 src/music_curve.py   # 配乐自检：卡点、转接调性、能量曲线
python3 src/prep.py                        # 影片素材：按 src/edit.py 的镜头表截取、裁切、统一帧率
python3 src/make_portrait.py               # 收购提议书、1946 年报表裁片（竖横两版）
for o in v h; do ORIENT=$o python3 src/audit.py $WORK record; done  # 版式审查，两版都要清零
for o in v h; do ORIENT=$o python3 src/edges.py; done             # 素材自带黑边检查
K=24 LOWDISK=1 bash render.sh                  # 竖版 + 横版成片 → deliver/
python3 src/make_docs.py $WORK
