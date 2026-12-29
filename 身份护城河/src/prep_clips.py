"""按 src/clips_list.txt 从本地下载目录截取片段到 media/clips/（1080p、去声音），并登记来源。
python3 -I src/prep_clips.py <下载目录>  其中 mx/<编号>.mp4、ar/<名>.*；old = 从往期 media/clips/ 复制（连同来源登记）"""
import os, sys, json, subprocess, glob, shutil
from concurrent.futures import ThreadPoolExecutor
D = sys.argv[1]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); C = os.path.join(R, 'media', 'clips'); os.makedirs(C, exist_ok=True)
cp = os.path.join(R, 'media', 'clip_credits.json'); cred = json.load(open(cp)) if os.path.exists(cp) else {}; OLD = {}
for f in sorted(glob.glob(os.path.join(R, '..', '*', 'media', 'clip_credits.json'))):
    for k, v in json.load(open(f)).items(): OLD.setdefault(k, (os.path.join(os.path.dirname(f), 'clips', k + '.mp4'), v))
PD = 'Public domain'; PR = 'Prelinger Archives'
ARCH = {'AboutBan1935': ('AboutBan1935', '《About Bananas》1935', PR), 'SeeingLo1920': ('SeeingLo1920', '《Seeing London》1920 年代', PR), 'GoodTabl1951': ('GoodTabl1951', '《Good Table Manners》1951', PR),
        'Reporton1955': ('Reporton1955', '《Report on Puerto Rico》1955', PR), 'fc-fc-3030': ('fc-fc-3030', '福特影片（美国国家档案馆馆藏），拿骚，约 1920 年', PD), 'Designfo1956': ('Designfo1956', '《Design for Dreaming》1956', PR),
        'FashionH1940': ('FashionH1940', '《Fashion Horizons》1940', PR), '612Magic1958': ('612Magic1958', '《6½ Magic Hours》1958', PR)}
NASA = {}
F43 = 'yadif=deint=interlaced,scale=640:480:flags=lanczos,setsar=1,hqdn3d=3:2:7:7,crop=612:456,scale=1296:968:flags=lanczos,unsharp=5:5:0.5,'      # 老影片（4:3）去噪、裁掉黑边、放大到 1296×968
VFX = {}
jobs = []
for l in open(os.path.join(R, 'src', 'clips_list.txt'), encoding='utf-8'):
    l = l.strip()
    if not l or l[0] == '#': continue
    k, kind, n, ss, du = (l.split('|') + ['', '', ''])[:5]; o = os.path.join(C, k + '.mp4'); vf = ''
    if k in cred and os.path.exists(o) and not (kind == 'old' and not os.path.islink(o)): continue
    if kind == 'old':
        f, v = OLD[k]
        if not os.path.exists(f): f = next((x for x in glob.glob(os.path.join(R, '..', '*', 'media', 'clips', k + '.mp4'))), f)
        if not os.path.exists(f): print('缺旧片段', k); continue
        os.path.lexists(o) and os.remove(o); os.symlink(os.path.relpath(f, C), o); cred[k] = v; continue      # 往期片段只做链接，不占空间
    if kind == 'mixkit': s = os.path.join(D, 'mx', n + '.mp4'); c = dict(license='Mixkit Stock Video Free License', artist='Mixkit', page='https://mixkit.co/free-stock-video/%s/' % n)
    elif kind == 'nasa': s = os.path.join(D, 'nasa', n + '.mp4'); c = dict(license='Public domain', artist='NASA', page='https://images.nasa.gov/details/' + NASA[n].replace(' ', '%20')); vf = 'crop=1140:2160:1350:0,scale=1080:-2,' if n == 'spx' else ''
    else: s = next(iter(glob.glob(os.path.join(D, 'ar', n + '.mp*g' if 'seg/' in n else n + '.mp*'))), ''); a = ARCH[n.replace('seg/', '').split('_')[0]]; c = dict(license=a[2], artist=a[1], page='https://archive.org/details/' + a[0]); vf = VFX.get(n.split('_')[0], F43)
    if not s or not os.path.exists(s) or s.endswith('.part'): print('缺', k, n); continue
    cred[k] = dict(source=kind, id=n, **c)
    if not os.path.exists(o): jobs.append((s, o, ss, du, vf))
def run(j):
    s, o, ss, du, vf = j
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', ss, '-i', s, '-t', du, '-an', '-vf', vf + 'fps=30', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-g', '15', '-pix_fmt', 'yuv420p', '-threads', '2', o + '.tmp.mp4'], check=True); os.replace(o + '.tmp.mp4', o)
json.dump(cred, open(cp, 'w'), ensure_ascii=False, indent=1)
with ThreadPoolExecutor(4) as ex: list(ex.map(run, jobs))
json.dump(cred, open(cp, 'w'), ensure_ascii=False, indent=1); print('片段', len(cred))
