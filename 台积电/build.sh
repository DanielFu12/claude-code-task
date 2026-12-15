#!/usr/bin/env bash
# 一键重建《不喜欢它的位置——巴菲特与台积电》
# 依赖：ffmpeg、Mesa EGL（libegl1 libgl1-mesa-dri）；
#       python3：numpy opencv-python-headless pillow soundfile librosa pyloudnorm moderngl fonttools pretty_midi praat-parselmouth scipy pypdfium2
#       （逐句核对另需 sherpa-onnx 与 Paraformer 中文模型，见 src/check_vo.py）
# 旁白录音已入库（assets/generated：整篇一次合成的录音 FLAC + 逐句参考音频），缺失或改稿才重新合成（豆包 TTS，需代理注入 API Key）。
# 本期无原声（2023 年股东会视频网站拒绝直接下载，只用引语卡）。
# 回顾片段取自本系列日本商社一期素材（见 docs/SOURCES.md）。
set -euo pipefail
cd "$(dirname "$0")"
WORK=work; mkdir -p $WORK/vo_take $WORK/vo_ref
python3 src/get_fonts.py                   # 字体（google/fonts 仓库 → 静态字重）
for d in vo_take vo_ref; do                # 入库的录音 → work（FLAC 无损，样本级一致）
  for f in assets/generated/$d/*.flac; do b=$(basename "$f" .flac)
    [ -f "$WORK/$d/$b.wav" ] || { ffmpeg -loglevel error -y -i "$f" -c:a pcm_s16le "$WORK/$d/$b.wav"; cp "assets/generated/$d/$b.json" "$WORK/$d/"; }
  done
done
python3 src/tts_take.py $WORK              # 只补缺失的：整篇录音（改了任何一句就整条重录）与逐句参考
python3 src/voice_build.py $WORK           # 分章声色统一（音高、频谱、响度，src/voice_match.py）→ 逐句子序列 DTW 切句 → 校验（报告：work/vo/report.txt）
python3 src/scan_filler.py $WORK fix      # 去掉核听确认过的多余发声（c2d 句首一声“嗯”）
# （本期无原声，不运行 cut_sot.py）
python3 src/timeline.py $WORK
python3 src/score_cues.py $WORK && python3 src/audio_mix.py $WORK   # 配乐：Kevin MacLeod 授权曲目（CC BY 4.0）按叙事剪辑卡点，曲源下载见 score_cues.py
python3 src/fetch_ia.py                    # archive.org 影像（1942 年《A Great Railroad at Work》、1897/1898 年铁路影片、交易所影片）与回顾片段 → work_clips/
python3 src/fetch_commons.py || true       # 维基共享资源照片（已入库的跳过；限流时稍后重跑）
WORK=$WORK bash render.sh
python3 src/make_docs.py $WORK
