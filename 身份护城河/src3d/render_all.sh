#!/usr/bin/env bash
# 第 01 期全部三维镜头：每三帧真渲一帧，中间帧用光流补，补坏的帧再真渲。有缓存：已有的帧跳过；改了哪个镜头就先清掉 work/r3/<镜头>_<v|h> 再跑。PYTHONPATH 指向 bpy。
# render_all.sh "镜头…" "方向…"；RUN=2 同时跑几个
cd "$(dirname "$0")/.."; export THR=${THR:-2}
one() { s=$1; o=$2; n=3; case $s in flood|bags) n=2;; esac
  [ -f work/r3/${s}_$o/done ] && return
  STEP=$n SPP=${SPP:-5} PCT=${PCT:-80} nice -n 8 python3 src3d/lamp3d.py $s $o 2>&1 | grep -E "^ok|Error" | grep -v CUEW
  python3 src3d/fill_r3.py ${s}_$o $n; B=$(python3 src3d/bad_fill.py ${s}_$o 12 $n); [ $s = flood ] && B=$(seq -s, 1 2 193); [ -n "$B" ] && FORCE=1 FRAMES=$B SPP=${SPP:-5} PCT=${PCT:-80} nice -n 8 python3 src3d/lamp3d.py $s $o 2>&1 | grep -E "^ok|Error" | grep -v CUEW; date > work/r3/${s}_$o/done; echo "done $s $o"; }
export -f one
for s in ${1:-table pine pair guests flood sweep bags final offbag card bottle leave mood envy five kelly twob solo give minds}; do for o in ${2:-v h}; do echo $s $o; done; done | xargs -P ${RUN:-2} -L 1 bash -c 'one $0 $1'
echo ALL3D
