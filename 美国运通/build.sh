#!/usr/bin/env bash
# 一键重建《银行赚 13%，它凭什么赚 30%？——巴菲特持有三十年的美国运通》（第一季收官一期，按第二季标准重做：竖版 + 横版）
# 依赖：ffmpeg、Mesa EGL（libegl1 libgl1-mesa-dri）；
#       python3：numpy opencv-python-headless pillow soundfile librosa pyloudnorm moderngl fonttools praat-parselmouth scipy matplotlib
#       （逐句核对另需 sherpa-onnx 与 Paraformer 中文模型，见 src/check_vo.py）
# 旁白录音已入库（assets/generated：按章一次合成的录音 FLAC + 逐句参考音频），缺失或改稿才重新合成（豆包 TTS 3.0，需代理注入 API Key）。
# 巴菲特原声取自本系列谷歌一期入库的 CNBC 2026-07-15 专访原片（src/cut_sot.py）。
set -euo pipefail
cd "$(dirname "$0")"
WORK=work; mkdir -p $WORK/vo_take $WORK/vo_ref
python3 src/get_fonts.py                   # 字体（google/fonts 仓库 → 静态字重）
for d in vo_take vo_ref; do                # 入库的录音 → work（FLAC 无损，样本级一致）
  for f in assets/generated/$d/*.flac; do b=$(basename "$f" .flac)
    [ -f "$WORK/$d/$b.wav" ] || { ffmpeg -loglevel error -y -i "$f" -c:a pcm_s16le "$WORK/$d/$b.wav"; [ -f "assets/generated/$d/$b.json" ] && cp "assets/generated/$d/$b.json" "$WORK/$d/"; }
  done
done
python3 src/tts_take.py $WORK              # 只补缺失的：按章整录（改了任何一句，该章整条重录）与逐句参考
python3 src/voice_build.py $WORK           # 拉平音高漂移 → 逐句子序列 DTW 切句 → 校验（报告：work/vo/report.txt）
python3 src/pitch_level.py $WORK           # 逐章音高找平（±0.3 半音）与响度找平
python3 src/voice_check.py $WORK           # 自检：各章音高、语速、相邻句跳变（work/vo/voice_check.txt）
python3 src/fetch_ia.py                    # archive.org 实拍（1958 纽交所宣传片、1960 年代运通广告、1988/1989 运通卡广告、2018 百夫长贵宾厅、2019 达美首航）→ work_clips/
python3 src/cut_sot.py $WORK               # 巴菲特原声（CNBC 2026-07-15）→ work_clips/sot_*.mp4、$WORK/sot/
python3 src/timeline.py $WORK
python3 src/score_cues.py $WORK --fetch    # 配乐曲源：Kevin MacLeod（incompetech.com，CC BY 4.0）→ work/music_src/（不入库）
python3 src/score_cues.py $WORK && python3 src/audio_mix.py $WORK   # 授权曲目按叙事剪辑卡点 → 混音
python3 src/fetch_media.py || true         # Commons 照片（已入库的跳过；网络受限时 gg.py 自动改用自绘插画或实拍）
WORK=$WORK bash render.sh                  # 竖版 + 横版两条成片（不再输出预览版，成片不入库）
python3 src/make_docs.py $WORK             # docs/SOURCES.md（含配乐分段表、卡点表）、docs/脚本.md、docs/配乐能量曲线.png
