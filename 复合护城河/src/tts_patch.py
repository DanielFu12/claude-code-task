"""成片后的局部修补：只重合成改动的几句，不整篇重来（第 10 期起）。
python3 src/tts_patch.py WORK 首句 末句 [N=3]        例：python3 src/tts_patch.py work k2 k3

前提：script.py 里这几句已经改好；WORK/vo/、vo.json、timeline.json 是成片时的版本。
怎么保证听不出接缝：
  1. 带上下文合成：请求文本 = 前一句 + 改动的几句 + 后一句。改动句不是“重新开口”，语调接得上前后文；
  2. 前后两句的文字和原录音一模一样，所以能“同文对比”：新录音里这两句 vs 原录音里这两句，
     比音高（半音）、语速（发声时长比）、响度（dB）、音色（MFCC 均值距离）；
     第一条候选测出音高差后，后面的候选用 voice_settings.pitch 让模型直接在原录音的音高上开口，达标即停（最多 N=3 条）；
  3. 只取中间改动的几句：音高整体移到与原录音一致（PSOLA，≤2 半音），响度对齐；上下文两句丢掉，原录音不动；
  4. 新旧时长差在改动段后面那个停顿里消化（vo.json 的 adv 字段），后面所有句子的时间点不变：
     配乐、重拍、画面时间线都不用动，只重渲改动时间段对应的分块；
  5. 验收：同文对比的残余音高差 ≤1 半音、语速差 ≤4%、音色距离 ≤9；修正后改动段与前后各 10 秒的音高中位差 ≤0.5 半音、
     响度差 ≤0.5 dB；切句检查 0 处。
     不达标 → 退出码 3，不写入（这时再考虑扩大修补范围到整章，或整篇重合成）。
原文件备份在 WORK/vo_patch/backup_<时间>/；每次请求记入 work/tts_usage.tsv。
"""
import sys, os, json, hashlib, subprocess, time, shutil
import numpy as np, soundfile as sf, librosa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, SPEED, BREAK
from tts import synth
from tts_chunks import split_lines, TXT, leak
from tts_single import line_pitch, shift_line

WORK, A, B = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 3
ST_PER_PITCH = 0.9   # voice_settings.pitch 每 1 档约 0.9 半音（第 02 期实测 +6 ≈ +5.4 半音，模型内部升降调，比后期移调干净）
SR = 48000; IDS = [l[0] for l in LINES]; i0, i1 = IDS.index(A), IDS.index(B)
BLOCK = IDS[i0:i1 + 1]; PRE = IDS[i0 - 1] if i0 > 0 else None; POST = IDS[i1 + 1] if i1 + 1 < len(IDS) else None
CTX = [x for x in (PRE, POST) if x]; ALL = ([PRE] if PRE else []) + BLOCK + ([POST] if POST else [])
PD = os.path.join(WORK, 'vo_patch'); os.makedirs(PD, exist_ok=True)
VO = json.load(open(os.path.join(WORK, 'vo.json'))); TL = json.load(open(os.path.join(WORK, 'timeline.json')))
START = {s['id']: s['start'] for s in TL['segs']}


def rd(lid): return sf.read(os.path.join(WORK, 'vo', lid + '.wav'))[0]
def speech(seg, meta): a, b = meta['speech']; return seg[int(a * SR):int(b * SR)]
def db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
def mfcc(x): return librosa.feature.mfcc(y=x.astype(np.float32), sr=SR, n_mfcc=20)[1:].mean(1)


def candidate(k, pitch=0):
    text = ''.join(TXT[i] for i in ALL); vs = {'speed': SPEED}
    if pitch: vs['pitch'] = pitch
    h = hashlib.md5((text + '|%s|patch|%d|p%d' % (SPEED, k, pitch)).encode()).hexdigest()[:12]
    mp3 = os.path.join(PD, h + '.mp3'); js = mp3.replace('.mp3', '.json'); wav = mp3.replace('.mp3', '.wav')
    for _ in range(2):   # 短文本时间戳几乎总是完整；不完整最多再请求一次
        if os.path.exists(js) and sum(len(x[0]) for x in json.load(open(js))) >= 0.97 * len(text): break
        json.dump(synth(text, mp3, tag='patch:%s-%s:%d' % (A, B, k), voice_settings=vs), open(js, 'w'), ensure_ascii=False)
    else: return None
    if not os.path.exists(wav): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', str(SR), wav], check=True)
    y, _ = sf.read(wav); return split_lines(y, SR, json.load(open(js)), ALL)


