"""开头音色偏移的修补：先念一段“热身”正文，再念开头，热身部分丢掉（第 14 期起）。
python3 src/tts_open.py WORK 热身首句 热身末句 开头末句 [pitch=0] [k=0]      例：python3 src/tts_open.py work b1 b9 p6 1 0
只合成并输出 WORK/vo_open/<k>_p<pitch>_s<语速>/ 下的逐句 wav + meta.json，不改 WORK/vo；是否采用由 timbre_qc.py 的声纹数据和人耳决定。
长录音头 1–2 分钟是“刚开口”的状态：音更低、声纹与主体相似度只有 0.78–0.86（主体 0.93–0.95），移调和均衡都救不回来。"""
import sys, os, json, hashlib, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, SPEED as S0
from tts import synth
from tts_chunks import split_lines, TXT, leak
from tts_single import line_pitch
SR = 48000


def run(WORK, w0, w1, last, pitch=0, k=0):
    SPEED = float(os.environ.get('OPEN_SPEED', S0))   # 热身后开头往往比正文快 5%～10%，可单独放慢
    IDS = [l[0] for l in LINES]; warm = IDS[IDS.index(w0):IDS.index(w1) + 1]; blk = IDS[:IDS.index(last) + 1]; post = [IDS[IDS.index(last) + 1]]
    ALL = warm + blk + post; text = ''.join(TXT[i] for i in ALL); vs = {'speed': SPEED}
    if pitch: vs['pitch'] = pitch
    out = os.path.join(WORK, 'vo_open', '%d_p%d_s%g' % (k, pitch, SPEED)); os.makedirs(out, exist_ok=True)
    mp3, js, wav = (os.path.join(out, 'take.' + e) for e in ('mp3', 'json', 'wav'))
    if not os.path.exists(js): json.dump(synth(text, mp3, tag='open:%d' % k, voice_settings=vs), open(js, 'w'), ensure_ascii=False)
    if not os.path.exists(wav): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', str(SR), wav], check=True)
    words = json.load(open(js)); n = sum(len(x[0]) for x in words); y, _ = sf.read(wav)
    print('候选 %d（pitch %+d）：%d 字请求，时间戳 %d 字，%.1f 秒' % (k, pitch, len(text), n, len(y) / SR))
    if n < 0.97 * len(text): print('时间戳不完整'); return None
    parts = split_lines(y, SR, words, ALL); meta = {}
    for i in ALL: sf.write(os.path.join(out, i + '.wav'), parts[i][0].astype(np.float32), SR); meta[i] = parts[i][1]
    json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'), ensure_ascii=False)
    old = lambda i: sf.read(os.path.join(WORK, 'vo', i + '.wav'))[0]
    dp = [12 * np.log2(line_pitch(old(i), SR) / line_pitch(parts[i][0], SR)) for i in warm + post]
    print('热身句同文音高差（成品 − 新）：' + ' '.join('%s%+.2f' % x for x in zip(warm + post, dp)), ' 中位 %+.2f' % np.median(dp))
    print('新开头逐句音高 Hz：' + ' '.join('%s %.0f' % (i, line_pitch(parts[i][0], SR)) for i in blk), ' 切句问题：', [i for i in blk if leak(parts[i][0], SR, parts[i][1]['speech'][0])])
    return out


if __name__ == '__main__':
    a = sys.argv; run(a[1], a[2], a[3], a[4], int(a[5]) if len(a) > 5 else 0, int(a[6]) if len(a) > 6 else 0)
