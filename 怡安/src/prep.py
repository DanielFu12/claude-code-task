"""取镜头：按镜头表（edit.py）里用到的素材引用，从来源截成统一的 30fps 镜头片段 work_clips/<key>.mp4，并做同年代统一调色。
引用写法：
  film@t          archive.org 公有领域影片（FILMS），t = 初筛版里的锚点秒；自动取包含锚点的那一个完整镜头（shots.py 的切点），
                  从码率最高的原件截取，去隔行、裁黑边、按片段测光调色
  film@t+n        锚点镜头太长时，从锚点起取 n 秒
  mID@s           Mixkit 免许可费实拍（work/mx/cID.mp4）从 s 秒起
  r:路径@s        仓库里前几期已入库 / 已截好的片段
python3 src/prep.py ref …       # 不带参数则处理 edit.py 里的全部引用
"""
import sys, os, json, re, subprocess, urllib.parse, concurrent.futures as cf
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
IA = 'https://archive.org/download/'
FILMS = {    # 简称: (标识/文件, 片名年份, 调色模式)
    'trade51': ('Introduc1951/Introduc1951.mpeg', 'Introduction to Foreign Trade, 1951', 'bw'),
    'london20': ('SeeingLo1920/SeeingLo1920.mpeg', 'Seeing London, 1920s', 'bw'),
    'chi31': ('6233_HM_On_Location_at_Walters_and_Helens_and_Looping_Chicagos_Loop_01_10_30_10/6233_HM_On_Location_at_Walters_and_Helens_and_Looping_Chicagos_Loop_01_10_30_10.m4v', "Looping Chicago's Loop（家庭录影）, 1931", 'bw'),
    'lifeins': ('LifeInsu1948/LifeInsu1948.mpeg', 'Life Insurance Occupations, 1948', 'bw'),
    'firedyn': ('more_dangerous_then_dynamite/more_dangerous_then_dynamite.mpeg', 'More Dangerous Than Dynamite, 1941', 'bw'),
    'berkfire': ('berkeley_fire/berkeley_fire.mpeg', 'Berkeley Fire, 1923', 'bw'),
    'telegram': ('Telegram1956/Telegram1956.mpeg', 'Telegram for America, 1956', 'bw'),
    'nyse62': ('The_Lady_and_the_Stock_Exchange/The_Lady_and_the_Stock_Exchange_master.intros.mov', 'The Lady and the Stock Exchange, 1962', 'col'),
    'dataproc': ('0766_Data_Processing_Division_M05911_22_00_58_00/0766_Data_Processing_Division_M05911_22_00_58_00.m4v', 'Data Processing Division, 1970s', 'col'),
    'clock43': ('Conquerb1943/Conquerb1943.mpeg', 'Conquer by the Clock, 1943', 'bw'),
    'thorne': ('TraderTh1956/TraderTh1956.mpeg', 'Trader Thorne, 1956', 'bw'),
    'andrew': ('nps-video-ever-reflecting-on-hurricane-andrew/04a47952-2e9b-4dde-a4a3-fd9c0a7fe3461080p.mp4', 'Ever Reflecting on Hurricane Andrew（美国国家公园管理局）, 1992', 'col'),
}
PRE = {'andrew': 'crop=804:604:560:238,'}         # 画面缩在 1920×1080 正中，先裁出来
FORCE = os.environ.get('FORCE'); OUT = 'work_clips'; os.makedirs(OUT, exist_ok=True)
INFO = 'work/clips.json'
try:
    from edit import need; NEED = need()
except Exception as e: print('NEED?', e); NEED = {}


def key(ref): return re.sub(r'[^0-9A-Za-z_.]+', '_', ref.split('/')[-1] if ref.startswith('r:') else ref).strip('_')


