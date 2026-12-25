#!/usr/bin/env bash
# 一键重建《为什么我们总是选择同一个产品？｜默认选项与行为惯性》竖屏短视频（《企业的护城河》第 17 期 · 1080×1920 · 30fps）
# 依赖：ffmpeg、fluidsynth + FluidR3_GM、python3（numpy opencv-python-headless pillow soundfile scipy pretty_midi pyloudnorm fonttools parselmouth）
# 旁白：豆包 Seed-TTS 3.0（voice.cn-beijing.volces.com，X-Api-Key 由环境代理注入）；品牌角标取自仓库根目录 brand/
set -euo pipefail
cd "$(dirname "$0")"; WORK=work; mkdir -p $WORK
python3 src/get_fonts.py
# Wikimedia Commons 图片：从文件页取作者 / 许可，按页面列出的标准缩略图尺寸下载（原图常被限流；有缓存）
python3 src/fetch_commons.py src/media_list.txt
# 实拍视频（Mixkit 免费许可）：先按 src/clips_list.txt 的编号下载到 $CLIPS_DIR，再统一转码到 media/clips
[ -n "${CLIPS_DIR:-}" ] && python3 -I src/prep_clips.py "$CLIPS_DIR" || true
ACCEPT=1 LCAP=4 WIN=25 CAP=2.5 python3 src/tts_single.py $WORK 2   # 整篇一次合成（无接缝），一条一条合成、达标即停（最多 6 条）；时间戳不完整用 DTW 补，不重合成；残余漂移逐句 ≤2 半音修正；出干声试听 work/旁白试听.mp3（有缓存）
# 本期开头 o1–p2 语速偏快，用另一条同声录音替换：先 python3 src/tts_open.py 合成候选，再 CAP=0.3 python3 src/open_fit.py $WORK 候选目录 p2 --write（移调不超过 0.3 半音，多移会改变音色）
python3 src/voice_qc_single.py $WORK   # 旁白一致性验收：60 秒窗音高、斜率、响度、谐噪比
python3 src/cut_check.py $WORK   # 切句体检（只看波形，不靠时间戳）：每个交界不能切在字里、下一句开头不能有上一句的尾巴
python3 src/tts.py usage || true   # 本期 TTS 实际消耗（work/tts_usage.tsv）
python3 src/timeline.py $WORK
python3 ../视频脚本/export_script.py . 17 "为什么我们总是选择同一个产品？｜默认选项与行为惯性"   # 定稿脚本单独存档：视频脚本/17_*.md
python3 src/music.py $WORK
python3 src/mix.py $WORK
# 三维雪坡（Blender Cycles，隔帧渲染 + 光流补帧，CPU 约 3 小时，有缓存）：先 pip install --target "$BPYLIB" bpy==5.3.1，再把 BPYLIB 指过去；必须在时间线和 hits.json 之后跑（动作时刻绑旁白）
[ -n "${BPYLIB:-}" ] && PYTHONPATH="$BPYLIB" bash -c "bash src3d/render_all.sh | tee $WORK/r3.log; bash src3d/fix_all.sh" || true   # 补帧以后，光流补坏的帧由 fix_all.sh 挑出来真渲染
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
NF=$(python3 src/video.py $WORK nf); P=32; STEP=$(( (NF + P - 1) / P ))
# 分 32 块、4 进程并行渲染
seq 0 $((P-1)) | xargs -P 4 -I{} sh -c "python3 src/video.py $WORK chunk \$(({}*$STEP)) \$((({}+1)*$STEP)) $WORK/seg{}.mp4 > $WORK/seg{}.log 2>&1"
for k in $(seq 0 $((P-1))); do echo "file 'seg$k.mp4'"; done > $WORK/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $WORK/list.txt -i $WORK/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 \
  -shortest $WORK/master_crf20.mp4
# 片尾：从最后一句金句完整显示时（hits.json 的 logo 前 0.55 秒）起，换成 brand/outro.py 的电影级品牌片尾（12 秒，配乐 brand/outro_sting.wav），
# 并在同一步两遍编码出成片（仓库 LFS 额度已满，按普通文件入库，控制在 95MB 内）；只出成片，不出预览版
T0=$(python3 -c "import json;print(json.load(open('$WORK/hits.json'))['logo'] - 0.55)")
KBPS=$(python3 -c "print(int(93 * 8192 / ($T0 + 12)) - 200)")
python3 ../brand/outro.py apply $WORK/master_crf20.mp4 $T0 "为什么我们总是选择同一个产品.mp4" --audio $WORK/mix.wav --kbps $KBPS
echo "done -> 为什么我们总是选择同一个产品.mp4"