def compare(parts):
    """上下文句（与原录音同文）逐项对比：音高差（原 − 新，半音）、语速比（新 / 原发声时长）、响度差、音色距离"""
    dp, rr, dl, tm = [], [], [], []
    for c in CTX:
        o = rd(c); n, nm = parts[c]
        dp.append(12 * np.log2(line_pitch(o, SR) / line_pitch(n, SR)))
        rr.append((nm['speech'][1] - nm['speech'][0]) / (VO[c]['speech'][1] - VO[c]['speech'][0]))
        so, sn = speech(o, VO[c]), speech(n, nm); dl.append(db(so) - db(sn)); tm.append(float(np.linalg.norm(mfcc(so) - mfcc(sn))))
    return dict(dp=float(np.mean(dp)), rate=float(np.mean(rr)), dl=float(np.mean(dl)), timbre=float(np.mean(tm)), dp_each=dp)


def neighbours(t0, t1, span=10.0):
    """改动段前后各 span 秒内（不含改动段）的原录音句：音高中位（Hz）与发声响度中位（dB）"""
    ids = [s['id'] for s in TL['segs'] if s['id'] not in BLOCK and (t0 - span <= s['start'] + s['dur'] and s['start'] <= t1 + span)]
    return np.median([line_pitch(rd(i), SR) for i in ids]), np.median([db(speech(rd(i), VO[i])) for i in ids]), ids


