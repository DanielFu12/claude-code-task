"""整篇一次合成（单条录音，没有任何接缝）+ 逐条择优、达标即停 + 只修残余的小幅音高漂移。
为什么整篇一次合成：语流最自然、全片是同一次“表演”，音色前后一致（第 02 期起用户确认）。
Seed-TTS 长录音可能越讲越“紧”（音高上爬），每条漂移程度不同，所以要择优；但不再一次合成 12 条（第 10 期起）：
  1. 一条一条合成（同音色、同语速，按候选号缓存；网络报错之外不重试）；
  2. 逐字时间戳不完整时不重新合成——音频本身是完整的，用 align_dtw 补全时间戳（参考录音每期只合成一次）；
  3. 每条按逐字时间戳切句、逐句测音高，算“修正后预估残余”、原始漂移、谐噪比起伏、切句检查；
     全部达标就停（门槛：残余 ≤ OK=0.8 半音、原始 60 秒窗范围 ≤ RAWMAX=5 半音、HNR 每分钟起伏 ≤ 2.5 dB、切句 0 处），
     最多 MAXN 条（默认 6）。都不达标：按综合分输出最好的一条，并以退出码 3 停下等人确认（ACCEPT=1 重跑即接受，不再合成）；
  4. 残余漂移逐句 PSOLA 修正（≤CAP=2 半音）；响度慢速拉平（±LCAP dB）；
  5. 输出 WORK/vo/<id>.wav、WORK/vo.json、WORK/vo_report.json，另出一条干声试听 WORK/旁白试听.mp3（交给用户通听，不再消耗额度）。
python3 src/tts_single.py WORK [MAXN=6]       NOSYN=1：只用缓存，不发请求
"""
import sys, os, json, hashlib, subprocess
import numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, SPEED, BREAK
from tts import synth
from tts_chunks import split_lines, TXT, leak, WIDS

WORK = sys.argv[1]; MAXN = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 6
VO = os.path.join(WORK, 'vo'); TK = os.path.join(WORK, 'vo_takes'); os.makedirs(VO, exist_ok=True); os.makedirs(TK, exist_ok=True)
KC = float(os.environ.get('KC', '1.0')); CAP = float(os.environ.get('CAP', '2.0'))
OK = float(os.environ.get('OK', '0.8')); RAWMAX = float(os.environ.get('RAWMAX', '5.0')); HNRMAX = float(os.environ.get('HNRMAX', '2.5'))
SR = 48000; IDS = [l[0] for l in LINES]; ALL = WIDS + IDS; TEXT = ''.join(TXT[i] for i in ALL)   # WIDS：热身段，合成后丢掉


_REFS = {}


def dtw_fill(mp3, js, words):
    """时间戳不完整：用逐句参考录音 + DTW 补全（align_dtw.py），原时间戳另存 .partial.json"""
    import align_dtw, librosa
    if not _REFS:
        for lid in ALL:
            m, w = align_dtw.ref_line(lid); _REFS[lid] = (librosa.load(m, sr=align_dtw.SR, mono=True)[0], w)
    full, _ = align_dtw.align_take(mp3, _REFS, words); c = align_dtw.check(words, full)
    json.dump(words, open(mp3.replace('.mp3', '.partial.json'), 'w'), ensure_ascii=False); json.dump(full, open(js, 'w'), ensure_ascii=False)
    print('  时间戳 DTW 补全：服务给了 %d/%d 字%s' % (sum(len(x[0]) for x in words), len(TEXT),
          '；对照 %d 字，中位误差 %.3f 秒，95%% %.3f 秒' % c[:3] if c else ''), file=sys.stderr)
    return full


def take(k):
    h = hashlib.md5((TEXT + '|%s|full|%d' % (SPEED, k)).encode()).hexdigest()[:12]
    mp3 = os.path.join(TK, h + '.mp3'); js = mp3.replace('.mp3', '.json'); wav = mp3.replace('.mp3', '.wav')
    def dur():
        return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3],
                                    capture_output=True, text=True).stdout or 0)
    if not (os.path.exists(js) and os.path.exists(mp3)):
        if os.environ.get('NOSYN'): return None
        try: json.dump(synth(TEXT, mp3, tag='full:%d' % k, voice_settings={'speed': SPEED}), open(js, 'w'), ensure_ascii=False)
        except Exception as e: print('take %d 请求失败：%s' % (k, e), file=sys.stderr); return None
    if dur() < len(TEXT) / 9.0:
        print('take %d 音频被截断（%.0f 秒），跳过' % (k, dur()), file=sys.stderr); return None
    words = json.load(open(js))
    if sum(len(x[0]) for x in words) < 0.97 * len(TEXT): words = dtw_fill(mp3, js, words)
    if not os.path.exists(wav): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', str(SR), wav], check=True)
    return wav, words


