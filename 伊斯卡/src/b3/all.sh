#!/bin/bash
# 三维示意动画全部渲染：先隔帧渲（ST=2），中间帧由 pack.sh 用光流补；可断点续跑。需要 PYTHONPATH 指向装有 bpy 的目录
cd "$(dirname "$0")/../.."; export ST=${ST:-2} TH=${TH:-3}
for o in h v; do for s in index turn part clip spin press sinter grind coat micro array fit_std fit_own; do
  n=${s%_*}; [ $s = ${s#fit_} ] && n=$s; [ "${s#fit_}" != "$s" ] && export MODE=${s#fit_}
  ORIENT=$o nice -n 12 python3 src/b3/$n.py > /dev/null 2> /dev/shm/isc/b3_$s$o.err; echo "$s $o $(ls /dev/shm/isc/b3/${s}_$o | wc -l)"
done; done; echo ALLDONE