if __name__ == '__main__':
    print('修补 %s（上下文：%s）' % (' '.join(BLOCK), ' / '.join(CTX) or '无'))
    # 短段是“刚开口”的状态，往往比长录音同一位置低 2～3 个半音（第 09 期实测 k3：−2.66 半音、−2.56 dB）。
    # 所以第一条只用来测差值，之后的候选让模型直接在原录音的音高上开口（voice_settings.pitch），剩下的不到 1 个半音才交给 PSOLA
    def good(c): return abs(c['dp']) <= 1.0 and abs(c['rate'] - 1) <= 0.04 and c['timbre'] <= 9.0
    cands = {}; pitch = int(os.environ.get('PITCH', '0'))
    for k in range(N):
        try: p = candidate(k, pitch)
        except Exception as e: print('候选 %d 请求失败：%s' % (k, e)); break
        if not p: print('候选 %d 时间戳不完整，跳过' % k); continue
        c = compare(p); c['pitch'] = pitch; cands[k] = (p, c)
        print('候选 %d（pitch %+d）  音高差 %+.2f 半音（%s）  语速比 %.3f  响度差 %+.2f dB  音色距离 %.2f%s' %
              (k, pitch, c['dp'], ' / '.join('%+.2f' % x for x in c['dp_each']), c['rate'], c['dl'], c['timbre'], '  → 达标' if good(c) else ''))
        if good(c): break
        pitch = int(np.clip(round(pitch + c['dp'] / ST_PER_PITCH), -12, 12))
    if not cands: sys.exit('没有可用的候选')
    k = min(cands, key=lambda k: abs(cands[k][1]['dp']) + 10 * abs(cands[k][1]['rate'] - 1) + 0.3 * abs(cands[k][1]['dl']) + 0.1 * cands[k][1]['timbre'])
    parts, c = cands[k]; print('选用候选 %d' % k)
    fail = []
    if abs(c['rate'] - 1) > 0.04: fail.append('语速差 %.1f%% > 4%%' % (100 * abs(c['rate'] - 1)))
    if abs(c['dp']) > 1.0: fail.append('音高差 %.2f 半音 > 1（后期移调只修 1 个半音以内）' % abs(c['dp']))
    if c['timbre'] > 9.0: fail.append('音色距离 %.1f > 9（同一句在不同整篇录音之间多在 4～10）' % c['timbre'])
    # 改动句：整体移调 + 响度对齐（用同文上下文测出的差值）
    new = {}
    for lid in BLOCK:
        seg, meta = parts[lid]
        if abs(c['dp']) > 0.02: seg = shift_line(seg, SR, c['dp'])
        new[lid] = (seg * 10 ** (c['dl'] / 20), meta)
    # 验收：改动段 vs 前后各 10 秒原录音
    t0 = START[BLOCK[0]]; t1 = START[BLOCK[-1]] + VO[BLOCK[-1]]['dur']
    f_nb, l_nb, nb = neighbours(t0, t1)
    f_bl = np.median([line_pitch(new[i][0], SR) for i in BLOCK]); l_bl = np.median([db(speech(*new[i])) for i in BLOCK])
    ds, dd = 12 * np.log2(f_bl / f_nb), l_bl - l_nb
    def cur(i): return new[i] if i in new else (rd(i), VO[i])
    lk = [i for i in BLOCK if leak(cur(i)[0], SR, cur(i)[1]['speech'][0])]
    print('接缝验收：改动段 vs 前后 10 秒（%d 句）音高差 %+.2f 半音、响度差 %+.2f dB；切句 %s' % (len(nb), ds, dd, ' '.join(lk) or '0 处'))
    if abs(ds) > 0.5: fail.append('与前后音高差 %.2f 半音 > 0.5' % abs(ds))
    if abs(dd) > 0.5: fail.append('与前后响度差 %.2f dB > 0.5' % abs(dd))
    if lk: fail.append('切句 ' + ' '.join(lk))
    # 时间：新旧时长差在改动段后面的停顿里消化，后一句起点不变
    last = BLOCK[-1]; d_old = sum(VO[i].get('adv', VO[i]['dur']) for i in BLOCK); d_new = sum(new[i][1]['dur'] for i in BLOCK)
    delta = d_new - d_old; adv = new[last][1]['dur'] - delta; shift = 0.0
    if POST:
        gap = adv - new[last][1]['speech'][1] + BREAK.get(POST, 0.0) + VO[POST]['speech'][0]   # 改动段最后一个字到后一句第一个字
        if gap < 0.35: shift = 0.35 - gap; adv += shift
        print('时长：旧 %.2f 秒 → 新 %.2f 秒（%+.2f）；到后一句的停顿 %.2f 秒%s' % (d_old, d_new, delta, gap + shift,
              '' if not shift else '；停顿不够，后面整体推后 %.2f 秒（需要重跑配乐和后面所有分块）' % shift))
    if fail and not os.environ.get('ACCEPT'):
        print('未达标：' + '；'.join(fail) + '。没有写入。可以扩大修补范围（如整章），或 ACCEPT=1 强制写入', file=sys.stderr); sys.exit(3)
    bk = os.path.join(PD, 'backup_' + time.strftime('%Y%m%d_%H%M%S')); os.makedirs(bk)
    shutil.copy(os.path.join(WORK, 'vo.json'), bk)
    for lid in BLOCK:
        shutil.copy(os.path.join(WORK, 'vo', lid + '.wav'), bk)
        seg, meta = new[lid]; sf.write(os.path.join(WORK, 'vo', lid + '.wav'), seg.astype(np.float32), SR)
        VO[lid] = dict(meta); VO[lid].pop('adv', None)
    if POST: VO[last]['adv'] = round(adv, 5)
    json.dump(VO, open(os.path.join(WORK, 'vo.json'), 'w'), ensure_ascii=False, indent=0)
    t_end = START[POST] if POST and not shift else TL['total']
    print('已写入（备份 %s）。下一步：timeline.py → music.py / mix.py → 只重渲 %.1f–%.1f 秒对应的分块' % (bk, t0, t_end))
