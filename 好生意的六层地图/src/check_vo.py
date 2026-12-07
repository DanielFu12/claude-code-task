"""逐章语音识别核对：录音 vs 脚本（找漏读、错读）。python3 src/check_vo.py WORK"""
import sys, os, json, difflib, re
from faster_whisper import WhisperModel
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import ORDER
m = WhisperModel('small', device='cpu', compute_type='int8')
norm = lambda s: re.sub(r'[^\w]', '', s)
for k in (sys.argv[2:] or ORDER):
    ref = json.load(open(f'{sys.argv[1]}/vo/{k}.json'))['text']
    import soundfile as sf, librosa; y = librosa.resample(sf.read(f'{sys.argv[1]}/vo/{k}.wav', dtype='float32')[0], orig_sr=48000, target_sr=16000)
    segs, _ = m.transcribe(y, language='zh', initial_prompt='以下是普通话的句子，Costco，巴菲特，芒格。')
    hyp = ''.join(s.text for s in segs)
    a, b = norm(ref), norm(hyp)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    print(f'== {k} ratio {sm.ratio():.3f}')
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != 'equal': print(f'  {op:7s} ref「{a[max(0,i1-4):i2+4]}」 asr「{b[max(0,j1-4):j2+4]}」')
