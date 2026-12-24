"""大师原声（SOT）切片。两个片源：1994 年股东会录像（带画面）、Kunhardt 访谈（只用声音）。
· 入出点先按本地语音识别定位，再在附近找能量最低的 60ms 切点，淡入淡出；画面与声音同一入点，原速，不变速、不拼接、不改词。
· 裁掉转载水印、烧录字幕与节目条；屏幕上同时给出英文原话与中文翻译。
输出：work_clips/sot_<id>.mp4（含音轨）、WORK/sot/<id>.wav（48k 单声道）、WORK/sot/sot.json（时长与分句时间）
python3 src/cut_sot.py WORK
"""
import os, sys, json, glob, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import SOTS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SD = os.path.join(ROOT, 'work', 'src_dl')
SRCS = {   # 片源: (文件, 文件第 0 秒对应原片的秒数, 画面裁切, 署名, 链接)
    'fcic': (os.path.join(SD, 'fcic.mp3'), 0.0, None, '美国金融危机调查委员会（FCIC）工作人员访谈巴菲特录音，2010-05-26 · 原声', 'https://fcic-static.law.stanford.edu/cdn_media/fcic-audio/2010-05-26%20FCIC%20staff%20audiotape%20of%20interview%20with%20Warren%20Buffett,%20Berkshire%20Hathaway.mp3'),
    'hbo': (os.path.join(SD, 'munger700.wav'), 700.0, None, 'Kunhardt Film Foundation：HBO《Becoming Warren Buffett》芒格访谈 · 原声（只用声音）', 'https://archive.org/details/youtube-F6s2HAzMeL0'),
    'kun': (os.path.join(SD, 'davy.wav'), 1300.0, None, 'Kunhardt Film Foundation 巴菲特访谈 · 原声（只用声音）', 'https://archive.org/details/youtube-ieXLNVwshRU'),
    'cnbc': (os.path.join(SD, 'cnbc.mp4'), 0.0, 'crop=1920:752:0:0', 'CNBC Squawk Box：Becky Quick 专访巴菲特（2026-07-15）· 原声', 'https://www.cnbc.com/2026/07/15/warren-buffett-tells-cnbc-he-initiated-berkshire-hathaways-investment-in-alphabet.html'),
}
BROLL = {}
WORK = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'work')
CLIPS = os.path.join(ROOT, 'work_clips')
SR = 48000


def quiet_point(x, t, span=0.3, win=0.06):
    """t 附近 ±span 内能量最低的 win 窗中心"""
    a, b = int((t - span) * SR), int((t + span) * SR); h = int(win * SR)
    seg = x[a:b]
    e = np.convolve(seg ** 2, np.ones(h) / h, 'valid')
    return (a + int(np.argmin(e)) + h // 2) / SR


def tail_check(sid, y):
    """出点核查（第八期教训）：整段识别会把结尾抢话的主持人吞掉，所以单独识别最后 1.5 秒，
    并看最后 1.2 秒里有没有明显高于讲话人的基频（女声主持人 170–300 Hz）。有问题直接报错，不往下走。"""
    import librosa
    tail = y[-int(1.5 * SR):]
    tmp = os.path.join(WORK, 'sot', f'_tail_{sid}.wav'); sf.write(tmp, tail, SR)
    txt = subprocess.run(['python3', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'asr_en.py'), tmp],
                         capture_output=True, text=True).stdout.strip().split('|')[-1].strip()
    y16 = librosa.resample(y, orig_sr=SR, target_sr=16000)
    f0, _, _ = librosa.pyin(y16, fmin=70, fmax=400, sr=16000, frame_length=1024, hop_length=160)
    body, end = f0[:-120], f0[-120:]
    med = np.nanmedian(body) if np.any(~np.isnan(body)) else 120
    v = end[~np.isnan(end)]; hi = float(np.mean(v > max(170, med * 1.6))) if len(v) else 0.0
    print(f'  出点核查 {sid}：最后 1.5 秒识别为「{txt}」；讲话人基频中位 {med:.0f} Hz，结尾高基频帧占比 {hi:.0%}', flush=True)
    assert hi < 0.25, f'{sid} 结尾疑似混入另一个人的声音（高基频帧 {hi:.0%}），请把出点前移'
    # 残片检查（第二季第六期教训：主持人一声 0.24 秒的“OK”开头是清辅音，基频检测漏掉了）：
    # 最后 0.6 秒里，若在 ≥100ms 的停顿之后又冒出一段声音，就是别人插话或下一句的开头——直接报错
    h = int(0.01 * SR); e = np.array([np.sqrt(np.mean(y[i:i + h] ** 2)) for i in range(len(y) - int(0.6 * SR), len(y) - h, h)])
    db = 20 * np.log10(e + 1e-9); loud = db > max(np.percentile(20 * np.log10(np.abs(y) + 1e-9), 99) - 34, -40)
    gap = 0; frag = False
    for k in range(len(db)):
        if not loud[k]: gap += 1
        elif gap >= 10 and k > 0: frag = True; break
        else: gap = 0
    print(f'  残片检查 {sid}：最后 0.6 秒{"有" if frag else "无"}停顿后的残片', flush=True)
    assert not frag, f'{sid} 出点前 0.6 秒内、停顿之后还有一段声音（疑似别人插话或下一句开头），请把出点前移或用 mute'


