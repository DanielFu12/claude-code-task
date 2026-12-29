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
OUT = 'work_clips'; INFO = 'work/clips.json'; FORCE = os.environ.get('FORCE'); os.makedirs(OUT, exist_ok=True)
META = json.load(open('assets/media/ia_clips.json'))
SRC2 = 'work/src_dl/scout'
END = {}      # 素材里叠化进下一镜头的地方，切点检测认不出，手工给出点
# 裁掉画面里的时间码、台标（比例按实测）
PRE = {'pal41': 'crop=iw*.96:ih*.80:iw*.02:ih*.02,', 'ngf1': 'crop=iw*.92:ih*.68:iw*.04:ih*.03,', 'ngf2': 'crop=iw*.92:ih*.68:iw*.04:ih*.03,', 'kunsan': 'crop=iw*.80:ih*.80:0:0,', 'ame3': 'crop=iw:ih*.58:0:ih*.205,', 'ame1': 'crop=iw:ih*.58:0:ih*.205,'}
REMOTE = {}
OLDN = {'labor', 'pal41', 'ame1', 'ame2', 'ame3', 'machin', 'steelh', 'ngf1', 'ngf2', 'mhands', 'levy'}     # 老影片：测光、去黑边
AR43 = {'ame1', 'ame2', 'ame3', 'machin'}     # 存成窄像素的 4:3 影片
def old(n): return n in OLDN
COL = {'labor', 'ame1', 'ame3'}   # 老彩色片：去偏色；其余老影片转黑白
B3 = '/dev/shm/isc/b3'      # 三维示意动画逐帧图（src/b3/*.py 渲染），隔 2–3 帧一张，这里补成 30 帧/秒
def src_of(n):
    f = [x for d in ('work/src_dl', SRC2) for x in glob.glob(f'{d}/{n}.*') if not x.endswith('.part')]; return f[0]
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
def real(w_, d, I_, x264):
    """补帧只留真正缺的那几帧：渲染过的帧一律用原图（快动作那几段是逐帧渲的），免得光流在快动作上算出重影"""
    from PIL import Image
    w, h, _ = probe(w_); F = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', w_, '-vf', 'scale=96:96', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout, np.uint8).reshape(-1, 96, 96).astype(np.float32); R = {i: np.asarray(Image.open(f'{d}/{i:04d}.jpg').convert('L').resize((96, 96), 2), np.float32) for i in I_[::7]}
    off = min(range(-4, 5), key=lambda k: np.mean([np.abs(F[i + k] - r).mean() for i, r in R.items() if 0 <= i + k < len(F)])); S = set(I_); N = I_[-1] + 1
    a = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', w_, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); b = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '30', '-i', '-'] + x264 + [w_ + '.r.mp4'], stdin=subprocess.PIPE); j = -1; f = None
    for i in range(N):
        while j < min(i + off, len(F) - 1): f = a.stdout.read(w * h * 3); j += 1
        b.stdin.write(np.asarray(Image.open(f'{d}/{i:04d}.jpg').convert('RGB').resize((w, h), 1)).tobytes() if i in S or f is None else f)
    b.stdin.close(); b.wait(); a.stdout.close(); a.wait(); os.replace(w_ + '.r.mp4', w_)
