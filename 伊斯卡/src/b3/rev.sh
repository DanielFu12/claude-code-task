#!/bin/bash
# 旋转刀片倒放一份（spinr）：从侧面转到正面、越来越亮，用在全片最后一句。all.sh 渲完 spin 之后跑
B=/dev/shm/isc/b3; for o in ${OR:-h v}; do mkdir -p $B/spinr_$o; for i in $(seq 0 3 174); do ln -sf $(printf "$B/spin_$o/%04d.jpg" $((174 - i))) $(printf "$B/spinr_$o/%04d.jpg" $i); done; done
