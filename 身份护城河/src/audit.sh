#!/usr/bin/env bash
# 版面审计：bash src/audit.sh v|h [步长秒=0.5] → 分 4 段并行，汇总打印（目标 0 处）
cd "$(dirname "$0")/.."; O=$1; S=${2:-0.5}; PY=src/video.py; [ "$O" = h ] && PY=src/video_h.py; [ "$O" = h ] && export ORIENT=h; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 - "$S" <<'P' > work/audit_ranges.txt
import json; n=12; T=json.load(open('work/hits.json'))['logo'] - 0.5
for i in range(n): print('%.2f %.2f'%(T*i/n,T*(i+1)/n), i)
P
xargs -P ${J:-4} -L 1 sh -c "python3 $PY work audit \$0 \$1 $S work/audit_${O}_\$2.json" < work/audit_ranges.txt
for i in $(seq 0 11); do python3 src/layout_audit.py work/audit_${O}_$i.json; done
