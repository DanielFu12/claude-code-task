"""取镜头：按镜头表（edit.py）里用到的素材引用，从 work/src_dl/ 的原片截成统一的 30fps 片段 work_clips/<key>.mp4。
引用写法：
  片名@t          从 t 秒所在的那一个完整镜头里截（自动找前后切点），锚点落在片段前部；老影片按片段测光、转黑白或去偏色，现代素材不动颜色
  片名@t!         从 t 秒起截，不往前退
  m编号@s         Mixkit 实拍（work/mx/c编号.mp4，只留了前 10 秒；入点太靠后、不够长时自动往前移）
  r:路径@s        仓库里前几期已截好的片段
裁切、画面比例见 PRE / AR；片名与年代由 assets/media/ia_clips.json 读出。
python3 src/prep.py ref …       # 不带参数则处理 edit.py 里的全部引用；P=并行数  FORCE=1 重做
"""
import sys, os, json, re, glob, subprocess, concurrent.futures as cf
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = 'work_clips'; INFO = 'work/clips.json'; FORCE = os.environ.get('FORCE'); os.makedirs(OUT, exist_ok=True); os.makedirs('/dev/shm/nfm/wc', exist_ok=True)
META = json.load(open('assets/media/ia_clips.json'))
SRC2 = 'work/src_dl/scout'
END = {'colr@1127.9!': 1130.1, }      # 素材里叠化进下一镜头的地方，切点检测认不出，手工给出点
PRE = {'aml2': 'crop=iw*.85:ih*.525:iw*.075:ih*.238,', 'aml': 'crop=iw*.94:ih*.555:iw*.03:ih*.205,', 'dday': 'crop=ih*4/3*.94:ih*.94:(iw-ih*4/3*.94)/2:ih*.03,', 'bulg': 'crop=ih*4/3*.94:ih*.94:(iw-ih*4/3*.94)/2:ih*.03,', 'fork': 'crop=iw*.96:ih*.96,'}
# 直接从 archive.org 按时间点取一小段（页面都标明公有领域），不整部下载
REM = '/dev/shm/nfm/rem'
IA = 'https://archive.org/download/'
REMOTE = dict(aml='American1958/American1958.mpeg', aml2='American1958_2/American1958_2.mpeg', carp='carpet_thats_miles_above/carpet_thats_miles_above.mpeg', allen='allen_carpet/allen_carpet.mpeg', dollar='dollar_store/dollar_store.mpeg',
    fork='gov.dol.osha.vt01760a/gov.dol.osha.vt01760a.mpeg', shopf='Shopping1957/Shopping1957.mpeg', subu='IntheSub1957/IntheSub1957.mpeg', immi='Immigrat1946/Immigrat1946.mpeg', midw1='MidwestH1952/MidwestH1952.mpeg', midw2='MidwestH1952_2/MidwestH1952_2.mpeg',
    colr='ColorHar1956/ColorHar1956.mpeg', once='OnceUpon1956/OnceUpon1956.mpeg', cons='Consumer1960/Consumer1960.mpeg', beef='BeefRing1960/BeefRing1960.mpeg', dday='NPC-15746/NPC-15746.mov', bulg='ARC-39153/ARC-39153.mov',
    dawn1='FromDawn1937/FromDawn1937.mpeg', havei='HaveITol1958/HaveITol1958.mpeg', merch2='Troubles1925_2/Troubles1925_2.mpeg', qc2='quality_control_2/quality_control_2.mpeg', torn='tornado/tornado.mpeg', wood='Woodwork1940/Woodwork1940.mpeg',
    court='BoyinCou1940/BoyinCou1940.mpeg', aml3='American1958_3/American1958_3.mpeg', blackm='BlackMarketi/BlackMarketi.mpeg', aef='gov.dod.dimoc.30165/gov.dod.dimoc.30165.mpeg', bears='nps-video-yell-minute-out-in-it-spring-bears/bf7508a8-1619-4bff-9699-a101fb8e20b81080p.mp4')
MOD = {'fork', 'bears'}; OLDN = set(REMOTE) - MOD
AR43 = OLDN - {'dday', 'bulg', 'aef'}     # 存成窄像素的 4:3 影片
# 本期新找的影片（公有领域 / CC0，出处见 ia_clips.json）
NEW = {'aef', 'dawn1', 'dawn3', 'havei', 'merch2', 'qc2', 'torn', 'park', 'wood', 'court', 'aml3', 'blackm'}
OLDN |= NEW; AR43 |= NEW - {'aef', 'park'}; NEWCOL = {'qc2', 'aml3'}
PRE['aml3'] = PRE['aml']
WC = '/dev/shm/nfm/wc'      # 新截的片段放内存盘，work_clips 里只留链接（磁盘不够）
def put(tmp, o):
    d = f'{WC}/{os.path.basename(o)}'; os.makedirs(WC, exist_ok=True)
    import shutil; shutil.move(tmp, d)
    if os.path.lexists(o): os.remove(o)
    os.symlink(d, o)
