#!/usr/bin/env bash
# 一键重建《十年苹果——巴菲特为什么卖掉了大半》第二版（按第二季标准：豆包旁白整录、授权配乐卡点、竖版 + 横版原生渲染）
# 依赖：ffmpeg、Mesa EGL（libegl1 libgl1-mesa-dri）；
#       python3：numpy opencv-python-headless pillow soundfile librosa scipy pyloudnorm moderngl praat-parselmouth matplotlib
#       （逐句核对另需 sherpa-onnx 与 Paraformer 中文模型，见 src/check_vo.py）
# 旁白录音已入库（assets/generated：整篇一次合成的录音 FLAC + 逐句参考音频），缺失或改稿才重新合成（豆包语音合成，需代理注入 API Key）。
set -euo pipefail
cd "$(dirname "$0")"
WORK=work; mkdir -p $WORK/vo_take $WORK/vo_ref fonts
get(){ [ -f "fonts/$3.ttf" ] && return; url=$(curl -sSf "https://fonts.googleapis.com/css2?family=$1:wght@$2" | grep -o 'https://[^)]*\.ttf' | head -1); curl -sSfL -o "fonts/$3.ttf" "$url"; }
get Noto+Serif+SC 400 serif_reg; get Noto+Serif+SC 600 serif_semi; get Noto+Serif+SC 900 serif_black
get Noto+Sans+SC 300 sans_light; get Noto+Sans+SC 500 sans_med; get Noto+Sans+SC 700 sans_bold; get Noto+Sans+SC 900 sans_black
get Cormorant+Garamond 600 corm; get Cormorant+Garamond 500 corm_med; get JetBrains+Mono 500 mono
get Special+Elite 400 typewriter; get Oswald 600 oswald; get Playfair+Display 700 playfair
for d in vo_take vo_ref; do                # 入库的录音 → work（FLAC 无损，样本级一致）
  for f in assets/generated/$d/*.flac; do b=$(basename "$f" .flac)
    [ -f "$WORK/$d/$b.wav" ] || { ffmpeg -loglevel error -y -i "$f" -c:a pcm_s16le "$WORK/$d/$b.wav"; [ -f "assets/generated/$d/$b.json" ] && cp "assets/generated/$d/$b.json" "$WORK/$d/"; }
  done
done
python3 data/calc.py > /dev/null           # 收益、股息、持仓与标普 500 对比（截至 2026-12-04 收盘；持仓截至 2026-09-30 的 13F）→ data/calc.json
python3 src/fetch_media.py $WORK || true   # 维基共享资源图片与视频（公有领域 / CC 授权）→ assets/media/
python3 src/fetch_ia.py || true            # 互联网档案馆等公开视频片段（来源见 ia_clips.json）
python3 src/prep_media.py                  # 视频素材转码 → work_clips/
python3 src/tts_take.py $WORK              # 只补缺失的：整篇一次合成与逐句参考
python3 src/voice_build.py $WORK           # 拉平音高漂移 → 逐句子序列 DTW 切句 → 校验 → PSOLA 放慢（work/vo/report.txt）
python3 src/pitch_level.py $WORK           # 逐章音高与响度找平
python3 src/voice_check.py $WORK           # 自检（work/vo/voice_check.txt）
python3 src/timeline.py $WORK
python3 src/score_cues.py $WORK --fetch    # 配乐曲源：Kevin MacLeod（incompetech.com，CC BY 4.0）→ work/music_src/（不入库）
python3 src/score_cues.py $WORK && python3 src/audio_mix.py $WORK
WORK=$WORK bash render.sh                  # 竖版 + 横版（ORIENT=h 原生渲染）两条成片
python3 src/make_docs.py $WORK             # docs/SOURCES.md（含配乐分段表、卡点表）与 docs/配乐能量曲线.png