if __name__ == '__main__':
    os.makedirs(os.path.join(WORK, 'sot'), exist_ok=True); os.makedirs(CLIPS, exist_ok=True)
    xs = {}
    meta = {}
    for sid, s in SOTS.items():
        SRC, off, crop, _, _ = SRCS[s['src']]
        if SRC not in xs:
            tmp = os.path.join(WORK, 'sot', '_src48_%s.wav' % s['src'])
            if not os.path.exists(tmp):
                subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-t', '800', '-i', SRC, '-vn', '-ac', '1', '-ar', str(SR), tmp], check=True)
            xs[SRC] = sf.read(tmp, dtype='float32')[0]
        x = xs[SRC]
        sp = s.get('span', 0.3)
        a = quiet_point(x, s['in'] - off, sp) if sp > 0 else s['in'] - off
        b = quiet_point(x, s['out'] - off, sp) if sp > 0 else s['out'] - off
        y = x[int(a * SR):int(b * SR)].copy()
        f = int(s.get('fade', 0.12) * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
        sf.write(os.path.join(WORK, 'sot', sid + '.wav'), y, SR)
        # 有声起止（相对切片）
        h = int(0.02 * SR); e = np.array([np.sqrt(np.mean(y[i:i + h] ** 2)) for i in range(0, len(y) - h, h)])
        db = 20 * np.log10(e + 1e-9); on = np.nonzero(db > np.percentile(db, 95) - 30)[0]
        lead, end = on[0] * 0.02, (on[-1] + 1) * 0.02
        # 分句定时：按英文字数比例估计边界，再吸附到最近的停顿（≥80ms 静音）中点
        sil = db < np.percentile(db, 95) - 26; pauses = []; k = 0
        while k < len(sil):
            if sil[k]:
                j = k
                while j + 1 < len(sil) and sil[j + 1]: j += 1
                if (j - k + 1) * 0.02 >= 0.08 and lead < k * 0.02 < end: pauses.append((k + j + 1) / 2 * 0.02)
                k = j + 1
            else: k += 1
        L = [len(e) for e, _ in s['ph']]; cum = np.cumsum(L) / sum(L); bnd = [lead]
        for c in cum[:-1]:
            g = lead + c * (end - lead)
            near = [q for q in pauses if abs(q - g) < 0.7 and q > bnd[-1] + 0.3]
            bnd.append(min(near, key=lambda q: abs(q - g)) if near else g)
        bnd.append(end)
        if 'cuts' in s: bnd = [lead] + list(s['cuts']) + [end]
        phr = [[round(bnd[i], 3), round(bnd[i + 1], 3)] for i in range(len(L))]
        if 'mute' in s:     # 讲话人说完后、出点前混进了别人的声音：mute（原片秒）之后 30ms 淡出、静音；片段长度不变，时间线不动
            m0 = int((s['mute'] - off - a) * SR); fm = int(0.03 * SR)
            y[m0 - fm:m0] *= np.linspace(1, 0, fm); y[m0:] = 0
            sf.write(os.path.join(WORK, 'sot', sid + '.wav'), y, SR)
        af = ['-af', f"afade=t=out:st={s['mute'] - off - a - 0.03:.3f}:d=0.03"] if 'mute' in s else []
        if crop: subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{a:.3f}', '-i', SRC, '-t', f'{b - a:.3f}', '-r', '30',
                        '-vf', crop, '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p',
                        *af, '-c:a', 'aac', '-b:a', '192k', os.path.join(CLIPS, 'sot_' + sid + '.mp4')], check=True)
        meta[sid] = dict(src_in=round(a + off, 3), src_out=round(b + off, 3), len=round(b - a, 3), lead=round(lead, 3), dur=round(end - lead, 3), ph=phr)
        print(sid, meta[sid], flush=True)
        tail_check(sid, y)
    json.dump(meta, open(os.path.join(WORK, 'sot', 'sot.json'), 'w'), ensure_ascii=False, indent=1)
    p = os.path.join(ROOT, 'assets', 'media', 'ia_clips.json')
    m = json.load(open(p)) if os.path.exists(p) else {}
    for sid, v in meta.items():
        _, _, _, nm, url = SRCS[SOTS[sid]['src']]
        m['sot_' + sid] = dict(source=nm, ia=url, start=v['src_in'], dur=v['len'], shot='close', note=' '.join(e for e, _ in SOTS[sid]['ph']))
    json.dump(m, open(p, 'w'), ensure_ascii=False, indent=1)
