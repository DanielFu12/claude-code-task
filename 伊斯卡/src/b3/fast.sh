#!/bin/bash
# 动得快的几段（棒料落下、剃须刀换刀片、刀片换刀杆）逐帧补渲：光流补帧在快动作上会出重影。先跑完 all.sh 的对应序列再跑本脚本；prep.py 见到逐帧的真帧就不用补出来的帧
cd "$(dirname "$0")/../.."; export TH=${TH:-3}
for o in ${OR:-h v}; do
  ORIENT=$o A=138 B=185 X=1 nice -n 12 python3 src/b3/part.py > /dev/null 2>&1; ORIENT=$o A=10 B=80 KIND=razor nice -n 12 python3 src/b3/things.py > /dev/null 2>&1; ORIENT=$o A=0 B=100 MODE=std nice -n 12 python3 src/b3/fit.py > /dev/null 2>&1; echo "fast $o $(date +%T)"
done; echo FASTDONE