def leaks(parts):
    """切句检查（与 voice_qc_single 共用 tts_chunks.leak）"""
    return [lid for lid in IDS[1:] if leak(parts[lid][0], SR, parts[lid][1]['speech'][0])]


def line_pitch(seg, sr):
    """逐句音高：自相关法（70–260 Hz），取 20–80 分位之间的几何平均。
    （原来的 cc 法 + 中位数在对照测试里不可靠：整句移 −2 半音，测出来却是 +0.6）"""
    p = call(parselmouth.Sound(seg, sr), 'To Pitch', 0.01, 70, 260).selected_array['frequency']; p = p[p > 0]
    if len(p) < 10: return np.nan
    lo, hi = np.percentile(p, [20, 80]); return float(np.exp(np.mean(np.log(p[(p >= lo) & (p <= hi)]))))


def analyse(wav, words):
    # 分析（逐句音高、响度 → 修正量）沿用原切点，fix_tail 只改输出切点：修好一处切句，不牵动整篇的修正量
    y, sr = sf.read(wav); parts = split_lines(y, sr, words, ALL, fix=False)
    t0_ = sum(parts[w][1]['dur'] for w in WIDS); t = t0_; rows = []
    for lid in IDS:
        seg, meta = parts[lid]; rows.append((t + meta['dur'] / 2, line_pitch(seg, sr), float(np.sqrt(np.mean(seg ** 2)) + 1e-9))); t += meta['dur']
    T = np.array([r[0] for r in rows]); F = np.array([r[1] for r in rows]); R = np.array([r[2] for r in rows])
    st = 12 * np.log2(F / np.nanmedian(F))
    win = [np.nanmedian(st[(T >= a) & (T < a + 60)]) for a in np.arange(t0_, T[-1] - 20, 30)]
    ok = np.isfinite(st); slope = np.polyfit(T[ok] / 60, st[ok], 1)[0]
    snd = parselmouth.Sound(y, sr); dur = snd.duration
    hnr = [call(call(snd.extract_part(a, min(a + 60, dur)), 'To Harmonicity (cc)', 0.01, 75, 0.1, 1.0), 'Get mean', 0, 0) for a in np.arange(t0_, dur - 20, 60)]
    return dict(parts=parts, T=T, st=st, rms=R, range=float(np.nanmax(win) - np.nanmin(win)), slope=float(slope), hnr=hnr, f0=float(np.nanmedian(F)), dur=dur)


def smooth_correct(y, sr, T, st, k=0.9, cap=1.5):
    """按逐句音高的慢趋势（±40 秒滑动中位数）做 PSOLA 修正，单点修正量限制在 cap 个半音以内"""
    WN = float(os.environ.get('WIN', '40')); tr = np.array([np.nanmedian(st[(T >= x - WN) & (T <= x + WN)]) for x in T])
    corr = np.clip(-k * tr, -cap, cap)
    snd = parselmouth.Sound(y, sr); man = call(snd, 'To Manipulation', 0.01, 60, 300); pt = call(man, 'Extract pitch tier')
    n = call(pt, 'Get number of points'); pts = [(call(pt, 'Get time from index', i), call(pt, 'Get value at index', i)) for i in range(1, n + 1)]
    call(pt, 'Remove points between', 0, snd.duration + 1)
    for tt, f in pts: call(pt, 'Add point', tt, f * 2 ** (np.interp(tt, T, corr) / 12))
    call([man, pt], 'Replace pitch tier'); z = call(man, 'Get resynthesis (overlap-add)').values[0]
    return z * (np.sqrt(np.mean(y ** 2)) / (np.sqrt(np.mean(z ** 2)) + 1e-12)), float(np.max(np.abs(corr)))


def shift_line(y, sr, d):
    """一句话整体移 d 个半音（PSOLA，保持时长与响度）"""
    snd = parselmouth.Sound(y, sr); man = call(snd, 'To Manipulation', 0.01, 60, 300); pt = call(man, 'Extract pitch tier')
    call(pt, 'Multiply frequencies', 0, snd.duration + 1, 2 ** (d / 12))
    call([man, pt], 'Replace pitch tier'); z = call(man, 'Get resynthesis (overlap-add)').values[0]
    z = z[:len(y)] if len(z) >= len(y) else np.pad(z, (0, len(y) - len(z)))
    return z * (np.sqrt(np.mean(y ** 2)) / (np.sqrt(np.mean(z ** 2)) + 1e-12))