def old(n): return n in OLDN
COL = NEWCOL | {'aml', 'aml2', 'carp', 'allen', 'dollar', 'shopf', 'subu', 'midw1', 'midw2', 'colr', 'once', 'beef'}   # 老彩色片：去偏色；其余老影片转黑白
def src_of(n):
    f = [x for d in ('work/src_dl', SRC2) for x in glob.glob(f'{d}/{n}.*') if not x.endswith('.part')]; return f[0]
_sz = {}
def size_len(n):
    """整部影片的字节数与秒数（archive.org 元数据），用来把时间换算成字节位置"""
    if n not in _sz:
        i, f = REMOTE[n].split('/', 1); os.makedirs('work/meta', exist_ok=True); c = f'work/meta/{i}.json'
        if not os.path.exists(c) or os.path.getsize(c) < 200: subprocess.run(['curl', '-s', '-m', '40', '--retry', '5', '-o', c, f'https://archive.org/metadata/{i}/files'], check=True)
        d = json.load(open(c)); d = d.get('result') or d['files']; x = next(q for q in d if q['name'] == f); L = float(next(q['length'] for q in [x] + d if q.get('length') and ':' not in str(q['length']) and abs(float(q['length'])) > 30)); b = f'work/meta/{i}.t0'
        if n not in _sz and f.endswith('.mpeg'):                                          # 有的片子时间戳不从 0 起算：先读开头一小段
            if not os.path.exists(b):
                p = f'work/meta/{i}.{os.getpid()}.{id(d)}.mpg'; subprocess.run(['curl', '-sL', '-m', '60', '--retry', '4', '-r', '0-1500000', '-o', p, IA + REMOTE[n]], check=True)
                v = float(subprocess.run(['ffprobe', '-v', 'quiet', '-show_entries', 'format=start_time', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()); os.remove(p); open(b, 'w').write(str(v))
            L = (L, float(open(b).read()))
        else: L = (L, 0)
        _sz[n] = (int(x['size']),) + L
    return _sz[n]
def remote(n, t, nd):
    """取 [t-前段, t+后段] 存成本地小段；返回 文件、小段起点在原片里的秒数"""
    os.makedirs(REM, exist_ok=True); a = max(t - nd - 2, 0); f = f'{REM}/{n}_{t:g}_{nd:.0f}.mkv'; b = t + nd + 3; g = f + '.part.mkv'
    if os.path.exists(f) and os.path.getsize(f) > 9000: return f, a
    enc = ['-an', '-vf', 'bwdif=deint=interlaced', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '9', g]
    if REMOTE[n].endswith('.mpeg'):                                                       # MPEG-PS 没有索引：按码率换算字节位置，只下这一段，再用自带的时间戳对准
        Z, D, T0 = size_len(n); m = 6; p = f + '.part.mpg'
        for _ in range(4):
            x0, x1 = int(max(a - m, 0) / D * Z), int(min(b + m, D) / D * Z) - 1
            for _k in range(5):
                h = subprocess.run(['curl', '-sL', '-m', '150', '-r', f'{x0}-{x1}', '-w', '%{http_code}', '-o', p, IA + REMOTE[n]], capture_output=True, text=True).stdout
                if h == '206': break
                import time; time.sleep(4 + 5 * _k)
            q = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'json', p], capture_output=True, text=True).stdout)['packets']; P = [float(z['pts_time']) - T0 for z in q if 'pts_time' in z]
            if (min(P) <= a or x0 == 0) and (max(P) >= b or x1 >= Z - 2): break
            m += 14
        s0 = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=start_time', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip() or 0)
        subprocess.run(['ffmpeg', '-v', 'fatal', '-y', '-threads', '2', '-i', p, '-ss', f'{max(a + T0 - s0, 0):.3f}', '-t', f'{b - a:.2f}'] + enc, check=True, timeout=200); os.remove(p); os.replace(g, f); return f, a
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', f'{a:.3f}', '-i', REMOTE[n] if REMOTE[n].startswith('http') else IA + REMOTE[n], '-t', f'{b - a:.2f}'] + enc, check=True, timeout=400); os.replace(g, f)
    return f, a
def year(n): return str(META.get(n, {}).get('year') or '')
try:
    from edit import need; NEED = need()
except Exception as e: print('NEED?', e); NEED = {}
def key(ref): return re.sub(r'[^0-9A-Za-z_.]+', '_', ref.split('/')[-1] if ref.startswith('r:') else ref).strip('_')
def probe(f):
    d = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', f], capture_output=True, text=True).stdout); s = d['streams'][0]; return s['width'], s['height'], float(d['format']['duration'])