def probe(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,avg_frame_rate,nb_frames:format=duration', '-of', 'json', f], capture_output=True, text=True).stdout
    d = json.loads(r); s = d['streams'][0]; return s['width'], s['height'], float(d['format']['duration'])


def read(f, w=160, h=120, extra=''):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'{extra}scale={w}:{h},format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def cuts(F):
    G = F[:, ::2, ::2].astype(np.float32); D = np.r_[0, np.abs(np.diff(G, axis=0)).mean((1, 2, 3))]
    return [i for i in range(1, len(D)) if D[i] > 9 and D[i] > 4.0 * (np.median(D[max(0, i - 12):i + 13]) + 0.5)]


def grade(F, mode):
    """按片段测光：黑白场拉开（限幅）、三通道黑白点部分对齐去偏色、中灰提到合适亮度 → ffmpeg 滤镜串"""
    X = F[::5].reshape(-1, 3).astype(np.float32) / 255
    if mode == 'bw':
        y = X @ (0.3, 0.59, 0.11); lo, hi = np.percentile(y, (1, 99.3))
        lo = min(lo, 0.16); hi = max(hi, 0.55); m = np.clip((np.mean(y) - lo) / (hi - lo), 0.05, 0.95)
        g = float(np.clip(np.log(m) / np.log(0.40), 0.72, 1.55))
        e = f'255*pow(clip((val/255-{lo:.4f})/{hi - lo:.4f},0,1),{1 / g:.3f})'; return f"format=gray,format=gbrp,lutrgb=r='min({e}*1.02+2,255)':g='{e}':b='{e}*0.955'"
    lo = np.percentile(X, 1, axis=0); hi = np.percentile(X, 99.3, axis=0)
    lo = np.minimum(0.35 * lo.mean() + 0.65 * lo, 0.17); hi = np.maximum(0.45 * hi.mean() + 0.55 * hi, 0.5)
    m = float(np.clip(((X - lo) / (hi - lo)).clip(0, 1).mean(), 0.05, 0.95)); g = float(np.clip(np.log(m) / np.log(0.40), 0.75, 1.6))
    ex = [f'255*pow(clip((val/255-{a:.4f})/{b - a:.4f},0,1),{1 / g:.3f})' for a, b in zip(lo, hi)]
    return f"format=gbrp,lutrgb=r='{ex[0]}':g='{ex[1]}':b='{ex[2]}'"


def url_of(name):
    p = FILMS[name][0]
    if p.startswith('local:'): return f'work/src_dl/scout/{p[6:]}.mp4'
    return IA + urllib.parse.quote(p)




def one(ref):
    k = key(ref); o = f'{OUT}/{k}.mp4'
    if os.path.exists(o) and not FORCE:
        w, h, d = probe(o); src = ref.split('@')[0]; return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, **({'film': FILMS[src][1]} if src in FILMS else {}))
    tmp = f'work/t/{k}.mkv'; x264 = ['-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p']
    try:
        m = re.match(r'(r:.+|m\d+|\w+)@([\d.]+)(?:\+([\d.]+))?$', ref); src, t, ln = m[1], float(m[2]), float(m[3] or 0)
        if src.startswith('r:') or re.match(r'm\d+$', src):
            f = '../' + src[2:] if src.startswith('r:') else f'work/mx/c{src[1:]}.mp4'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', str(t), '-i', f, '-t', str(ln or NEED.get(ref, 6) + 0.4), '-vf', 'fps=30'] + x264 + [o], check=True)
            w, h, d = probe(o); return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src)
        C = json.load(open(f'work/shots/{src}.json')); i = max(j for j, c in enumerate(C) if c <= t); a, b = C[i], C[i + 1]
        if ln: a, b = max(a, t), min(b, t + ln)
        nd = NEED.get(ref, 5) + 0.5                                  # 只截需要的长度，锚点落在前三分之一
        if b - a > nd + 0.8: a = max(a, min(t - nd * 0.33, b - nd - 0.4)); b = min(b, a + nd)
        mid = min(max(t, a + 0.7), b - 0.7) if b - a > 1.5 else (a + b) / 2
        s0 = max(a - 0.7, 0); mode = FILMS[src][2]
        u = url_of(src)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', f'{s0:.3f}', '-i', u, '-t', f'{b - a + 1.4:.3f}', '-an', '-vf', PRE.get(src, '') + 'bwdif=deint=interlaced,scale=iw*sar:ih,setsar=1,' + ('scale=1024:-2,' if src == 'nyse62' else '') + 'fps=30', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '8', tmp], check=True, timeout=240)
        F = read(tmp); c = [0] + cuts(F) + [len(F)]
        p = (mid - s0) * 30; j = max(q for q, x in enumerate(c) if x <= p); i0, i1 = c[j], c[min(j + 1, len(c) - 1)]
        if ln: i0, i1 = max(i0, int((a - s0) * 30)), min(i1, int((b - s0) * 30) + 6)
        i0 += 3 if j > 0 else max(0, int((a - s0) * 30) - 6); i1 -= 3
        # 黑边：整段平均亮度低于 10 的行列
        M = F[i0:i1].max(0).max(2) if i1 - i0 > 3 else F.max(0).max(2)
        P = np.percentile(F[i0:i1:3].max(3), 90, axis=0)
        ys = np.where(np.percentile(P, 60, axis=1) > 26)[0]; xs = np.where(np.percentile(P, 60, axis=0) > 26)[0]
        y0, y1 = (ys[0] / 120, (ys[-1] + 1) / 120) if len(ys) > 80 else (0, 1); x0, x1 = (xs[0] / 160, (xs[-1] + 1) / 160) if len(xs) > 110 else (0, 1)
        y0, x0 = min(y0, 0.12), min(x0, 0.10); y1, x1 = max(y1, 0.88), max(x1, 0.90)
        e = 0.012; crop = f'crop=iw*{x1 - x0 - 2 * e:.4f}:ih*{y1 - y0 - 2 * e:.4f}:iw*{x0 + e:.4f}:ih*{y0 + e:.4f}'
        gr = grade(F[i0:i1], mode)
        w, h, _ = probe(tmp); par = 'scale=720:540' if w <= 720 else 'scale=960:720'       # 4:3 方像素
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-i', tmp, '-vf', f'trim=start_frame={i0}:end_frame={i1},setpts=PTS-STARTPTS,{crop},hqdn3d=1.6:1.2:4:4,scale={1024 if src == "nyse62" else 720}:-2:flags=lanczos,{gr}'] + x264 + [o], check=True)
        w, h, d = probe(o); os.remove(tmp)
        return ref, dict(key=k, w=w, h=h, dur=round(d, 2), src=src, film=FILMS[src][1])
    except Exception as e:
        return ref, dict(err=repr(e)[:300])


if __name__ == '__main__':
    os.makedirs('work/t', exist_ok=True)
    refs = sys.argv[1:]
    if not refs:
        from edit import all_refs
        refs = all_refs()
    I = json.load(open(INFO)) if os.path.exists(INFO) else {}
    with cf.ThreadPoolExecutor(int(os.environ.get('P', 4))) as ex:
        for r in ex.map(one, refs):
            if r is None: continue
            I[r[0]] = r[1]; print(r, flush=True)
            if 'err' not in r[1]: json.dump(I, open(INFO, 'w'), indent=0, ensure_ascii=False)
