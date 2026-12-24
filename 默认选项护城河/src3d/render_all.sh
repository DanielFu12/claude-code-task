#!/usr/bin/env bash
# 雪坡的全部三维镜头：隔帧渲染，中间帧由 fill_r3.py 用光流补。有缓存：已有的帧跳过；改了哪个镜头就删掉 work/r3/<镜头>_<v|h> 再跑。PYTHONPATH 指向 bpy。
cd "$(dirname "$0")/.."
for s in ${1:-p3 empty f1 p1 p2 z4 a6 b2 c1 c6 c6b b1 b5 a1 p6 f5 f7}; do for o in ${2:-v h}; do
  n=1; case $s in p3|empty|f1) n=16;; esac
  STEP=2 SPP=$([ $n = 16 ] && echo 24 || echo ${SPP:-3}) PCT=${PCT:-100} python3 src3d/slope3d.py $s $o | grep -v render; python3 src3d/fill_r3.py ${s}_$o
done; done
echo ALL3D