def read(f, w=160, h=120, extra='', ss=None, t=None):
    a = ['ffmpeg', '-v', 'error', '-threads', '2'] + (['-ss', f'{ss:.3f}'] if ss is not None else []) + ['-i', f] + (['-t', f'{t:.3f}'] if t else []) + ['-an', '-vf', f'{extra}fps=30,scale={w}:{h},format=rgb24', '-f', 'rawvideo', '-']
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.uint8).reshape(-1, h, w, 3)
def cuts(F, lo=9):
    G = F[:, ::2, ::2].astype(np.float32); D = np.r_[0, np.abs(np.diff(G, axis=0)).mean((1, 2, 3))]
    return [i for i in range(1, len(D)) if D[i] > lo and D[i] > 4.0 * (np.median(D[max(0, i - 12):i + 13]) + 0.5)]
def grade(F, mode):
    """按片段测光：黑白场拉开（限幅）、三通道黑白点部分对齐去偏色、中灰提到合适亮度 → ffmpeg 滤镜串"""
    X = F[::5].reshape(-1, 3).astype(np.float32) / 255
    if mode == 'bw':
        y = X @ (0.3, 0.59, 0.11); lo, hi = np.percentile(y, (1, 99.3)); lo = min(lo, 0.16); hi = max(hi, 0.55); m = np.clip((np.mean(y) - lo) / (hi - lo), 0.05, 0.95); g = float(np.clip(np.log(m) / np.log(0.40), 0.72, 1.55))
        e = f'255*pow(clip((val/255-{lo:.4f})/{hi - lo:.4f},0,1),{1 / g:.3f})'; return f"format=gray,format=gbrp,lutrgb=r='min({e}*1.02+2,255)':g='{e}':b='{e}*0.955'"
    lo = np.percentile(X, 1, axis=0); hi = np.percentile(X, 99.3, axis=0); lo = np.minimum(0.35 * lo.mean() + 0.65 * lo, 0.17); hi = np.maximum(0.45 * hi.mean() + 0.55 * hi, 0.5)
    m = float(np.clip(((X - lo) / (hi - lo)).clip(0, 1).mean(), 0.05, 0.95)); g = float(np.clip(np.log(m) / np.log(0.40), 0.75, 1.6)); ex = [f'255*pow(clip((val/255-{a:.4f})/{b - a:.4f},0,1),{1 / g:.3f})' for a, b in zip(lo, hi)]
    return f"format=gbrp,lutrgb=r='{ex[0]}':g='{ex[1]}':b='{ex[2]}'"
def save(I):
    """先写临时文件再改名：别的线程不会读到半截"""
    with open(INFO + '.tmp', 'w') as f: json.dump({k: v for k, v in I.items() if 'err' not in v}, f, indent=0, ensure_ascii=False)
    os.replace(INFO + '.tmp', INFO)
