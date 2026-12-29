#!/bin/bash
# 三维示意动画全部渲染，可断点续跑：动得快的隔 1 帧渲、慢的隔 2 帧渲，中间帧由 prep.py 用光流补。需要 PYTHONPATH 指向装有 bpy 的目录。A= / B= 可只渲一版
cd "$(dirname "$0")/../.."; export TH=${TH:-3}; O=/dev/shm/isc/b3
r() { local st=$1 name=$2 py=$3; shift 3; ORIENT=$o ST=$st env "$@" nice -n 12 python3 src/b3/$py.py > /dev/null 2> /dev/shm/isc/b3_$name$o.err; echo "$name $o $(ls $O/${name}_$o | wc -l) $(date +%T)"; }
for o in h v; do
  r 2 index index X=1; r 2 turn turn X=1; r 2 part part X=1; r 2 clip clip X=1; r 2 fit_std fit MODE=std; r 2 fit_own fit MODE=own
  r 2 razor things KIND=razor; r 2 knife things KIND=knife; r 3 press press X=1; r 3 sinter sinter X=1; r 2 grind grind X=1; r 3 coat coat X=1
  r 3 spin spin X=1; r 3 micro micro X=1; r 3 array array X=1; r 3 moat_full moat MODE=full; r 3 moat_dry moat MODE=dry
  r 1 parts parts X=1
done; echo ALLDONE
