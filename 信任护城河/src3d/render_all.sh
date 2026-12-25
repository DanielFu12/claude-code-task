#!/usr/bin/env bash
# 降落伞的全部三维镜头：定格图一次渲成；动作镜头隔帧渲染，中间帧用光流补，补坏的帧再真渲。有缓存：已有的帧跳过；改了哪个镜头就删掉 work/r3/<镜头>_<v|h> 再跑。PYTHONPATH 指向 bpy。
# render_all.sh [镜头…] [方向]；RUN=2 同时跑几个
cd "$(dirname "$0")/.."; export THR=${THR:-2}
one() { s=$1; o=$2; n=2; case $s in shop|shopc|two|tri|z3|wide|airst|door|rig|a4) n=1;; esac
  [ -f work/r3/${s}_$o/done ] && return
  STEP=$n SPP=$([ $n = 1 ] && echo 32 || echo ${SPP:-5}) nice -n 8 python3 src3d/chute3d.py $s $o 2>&1 | grep -E "^ok|Error"
  if [ $n = 2 ]; then python3 src3d/fill_r3.py ${s}_$o; B=$(python3 src3d/bad_fill.py ${s}_$o); [ -n "$B" ] && FORCE=1 FRAMES=$B SPP=${SPP:-5} nice -n 8 python3 src3d/chute3d.py $s $o 2>&1 | grep -E "^ok|Error"; fi; date > work/r3/${s}_$o/done; echo "done $s $o"; }
export -f one
for s in ${1:-shop shopc two tri z3 wide airst door rig a4 open p2 z5a z5 z4 b4 c3 ask}; do for o in ${2:-v h}; do echo $s $o; done; done | xargs -P ${RUN:-2} -L 1 bash -c 'one $0 $1'
echo ALL3D