def one(ref):
    k = key(ref); o = f'{OUT}/{k}.mp4'; nd = NEED.get(ref, 5) + 0.5; m = re.match(r'(r:.+|\w+)@([\d.]+)(!?)$', ref); src, t, hard = m[1], float(m[2]), bool(m[3])
    if os.path.exists(o) and not FORCE:
        w, h, d = probe(o); I = json.load(open(INFO)) if os.path.exists(INFO) else {}
        if d >= nd - .62 or I.get(ref, {}).get('full'): return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=I.get(ref, {}).get('full', False))
    try:
        x264 = ['-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p']
        if src == 'sot_blumkins':                                            # 1994 年股东会录像里这句点名的原画面，与原声同一入出点
            q = json.load(open('work/sot/sot.json'))['blumkins']
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{q['src_in'] - 480:.3f}", '-i', 'work/src_dl/agm1994_480.mp4', '-t', f"{q['len'] + .6:.3f}", '-vf', 'fps=30,crop=1530:610:195:170'] + x264 + [WC + '/' + k + '.p.mp4'], check=True); put(WC + '/' + k + '.p.mp4', o); w, h, d = probe(o); return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=True)
        if src.startswith('r:') and '/work_clips/' in src and t == 0:         # 往期截好的镜头：只做链接，不重复占盘
            if os.path.lexists(o): os.remove(o)
            os.symlink(os.path.realpath('../' + src[2:]), o); w, h, d = probe(o); return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=True)
        if src.startswith('r:'):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', str(t), '-i', '../' + src[2:], '-t', str(nd), '-vf', "fps=30,scale='min(1920,iw)':-2"] + x264 + [WC + '/' + k + '.p.mp4'], check=True); put(WC + '/' + k + '.p.mp4', o); w, h, d = probe(o); return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=False)
        if re.match(r'm\d+$', src):
            f = f'work/mx/c{src[1:]}.mp4'; D = probe(f)[2]; t = max(0, min(t, D - nd - .05))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', f'{t:.3f}', '-i', f, '-t', str(nd), '-vf', "fps=30,scale='min(1920,iw)':-2"] + x264 + [WC + '/' + k + '.p.mp4'], check=True); put(WC + '/' + k + '.p.mp4', o); w, h, d = probe(o); return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=nd > D)
        off = 0; t0 = t
        if src in REMOTE: f, off = remote(src, t, nd); t = t - off
        else: f = src_of(src)
        W, H, D = probe(f); pre = PRE.get(src, '')
        dei = 'bwdif=deint=interlaced,' if old(src) else ''; s0 = max(t - nd - 1, 0); F = read(f, extra=dei + pre, ss=s0, t=2 * nd + 2.5); n = len(F); C = [0] + ([] if src in ('bf_light', 'bf_bulb', 'bf_waves2', 'bf_match', 'bf_nyc2', 'bf_traf') else cuts(F, 26 if src == 'pd_china72' else 9)) + [n]; C = [0] + [c for q, c in enumerate(C[1:-1], 1) if c - C[q - 1] > 12] + [n]; p = min((t - s0) * 30, n - 1)
        j = max(q for q, x in enumerate(C) if x <= p + 2); a, b = C[j], C[j + 1]
        if b - a < 30 and j + 2 < len(C): j += 1; a, b = C[j], C[j + 1]
        a += 2 if j else 0; b -= 2 if b < n else 0          # 锚点所在的整镜头
        if ref in END: b = min(b, int((END[ref] - off - s0) * 30))
        L = int(nd * 30); a0 = int(p) if hard else max(a, int(p - L * .3)); full = b - a < L + 6
        if a0 + L > b: a0 = max(a, b - L)
        if hard: a0 = max(a0, int(p))
        b0 = min(b, a0 + L); gr = ''
        if old(src): gr = ',hqdn3d=1.4:1.1:3:3,' + grade(F[a0:b0], 'col' if src in COL else 'bw')
        asp = 'scale=trunc(ih*4/3/2)*2:ih,setsar=1,' if src in AR43 or src.startswith('dl_') else 'scale=trunc(iw*sar/2)*2:ih,setsar=1,'
        # 老影片去掉四周黑边和毛边
        cr = ''
        if old(src) and src != 'pd_edison':
            P = np.percentile(F[a0:b0:3].max(3), 90, axis=0); ys = np.where(np.percentile(P, 60, axis=1) > 26)[0]; xs = np.where(np.percentile(P, 60, axis=0) > 26)[0]
            y0, y1 = (ys[0] / 120, (ys[-1] + 1) / 120) if len(ys) > 80 else (0, 1); x0, x1 = (xs[0] / 160, (xs[-1] + 1) / 160) if len(xs) > 110 else (0, 1); y0, x0, y1, x1 = min(y0, .12), min(x0, .10), max(y1, .88), max(x1, .90); e = .014
            cr = f'crop=iw*{x1 - x0 - 2 * e:.4f}:ih*{y1 - y0 - 2 * e:.4f}:iw*{x0 + e:.4f}:ih*{y0 + e:.4f},'
        vf = f"{dei}{asp}{pre}{cr}fps=30,scale='min(1920,iw)':-2:flags=lanczos,crop=trunc(iw/2)*2:trunc(ih/2)*2{gr}"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', f'{s0 + a0 / 30:.3f}', '-i', f, '-t', f'{(b0 - a0) / 30:.3f}', '-vf', vf] + x264 + [WC + '/' + k + '.p.mp4'], check=True); put(WC + '/' + k + '.p.mp4', o)
        w, h, d = probe(o)
        if src in REMOTE and not os.environ.get('KEEP'): os.remove(f)          # 截好就删中间件，省磁盘
        if d < .8: raise ValueError(f'只切出 {d:.2f} 秒：! 入点落在镜头切换之前')
        return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=bool(full))
    except Exception as e: return ref, dict(err=repr(e)[:300])
if __name__ == '__main__':
    refs = sys.argv[1:]
    if not refs:
        from edit import all_refs; refs = all_refs()
    I = json.load(open(INFO)) if os.path.exists(INFO) else {}
    with cf.ThreadPoolExecutor(int(os.environ.get('P', 4))) as ex:
        for r in ex.map(one, refs):
            I[r[0]] = r[1]
            if 'err' in r[1]: print(r, flush=True)
            if len(I) % 10 == 0: save(I)
    save(I); print(len(refs), 'refs', sum('err' in v for v in I.values()), 'err')
