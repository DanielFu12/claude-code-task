#!/usr/bin/env bash
# 一键重建《买贵了——巴菲特与精密铸件》（竖版 1080×1920 + 横版 1920×1080，各自原生渲染）
# 依赖：ffmpeg、Mesa EGL（libegl1 libgl1-mesa-dri）；
#       python3：numpy opencv-python-headless pillow soundfile librosa pyloudnorm moderngl fonttools praat-parselmouth scipy pypdfium2
#       （逐句核对另需 sherpa-onnx 与 Paraformer 中文模型，见 src/check_vo.py）
# 旁白录音已入库（assets/generated：整篇一次合成的录音 FLAC + 逐句参考音频），缺失或改稿才重新合成（豆包 TTS，需代理注入 API Key）。
# 多音字（如“同行”读 tóng háng）：script.py 的 POLY 在合成时替换为同音字，check_vo.py 逐句核对。
# 本期无原声；大师原话只用引语卡。回顾片段（assets/recap）取自本系列《巴菲特与可口可乐》成片。
set -euo pipefail
cd "$(dirname "$0")"
WORK=work; mkdir -p $WORK/vo_take $WORK/vo_ref work_clips
python3 src/get_fonts.py                   # 字体（google/fonts 仓库 → 静态字重）
for d in vo_take vo_ref; do                # 入库的录音 → work（FLAC 无损，样本级一致）
  for f in assets/generated/$d/*.flac; do b=$(basename "$f" .flac)
    [ -f "$WORK/$d/$b.wav" ] || { ffmpeg -loglevel error -y -i "$f" -c:a pcm_s16le "$WORK/$d/$b.wav"; [ -f "assets/generated/$d/$b.json" ] && cp "assets/generated/$d/$b.json" "$WORK/$d/"; }
  done
done
python3 src/tts_take.py $WORK              # 只补缺失的：整篇录音（按段拼接）与逐句参考
python3 src/voice_build.py $WORK           # 拉平音高漂移 → 逐句子序列 DTW 切句 → 校验 → PSOLA 放慢（报告：work/vo/report.txt）
python3 src/pitch_level.py $WORK           # 逐章音高找平
python3 src/timeline.py $WORK
python3 src/score_cues.py $WORK && python3 src/audio_mix.py $WORK   # 配乐：Kevin MacLeod 授权曲目（CC BY 4.0）按叙事剪辑卡点，曲源下载见 score_cues.py
cp -n assets/recap/*.mp4 work_clips/       # 回顾片段
python3 src/fetch_commons2.py              # 维基共享资源照片与影片（已有的跳过；限流时稍后重跑）
WORK=$WORK bash render.sh
python3 src/make_docs.py $WORK
