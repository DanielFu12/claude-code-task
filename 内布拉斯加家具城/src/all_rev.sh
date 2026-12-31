#!/bin/bash
# 四片并行出审片拼图：bash src/all_rev.sh h|v 模式 [起 止]
rm -f /dev/shm/isc/rev/$1$2_*; for p in 0 1 2 3; do DRAFT=1 ORIENT=$1 python3 src/rev.py /dev/shm/isc/rev $p/4 ${@:2} > /dev/shm/isc/rev$p.log 2>&1 & done; wait; grep -h Error /dev/shm/isc/rev?.log | grep -v "closing\|muxing\|submitting" ; ls /dev/shm/isc/rev | grep "^$1$2" | wc -l