def one(ref):
    k = key(ref); o = f'{OUT}/{k}.mp4'; nd = NEED.get(ref, 5) + 0.5; m = re.match(r'(r:.+|\w+)@([\d.]+)(!?)$', ref); src, t, hard = m[1], float(m[2]), bool(m[3])
    if os.path.exists(o) and not FORCE:
        w, h, d = probe(o); I = json.load(open(INFO)) if os.path.exists(INFO) else {}
        if d >= nd - .62 or I.get(ref, {}).get('full'): return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=I.get(ref, {}).get('full', False))
    try:
        x264 = ['-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p']
        if src.startswith('b3_'):
            d = f'{B3}/{src[3:]}'; I_ = sorted(int(x[:-4]) for x in os.listdir(d) if x.endswith('.jpg')); st = I_[-1] - I_[-2]; w_ = f'work_clips/_{src}.mp4'
            if not os.path.exists(w_):
                lst = f'work_clips/_{src}.txt'; open(lst, 'w').write(''.join(f"file '{d}/{x:04d}.jpg'\nduration {st / 30:.5f}\n" for x in I_ if x % st == 0))
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-vf', f"settb=1/{30 // st if 30 % st == 0 else 30},fps={30 / st:g},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,scale=iw*1.5:-2:flags=lanczos,crop=trunc(iw/2)*2:trunc(ih/2)*2"] + x264 + [w_ + '.p.mp4'], check=True); os.replace(w_ + '.p.mp4', w_)
                real(w_, d, I_, x264)
            D = probe(w_)[2]; t = max(0, min(t, D - 1.0)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', w_, '-t', str(nd)] + x264 + [o + '.p.mp4'], check=True); os.replace(o + '.p.mp4', o); w, h, d = probe(o); return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=t + nd > D)
        if src.startswith('r:') and '/work_clips/' in src and t == 0:         # 往期截好的镜头：只做链接，不重复占盘
            if os.path.lexists(o): os.remove(o)
            os.symlink(os.path.realpath('../' + src[2:]), o); w, h, d = probe(o); return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=True)
        if src.startswith('r:'):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', str(t), '-i', '../' + src[2:], '-t', str(nd), '-vf', "fps=30,scale='min(1920,iw)':-2"] + x264 + [o + '.p.mp4'], check=True); os.replace(o + '.p.mp4', o); w, h, d = probe(o); return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=False)
        if re.match(r'm\d+$', src):
            f = f'work/mx/c{src[1:]}.mp4'; D = probe(f)[2]; t = max(0, min(t, D - nd - .05))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', f'{t:.3f}', '-i', f, '-t', str(nd), '-vf', "fps=30,scale='min(1920,iw)':-2"] + x264 + [o + '.p.mp4'], check=True); os.replace(o + '.p.mp4', o); w, h, d = probe(o); return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=nd > D)
        off = 0; t0 = t
        f = src_of(src)
        W, H, D = probe(f); pre = PRE.get(src, '')
        dei = 'bwdif=deint=interlaced,' if old(src) else ''; s0 = max(t - nd - 1, 0); F = read(f, extra=dei + pre, ss=s0, t=2 * nd + 2.5); n = len(F); C = [0] + ([] if src in ('gear', 'nlathe') else cuts(F)) + [n]; C = [0] + [c for q, c in enumerate(C[1:-1], 1) if c - C[q - 1] > 12] + [n]; p = min((t - s0) * 30, n - 1)
        j = max(q for q, x in enumerate(C) if x <= p + 2); a, b = C[j], C[j + 1]
        if b - a < 30 and j + 2 < len(C): j += 1; a, b = C[j], C[j + 1]
        a += 2 if j else 0; b -= 2 if b < n else 0          # 锚点所在的整镜头
        if ref in END: b = min(b, int((END[ref] - off - s0) * 30))
        L = int(nd * 30); a0 = int(p) if hard else max(a, int(p - L * .3)); full = b - a < L + 6
        if a0 + L > b: a0 = max(a, b - L)
        if hard: a0 = max(a0, int(p))
        b0 = min(b, a0 + L); gr = ''
        if old(src): gr = ',hqdn3d=1.4:1.1:3:3,' + grade(F[a0:b0], 'col' if src in COL else 'bw')
        if src == 'nicer':      # 这部片子整体偏紫：按亮部灰平衡纠正
            X = F[a0:b0:5].reshape(-1, 3).astype(float); y = X.mean(1); g = X[y > np.percentile(y, 60)].mean(0); g = np.clip((g.mean() / g) ** .9, .8, 1.2); g = g * np.array([1.0, 1.03, .97]); gr = f',colorchannelmixer=rr={g[0]:.3f}:gg={g[1]:.3f}:bb={g[2]:.3f}'
        asp = 'scale=trunc(ih*4/3/2)*2:ih,setsar=1,' if src in AR43 else 'scale=trunc(iw*sar/2)*2:ih,setsar=1,'
        # 老影片去掉四周黑边和毛边
        cr = ''
        if old(src):
            P = np.percentile(F[a0:b0:3].max(3), 90, axis=0); ys = np.where(np.percentile(P, 60, axis=1) > 26)[0]; xs = np.where(np.percentile(P, 60, axis=0) > 26)[0]
            y0, y1 = (ys[0] / 120, (ys[-1] + 1) / 120) if len(ys) > 80 else (0, 1); x0, x1 = (xs[0] / 160, (xs[-1] + 1) / 160) if len(xs) > 110 else (0, 1); y0, x0, y1, x1 = min(y0, .12), min(x0, .10), max(y1, .88), max(x1, .90); e = .014
            cr = f'crop=iw*{x1 - x0 - 2 * e:.4f}:ih*{y1 - y0 - 2 * e:.4f}:iw*{x0 + e:.4f}:ih*{y0 + e:.4f},'
        vf = f"{dei}{asp}{pre}{cr}fps=30,scale='min(1920,iw)':-2:flags=lanczos,crop=trunc(iw/2)*2:trunc(ih/2)*2{gr}"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', f'{s0 + a0 / 30:.3f}', '-i', f, '-t', f'{(b0 - a0) / 30:.3f}', '-vf', vf] + x264 + [o + '.p.mp4'], check=True); os.replace(o + '.p.mp4', o)
        w, h, d = probe(o)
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
