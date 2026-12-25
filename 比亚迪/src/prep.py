"""取镜头：按镜头表（edit.py）里用到的素材引用，从 work/src_dl/ 的原片截成统一的 30fps 片段 work_clips/<key>.mp4。
引用写法：
  片名@t          从 t 秒所在的那一个完整镜头里截（自动找前后切点），锚点落在片段前部；老影片按片段测光、转黑白或去偏色，现代素材不动颜色
  片名@t!         从 t 秒起截，不往前退
  r:路径@s        仓库里前几期已入库的片段
裁切、画面比例见 PRE / AR；片名与年代由 assets/media/ia_clips.json 读出。
python3 src/prep.py ref …       # 不带参数则处理 edit.py 里的全部引用；P=并行数  FORCE=1 重做
"""
import sys, os, json, re, glob, subprocess, concurrent.futures as cf
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = 'work_clips'; INFO = 'work/clips.json'; FORCE = os.environ.get('FORCE'); os.makedirs(OUT, exist_ok=True)
META = json.load(open('assets/media/ia_clips.json'))
END = {'pd_styl@388.6!': 391.6, 'voa_lux@123.3!': 125.05, 'voa_ev@149!': 151.6, 'voa_lux@87.8!': 90.35, 'voa_ev@113.05!': 115.4, 'pd_china72@48.6!': 53, 'voa_argonne@27.2!': 29.4, 'voa_argonne@8.5!': 10.2, 'voa_argonne@135!': 139.6, 'voa_argonne@140!': 143.9, 'voa_argonne@36.5!': 40}                       # 素材里叠化进下一镜头的地方，切点检测认不出，手工给出点
VOA = 'crop=iw:ih*0.865:0:0,'                      # 裁掉右下角台标和字幕带
PRE = {'by_yuan': 'crop=iw*0.86:ih*0.86:0:ih*0.12,', 'by_dolphin': 'crop=iw:ih*0.300:0:ih*0.348,', 'pd_eng': 'crop=iw:ih*0.60:0:ih*0.196,', 'nc_take': 'crop=iw*0.8:ih*0.8:iw*0.1:ih*0.06,', 'nw_weld': 'crop=iw*0.8:ih*0.68:0:ih*0.14,',
       'by_atto': 'crop=iw:ih*0.80:0:ih*0.06,', 'by_u8': 'crop=iw:ih*0.93:0:0,', 'pd_edison': 'crop=1440:1080:240:0,', 'fl_nyc': 'crop=iw:ih*0.94:0:0,'}
AR43 = {'pd_lever', 'pd_autol', 'pd_styl', 'pd_road2', 'pd_junk', 'pd_coney', 'pd_dawn', 'pd_master', 'pd_ford', 'pd_hpark', 'pd_china72', 'pd_hk57', 'pd_batt'}     # 存成窄像素的 4:3 影片
def old(n): return n[:3] in ('pd_', 'dl_')
COL = {'pd_eng', 'pd_styl', 'pd_china72', 'pd_hk57'}   # 老彩色片：去偏色；其余老影片转黑白
def src_of(n):
    f = [x for x in glob.glob(f'work/src_dl/{n}.*') if not x.endswith('.part')]; return f[0]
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
def one(ref):
    k = key(ref); o = f'{OUT}/{k}.mp4'; nd = NEED.get(ref, 5) + 0.5; m = re.match(r'(r:.+|\w+)@([\d.]+)(!?)$', ref); src, t, hard = m[1], float(m[2]), bool(m[3])
    if os.path.exists(o) and not FORCE:
        w, h, d = probe(o); I = json.load(open(INFO)) if os.path.exists(INFO) else {}
        if d >= nd - .62 or I.get(ref, {}).get('full'): return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=I.get(ref, {}).get('full', False))
    try:
        x264 = ['-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p']
        if src.startswith('r:'):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', str(t), '-i', '../' + src[2:], '-t', str(nd), '-vf', 'fps=30'] + x264 + [o], check=True); w, h, d = probe(o); return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, full=False)
        f = src_of(src); W, H, D = probe(f); pre = PRE.get(src, VOA if src.startswith('voa_') else '')
        dei = 'bwdif=deint=interlaced,' if old(src) else ''; s0 = max(t - nd - 1, 0); F = read(f, extra=dei + pre, ss=s0, t=2 * nd + 2.5); n = len(F); C = [0] + cuts(F, 26 if src == 'pd_china72' else 9) + [n]; C = [0] + [c for q, c in enumerate(C[1:-1], 1) if c - C[q - 1] > 12] + [n]; p = min((t - s0) * 30, n - 1)
        j = max(q for q, x in enumerate(C) if x <= p + 2); a, b = C[j], C[j + 1]
        if b - a < 30 and j + 2 < len(C): j += 1; a, b = C[j], C[j + 1]
        a += 2 if j else 0; b -= 2 if b < n else 0          # 锚点所在的整镜头
        if ref in END: b = min(b, int((END[ref] - s0) * 30))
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
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', f'{s0 + a0 / 30:.3f}', '-i', f, '-t', f'{(b0 - a0) / 30:.3f}', '-vf', vf] + x264 + [o], check=True)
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
    json.dump({k: v for k, v in I.items() if 'err' not in v}, open(INFO, 'w'), indent=0, ensure_ascii=False); print(len(refs), 'refs', sum('err' in v for v in I.values()), 'err')
