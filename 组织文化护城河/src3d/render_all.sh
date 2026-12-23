#!/usr/bin/env bash
# 流水线隔帧渲染，中间帧由 fill_r3.py 用光流补（运动慢，看不出差别，时间省一半）。
# 三维素材全部渲染（有缓存：已有的帧跳过）。PYTHONPATH 指向 bpy。
cd "$(dirname "$0")/.."
for s in good bad row_v row_h; do [ -f work/bun/$s.jpg ] && [ -z "${REDO:-}" ] || SPP=32 python3 src3d/bun3d.py $s; done
for s in full one baton front empty grey grey1 flood; do [ -f work/orch/${s}_h.jpg ] && [ -z "${REDO:-}" ] || SPP=20 python3 src3d/orch3d.py $s; done
for s in a3 a2 a5a a5 f5 z1; do for o in v h; do STEP=2 SPP=${SPP:-4} PCT=${PCT:-90} python3 src3d/line3d.py $s $o && python3 src3d/fill_r3.py ${s}_$o; done; done
echo ALL3D
