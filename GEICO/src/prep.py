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
FILMS = {    # 简称: (标识/文件, 片名年份, 裁边(左,上,右,下) 占比, 调色模式)
    'train55': ('Passenge1955/Passenge1955.mpeg', 'The Passenger Train, 1955', 'bw'),
    'insurance': ('0122_Life_Insurance_Occupations_E00631_12_39_45_00/0122_Life_Insurance_Occupations_E00631_12_39_45_00.m4v', 'Life Insurance Occupations, 1940s', 'bw'),
    'mailman': ('0168_Mailman/0168_Mailman_00_18_43_26_3mb.mp4', 'Mailman, 1947', 'bw'),
    'office50': ('OfficeEt1950/OfficeEt1950.mpeg', 'Office Etiquette, 1950', 'bw'),
    'selling': ('selling_as_a_career/selling_as_a_career.mpeg', 'Selling as a Career, 1953', 'col'),
    'wheels27': ('Wheelsof1927/Wheelsof1927.mpeg', 'Wheels of Progress, 1927', 'bw'),
    'wedrive': ('WeDriver1936/WeDriver1936.mpeg', 'We Drivers, 1936', 'bw'),
    'trans46': ('0522_Transportation_Bus_Truck_Taxi_18_32_28_15/0522_Transportation_Bus_Truck_Taxi_18_32_28_15.m4v', 'Transportation, 1946', 'bw'),
    'dynam1': ('DynamicA1956/DynamicA1956.mpeg', 'The Dynamic American City, 1956', 'col'),
    'detroit65': ('DetroitC1965/DetroitC1965.mpeg', 'Detroit: City on the Move, 1965', 'col'),
    'tips58': ('0643_Driving_Tips_Part_1_04_37_28_00/0643_Driving_Tips_Part_1_04_37_28_00.m4v', 'Driving Tips, 1958', 'col'),
    'chevy55': ('1955Chev1955/1955Chev1955.mpeg', '1955 Chevrolet Screen Ads', 'col'),
    'nine76': ('6341NineStates197601402411/6341_Nine_States_1976_01_40_24_11.m4v', 'Nine States, 1976', 'col'),
    'crash70': ('DynamicsOfACarCrash1970s/dynamics of a crash-1970s.m4v', 'Dynamics of a Crash, 1970s', 'col'),
    'crashfoot': ('CarCrashTestFootage/CarCrashTestFootage.m4v', 'Car Crash Test Footage, 1970s', 'col'),
    'vista': ('0581_Vista_Stock_Shots_Office_Communications_and_Machines_06_12_06_00/0581_Vista_Stock_Shots_Office_Communications_and_Machines_06_12_06_00.m4v', 'Vista Stock Shots, 1962', 'col'),
    'tel70': ('Televisi1970/Televisi1970.mpeg', 'Television and telephones, 1970', 'col'),
    'bigtrain': ('BigTrain1950/BigTrain1950.mpeg', 'Big Trains Rolling, 1950', 'bw'),
    'dc60': ('HMWashingtonDC12316/12316.mp4', 'Washington, DC（家庭录影，1960）', 'col'),
}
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
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', f'{s0:.3f}', '-i', u, '-t', f'{b - a + 1.4:.3f}', '-an', '-vf', 'bwdif=deint=interlaced,scale=iw*sar:ih,setsar=1,fps=30', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '8', tmp], check=True, timeout=240)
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
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-i', tmp, '-vf', f'trim=start_frame={i0}:end_frame={i1},setpts=PTS-STARTPTS,{crop},hqdn3d=1.6:1.2:4:4,scale=720:-2:flags=lanczos,{gr}'] + x264 + [o], check=True)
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