def resid(a):
    # 预估修正后的残余：逐句音高加上（受 CAP 限制的）趋势修正量，再算 60 秒窗范围
    WN = float(os.environ.get('WIN', '40')); T_, st_ = a['T'], a['st']
    tr = np.array([np.nanmedian(st_[(T_ >= x - WN) & (T_ <= x + WN)]) for x in T_]); z = st_ + np.clip(-KC * tr, -CAP, CAP)
    w = [np.nanmedian(z[(T_ >= q) & (T_ < q + 60)]) for q in np.arange(T_[0], T_[-1] - 20, 30)]
    return float(np.nanmax(w) - np.nanmin(w))


if __name__ == '__main__':
    tried = {}; best = None
    for k in range(MAXN):
        t = take(k)
        if not t: continue
        wav, words = t; a = analyse(wav, words); y_, _ = sf.read(wav)
        lk = leaks(split_lines(y_, SR, words, ALL)); r = resid(a); hs = max(a['hnr']) - min(a['hnr'])
        a.update(resid=r, hs=hs, leaks=lk); tried[k] = (t, a)
        ok = r <= OK and a['range'] <= RAWMAX and hs <= HNRMAX and not lk
        print('take %d  时长 %5.1fs  音高中位 %5.1f Hz  原始范围 %.2f 半音  斜率 %+.2f 半音/分  修正后预估 %.2f 半音  HNR 起伏 %.1f dB  切句 %s  → %s' %
              (k, a['dur'], a['f0'], a['range'], a['slope'], r, hs, ' '.join(lk) or '0 处', '达标，停止合成' if ok else '未达标'), flush=True)
        if ok: best = k; break
    if not tried: sys.exit('没有可用的录音（全部请求失败或被截断）')
    strict_fail = best is None
    if strict_fail:
        best = min(tried, key=lambda k: tried[k][1]['resid'] + 0.3 * tried[k][1]['range'] / 4 + 0.4 * tried[k][1]['hs'] + 5 * len(tried[k][1]['leaks']))
        print('%d 条都未达标，先按综合分输出 take %d' % (len(tried), best))
    print('选用 take %d（共合成 / 读取 %d 条）' % (best, len(tried)))
    (wav, words), a = tried[best]; y, sr = sf.read(wav)
    # 残余漂移：按逐句音高的慢趋势算出每句的修正量（≤CAP 半音），切句后逐句 PSOLA 移调
    # （整条近 10 分钟的录音一次做 Manipulation，后段的修正会失效，所以逐句做）
    WN = float(os.environ.get('WIN', '40'))
    tr = np.array([np.nanmedian(a['st'][(a['T'] >= x - WN) & (a['T'] <= x + WN)]) for x in a['T']])
    corr = np.clip(-KC * tr, -CAP, CAP) if a['range'] > 1.0 else np.zeros(len(IDS))
    print('残余漂移修正：最大 %.2f 半音' % float(np.max(np.abs(corr))))
    # 响度慢速拉平：逐句 RMS 的 ±40 秒趋势，修正限制在 ±LCAP dB（纯增益，不动音色）
    db = 20 * np.log10(a['rms']); trd = np.array([np.median(db[(a['T'] >= x - 40) & (a['T'] <= x + 40)]) for x in a['T']])
    LC = float(os.environ.get('LCAP', '2')); g = np.clip(np.median(db) - trd, -LC, LC)
    tt = np.arange(len(y)) / sr; y = y * 10 ** (np.interp(tt, a['T'], g) / 20)
    parts = split_lines(y, sr, words, ALL); vo = {}; listen = []
    for i, lid in enumerate(IDS):
        seg, meta = parts[lid]
        if abs(corr[i]) > 0.02: seg = shift_line(seg, sr, corr[i])
        sf.write(os.path.join(VO, lid + '.wav'), seg.astype(np.float32), sr); vo[lid] = meta
        listen += [np.zeros(int(BREAK.get(lid, 0.0) * sr)), seg]
    json.dump(vo, open(os.path.join(WORK, 'vo.json'), 'w'), ensure_ascii=False, indent=0)
    json.dump(dict(mode='single', take=best, tried=len(tried), report=[[0, IDS[0], IDS[-1], best]]),
              open(os.path.join(WORK, 'vo_report.json'), 'w'), ensure_ascii=False)
    lw = os.path.join(WORK, 'listen.wav'); sf.write(lw, np.concatenate(listen).astype(np.float32), sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lw, '-ac', '1', '-b:a', '96k', os.path.join(WORK, '旁白试听.mp3')], check=True); os.remove(lw)
    print('take %d：%.1f 秒，%d 字，%.2f 字/秒；干声试听 %s' % (best, len(y) / sr, len(TEXT), len(TEXT) / (len(y) / sr), os.path.join(WORK, '旁白试听.mp3')))
    if strict_fail and not os.environ.get('ACCEPT'):
        print('未达标：请先听试听版。可以接受就 ACCEPT=1 重跑（只读缓存，不再合成）；否则 MAXN=8 再合成两条', file=sys.stderr); sys.exit(3)
