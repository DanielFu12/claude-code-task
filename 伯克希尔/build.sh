#!/usr/bin/env bash
# 一键重建《八分之一美元——巴菲特、芒格与伯克希尔》（竖版 1080×1920 + 横版 1920×1080，各自原生渲染）
# 依赖：ffmpeg；python3：numpy opencv-python-headless pillow soundfile librosa pyloudnorm praat-parselmouth scipy
# 旁白：豆包语音合成 刘飞音色，按章整录（需代理注入 API Key，代码里只有占位符）；录音只在 work/ 里，不入库。
# 沿用素材：第一季、第二季各期的 assets/media 与 work_clips（见 src/edit.py 里“期名/图名”的引用）；新增影片来源见 assets/media/ia_clips.json。
set -euo pipefail
cd "$(dirname "$0")"
WORK=work; mkdir -p $WORK/vo_take $WORK/vo_ref work_clips
python3 src/get_fonts.py                   # 字体（静态字重）
python3 src/tts_take.py $WORK              # 整篇录音（按章）与逐句参考；已有的跳过
python3 src/voice_build.py $WORK           # 分章声色统一 → 逐句对齐切句 → 校验
python3 src/scan_filler.py $WORK fix       # 停顿里的杂音 / 语气词清理
python3 src/check_vo.py $WORK              # 声色与逐句核对
python3 src/timeline.py $WORK
python3 src/score2.py && python3 src/audio_mix.py $WORK               # 配乐：一章一首完整的授权曲子，小节对点；混音
P=3 python3 src/prep.py                    # 影片素材：按 src/edit.py 的镜头表截取、裁切、统一帧率
python3 src/make_doc.py && python3 src/make_portrait.py && python3 src/sot_pic.py             # 股东信、协议原页裁片；让到一侧的人像；原声画面
for o in v h; do ORIENT=$o python3 src/audit.py $WORK record; done  # 版式审查，两版都要清零
bash render.sh                             # 竖版 + 横版成片 → deliver/
python3 src/make_docs.py $WORK
python3 research/make_script.py && python3 src/sync_script.py       # 视频脚本：旁白全文 + 实际时间与镜头一览
