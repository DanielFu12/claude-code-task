#!/usr/bin/env bash
# 光流补坏的中间帧改成真渲染：等 render_all.sh 把某个镜头补完帧，就挑出坏帧重渲。PYTHONPATH 指向 bpy。
cd "$(dirname "$0")/.."
for s in ${1:-p1 p2 a6 z4 b2 c1 c6 c6b b1 b5 a1 p6 f5 f7}; do for o in v h; do
  until grep -aq "fill ${s}_$o " work/r3.log; do sleep 5; done
  [ -f work/r3/${s}_$o/fixed ] && continue
  B=$(python3 src3d/bad_fill.py ${s}_$o); [ -n "$B" ] && FORCE=1 FRAMES=$B SPP=${SPP:-3} PCT=100 python3 src3d/slope3d.py $s $o | grep -v render
  date > work/r3/${s}_$o/fixed; echo "fixed $s $o"
done; done
echo ALLFIX
