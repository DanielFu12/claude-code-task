#!/bin/bash
# 四片并行出审片拼图：bash src/all_rev.sh 输出目录 h|v 模式 [起 止]
O=$1; mkdir -p $O; rm -f $O/$2$3_*; for p in 0 1 2 3; do ORIENT=$2 python3 src/rev.py $O $p/4 ${@:3} > $O/log$2$p.txt 2>&1 & done; wait; grep -h Error $O/log$2?.txt | grep -v "closing\|muxing\|submitting" ; ls $O | grep "^$2$3" | tr '\n' ' '
