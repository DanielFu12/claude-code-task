#!/usr/bin/env bash
# 分块渲染：bash src/render_chunks.sh v|h "块号…" [进程数]；已完成的块（.ok）跳过；改了源码先删对应的 .ok。三维镜头没渲完的块最后再排
cd "$(dirname "$0")/.."; O=$1; PY=src/video.py; PRE=seg; [ "$O" = h ] && { PY=src/video_h.py; PRE=hseg; export ORIENT=h; }
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PY PRE
export NF=$(python3 $PY work nf); export STEP=$(( (NF + 31) / 32 ))
one() { k=$1; [ -f work/$PRE$k.ok ] && return; s=$SECONDS; python3 $PY work chunk $((k*STEP)) $(((k+1)*STEP)) work/$PRE$k.mp4 > work/$PRE$k.log 2>&1 && touch work/$PRE$k.ok; echo "$PRE$k $((SECONDS-s))s"; }
export -f one
echo $2 | tr ' ' '\n' | xargs -P ${3:-2} -I{} bash -c 'one {}'
echo "ALL $O"
