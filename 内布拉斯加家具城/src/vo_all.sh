# 旁白：对齐切句 → 修时间戳 → 时间线 → 三项自检
set -e
python3 src/voice_build.py work > work/build.log 2>&1; grep -E "failures|句首" work/build.log
cp work/vo/vo.json work/vo/vo_raw.json; python3 src/fix_ct.py work; python3 src/timeline.py work | cat | head -40 | grep total
A=$(ls -d ../比亚迪/work/asr/*paraformer* | head -1); ASR_DIR=$A python3 src/check_vo.py work > work/check_vo.txt 2>&1 & python3 src/scan_filler.py work > work/filler.txt 2>&1 & python3 src/voice_check.py work > work/vcheck.txt 2>&1 & wait
tail -1 work/check_vo.txt; cat work/filler.txt; tail -5 work/vcheck.txt
