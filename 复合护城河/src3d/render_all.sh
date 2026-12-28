#!/usr/bin/env bash
# 第 21 期全部三维镜头：隔帧渲染，中间帧用光流补，补坏的帧再真渲。有缓存：已有的帧跳过；改了哪个镜头就先清掉 work/r3/<镜头>_<v|h> 再跑。PYTHONPATH 指向 bpy。
# render_all.sh "镜头…" "方向…"；RUN=2 同时跑几个
cd "$(dirname "$0")/.."; export THR=${THR:-2}
one() { s=$1; o=$2; n=3; case $s in dawn|gap) n=2;; esac
  [ -f work/r3/${s}_$o/done ] && return
  STEP=$n SPP=${SPP:-7} PCT=${PCT:-84} nice -n 8 python3 src3d/arch3d.py $s $o 2>&1 | grep -E "^ok|Error"
  if [ $n -gt 1 ]; then python3 src3d/fill_r3.py ${s}_$o $n; B=$(python3 src3d/bad_fill.py ${s}_$o 12 $n); [ -n "$B" ] && FORCE=1 FRAMES=$B SPP=${SPP:-7} PCT=${PCT:-84} nice -n 8 python3 src3d/arch3d.py $s $o 2>&1 | grep -E "^ok|Error"; fi; date > work/r3/${s}_$o/done; echo "done $s $o"; }
export -f one
for s in ${1:-loop center gap key pva fall load crowd dawn vaults lean rise pile five loop5 steal scatter bend spare movie3 shift}; do for o in ${2:-v h}; do echo $s $o; done; done | xargs -P ${RUN:-2} -L 1 bash -c 'one $0 $1'
for o in ${2:-v h}; do [ -f work/r3/crowd2_$o/info.json ] || nice -n 8 python3 src3d/crowd2.py $o 2>&1 | grep -E "^ok|Error"; done
echo ALL3D
