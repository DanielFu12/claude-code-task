#!/usr/bin/env bash
# render_all.sh 之后跑：石头在动的补帧全部换成真渲（补帧在石头边角会留碎屑）。每个镜头只做一次（标记 work/r3/<镜头>/moved）
cd "$(dirname "$0")/.."
one() { s=$1; o=$2; n=3; case $s in dawn|gap) n=2;; esac; D=work/r3/${s}_$o; [ -f $D/moved ] && return; [ -f $D/done ] || return
  B=$(python3 src3d/moving.py ${s}_$o $n); [ -n "$B" ] && FORCE=1 FRAMES=$B SPP=${SPP:-7} PCT=${PCT:-84} nice -n 8 python3 src3d/arch3d.py $s $o 2>&1 | grep -E "^ok|Error"; date > $D/moved; echo "moved $s $o $(echo $B | tr ',' '\n' | grep -c .)"; }
export -f one
for s in ${1:-pile rise fall load key center vaults lean loop loop5 gap steal scatter bend spare movie3 shift}; do for o in ${2:-v h}; do echo $s $o; done; done | xargs -P ${RUN:-2} -L 1 bash -c 'one $0 $1'
echo ALLMOVED
