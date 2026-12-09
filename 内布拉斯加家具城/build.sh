#!/usr/bin/env bash
# 一键重建《一张支票，换一句话——巴菲特与内布拉斯加家具城》（第二季重做版：竖版 1080×1920 + 横版 1920×1080，各自原生渲染）
# 依赖：ffmpeg、Mesa EGL（libegl1 libgl1-mesa-dri）；
#       python3：numpy opencv-python-headless pillow soundfile librosa pyloudnorm moderngl fonttools praat-parselmouth scipy pypdfium2
#       （逐句核对另需 sherpa-onnx 与 Paraformer 中文模型，见 src/check_vo.py）
# 旁白：豆包语音合成 2.0 刘飞音色，整篇一次合成（需代理注入 API Key）；录音只在 work/ 里，不入库。
# 多音字（如“同行”读 tóng háng）：script.py 的 POLY 在合成时替换为同音字，check_vo.py 逐句核对。
# 原声片源：仓库外的 CNBC 专访原片（../谷歌/*CNBC专访*.mp4）与 1994 年股东会录像片段（work/src_dl/agm1994_480.mp4，来源见 assets/media/ia_clips.json）。
set -euo pipefail
cd "$(dirname "$0")"
WORK=work; mkdir -p $WORK/vo_take $WORK/vo_ref work_clips
python3 src/get_fonts.py                   # 字体（google/fonts 仓库 → 静态字重）
python3 src/tts_take.py $WORK              # 整篇录音（按段拼接）与逐句参考；已有的跳过
python3 src/voice_build.py $WORK           # 拉平音高漂移 → 逐句子序列 DTW 切句 → 校验 → PSOLA 放慢（报告：work/vo/report.txt）
python3 src/pitch_level.py $WORK           # 逐章音高找平
python3 src/cut_sot.py $WORK               # 巴菲特原声 3 段（CNBC 2026 专访 2 段、1994 股东会 1 段，尾段 1.5 秒单独核查）+ 专访双人景 B-roll
python3 src/timeline.py $WORK
python3 src/score_cues.py $WORK && python3 src/audio_mix.py $WORK   # 配乐：Kevin MacLeod 授权曲目（CC BY 4.0）按叙事剪辑卡点，曲源下载见 score_cues.py
python3 src/fetch_ia.py                    # archive.org 影像（NFM 2001 年电视广告、2015 年 NFM 得州店、约 1960 年地毯宣传片、1958《American Look》、1921 年教育片、1999 年 Levitz 广告）+ 得州店静帧
python3 src/fetch_commons2.py              # 维基共享资源照片（已有的跳过；限流时稍后重跑）
WORK=$WORK bash render.sh                  # 竖版 + 横版成片 → deliver/
python3 src/make_docs.py $WORK
