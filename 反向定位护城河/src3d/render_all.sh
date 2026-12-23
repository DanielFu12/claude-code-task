#!/usr/bin/env bash
# 渲染全部三维镜头 → work/r3/<镜头>/%05d.jpg（1080×1080 的 80%；有缓存，已出的帧跳过）。需要 bpy 5.3：pip install --target <目录> bpy==5.3.1，并把 PYTHONPATH 指过去
cd "$(dirname "$0")/.."
for n in ${@:-p4 title p8 a1 a2 a4 a6 b1 b4 b9 b10 c1 c10 g3 g6 g7 f3 f4 f8 z1 z2}; do nice -n 10 python3 src3d/tower3d.py $n work/r3/$n < /dev/null 2>&1 | grep -E "^done|Error|line "; done
