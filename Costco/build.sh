#!/usr/bin/env bash
# 一键重建《一块五的热狗——芒格为什么最爱 Costco》横版（1920×1080，原生排版、原生渲染；2026-12-26 重做，竖版保留旧片）
# 依赖：ffmpeg；python3：numpy opencv-python-headless pillow soundfile librosa pyloudnorm praat-parselmouth scipy
#       （逐句核对另需 sherpa-onnx 与 Paraformer 中文模型，见 src/check_vo.py）
# 旁白：豆包语音合成 刘飞音色，按章整录（需代理注入 API Key，代码里只有占位符）；录音只在 work/ 里，不入库。
# 沿用素材：../GEICO、../怡安、../伯克希尔、../比亚迪、../内布拉斯加家具城 的 work_clips（见 src/edit.py 里 r: 开头的引用）；新闻影像来源见 assets/media/ia_clips.json，放到 work/src_dl/。
set -euo pipefail
cd "$(dirname "$0")"
export ORIENT=h; WORK=work; mkdir -p $WORK/vo_take $WORK/vo_ref work_clips
python3 src/get_fonts.py                   # 字体（静态字重）
python3 src/tts_take.py $WORK              # 整篇录音（按章）与逐句参考；已有的跳过
python3 src/voice_build.py $WORK           # 分章声色统一 → 逐句对齐切句 → 校验
python3 src/scan_filler.py $WORK fix       # 停顿里的杂音 / 语气词清理（voice_build 每次重跑后都要再跑）
python3 src/cut_sot.py $WORK               # 原声 5 段，尾段 1.5 秒单独核查
python3 src/timeline.py $WORK
python3 src/score2.py $WORK && python3 src/audio_mix.py $WORK   # 配乐：一章一首完整的曲子（Scott Buckley 原曲放在 work/music_sb/，曲目与署名见 docs/SOURCES.md）
python3 src/music_hits.py $WORK; python3 src/music_clash.py $WORK; python3 src/music_curve.py   # 配乐自检：卡点、转接调性、能量曲线
python3 src/make_portrait.py               # Price Club 门牌、会员证静帧
python3 src/prep.py                        # 影片素材：按 src/edit.py 的镜头表截取、裁切、统一帧率
python3 src/reframe_sinegal.py             # 辛内格尔原声：特写缩小上移，让开字幕
python3 src/audit.py $WORK record          # 版式审查，要清零
for k in 0 1 2 3; do python3 src/audit.py $WORK contrast $k 4 & done; wait; python3 src/audit.py $WORK conrep   # 对比度
python3 src/edges.py                       # 素材自带黑边检查
K=24 LOWDISK=1 ONLY=h bash render.sh       # 横版成片 → deliver/
python3 src/make_docs.py $WORK
