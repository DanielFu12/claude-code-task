"""按 src/clips_list.txt 从本地下载目录截取片段到 media/clips/（1080p、去声音），并登记来源。
python3 -I src/prep_clips.py <下载目录>  其中 mkv/<编号>.mp4、nasa/<名>.mp4、ar/<名>.*；old = 从往期 media/clips/ 复制（连同来源登记）"""
import os, sys, json, subprocess, glob, shutil
from concurrent.futures import ThreadPoolExecutor
D = sys.argv[1]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); C = os.path.join(R, 'media', 'clips'); os.makedirs(C, exist_ok=True)
cp = os.path.join(R, 'media', 'clip_credits.json'); cred = json.load(open(cp)) if os.path.exists(cp) else {}; OLD = {}
for f in sorted(glob.glob(os.path.join(R, '..', '*', 'media', 'clip_credits.json'))):
    for k, v in json.load(open(f)).items(): OLD.setdefault(k, (os.path.join(os.path.dirname(f), 'clips', k + '.mp4'), v))
ARCH = {'pharm': ('Pharmaci1946', '职业介绍片《The Pharmacist》1946', 'Public domain'), 'autosrv': ('Automoti1940', '职业介绍片《Automotive Service》1940', 'Public domain'), 'onguard': ('OnGuard1956', 'IBM 影片《On Guard!》1956', 'Public domain'),
        'crash70': ('DynamicsOfACarCrash1970s', '碰撞试验短片，1970 年代', 'Public Domain Mark'), 'vista': ('0587_Vista_Stock_Shots_Supermarkets_Drug_Stores_and_Discount_Houses_12_22_38_00', '美国商店资料镜头，约 1971 年', 'Prelinger Archives（条目未标注许可）'),
        'rigger': ('gov.archives.arc.36839', '美国陆军《The Parachute Rigger》', 'CC0 / Public domain（NARA 36839）'), 'knights': ('gov.dod.dimoc.30245', '美国陆军《Golden Knights》1969', 'CC0 / Public domain（DIMOC 30245）')}
NASA = {'spx': 'KSC-20190918-VP-MWC01-SPACEX-PARACHUTE', 'a2': 'A2 chutes to splashdown', 'prep': 'Orion\'s Preparations for Artemis II'}
F43 = 'yadif,scale=640:480:flags=lanczos,hqdn3d=2:1.5:4:4,crop=612:456,scale=1296:968:flags=lanczos,unsharp=5:5:0.5,'      # 老影片（4:3）去噪、裁掉黑边、放大到 1296×968
jobs = []
for l in open(os.path.join(R, 'src', 'clips_list.txt'), encoding='utf-8'):
    l = l.strip()
    if not l or l[0] == '#': continue
    k, kind, n, ss, du = l.split('|')[:5]; o = os.path.join(C, k + '.mp4'); vf = ''
    if k in cred and os.path.exists(o): continue
    if kind == 'old':
        f, v = OLD[k]
        if not os.path.exists(f): f = next((x for x in glob.glob(os.path.join(R, '..', '*', 'media', 'clips', k + '.mp4'))), f)
        if not os.path.exists(f): print('缺旧片段', k); continue
        shutil.copy(f, o); cred[k] = v; continue
    if kind == 'mixkit': s = os.path.join(D, 'mkv', n + '.mp4'); c = dict(license='Mixkit Stock Video Free License', artist='Mixkit', page='https://mixkit.co/free-stock-video/%s/' % n)
    elif kind == 'nasa': s = os.path.join(D, 'nasa', n + '.mp4'); c = dict(license='Public domain', artist='NASA', page='https://images.nasa.gov/details/' + NASA[n].replace(' ', '%20')); vf = 'crop=1140:2160:1350:0,scale=1080:-2,' if n == 'spx' else ''
    else: s = next(iter(glob.glob(os.path.join(D, 'ar', n + '.mp*g' if 'seg/' in n else n + '.mp*'))), ''); a = ARCH[n.replace('seg/', '').split('_')[0]]; c = dict(license=a[2], artist=a[1], page='https://archive.org/details/' + a[0]); vf = F43
    if not s or not os.path.exists(s) or s.endswith('.part'): print('缺', k, n); continue
    cred[k] = dict(source=kind, id=n, **c)
    if not os.path.exists(o): jobs.append((s, o, ss, du, vf))
def run(j):
    s, o, ss, du, vf = j
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', ss, '-i', s, '-t', du, '-an', '-vf', vf + 'fps=30', '-c:v', 'libx264', '-crf', '16', '-preset', 'superfast', '-g', '15', '-pix_fmt', 'yuv420p', '-threads', '2', o + '.tmp.mp4'], check=True); os.replace(o + '.tmp.mp4', o)
with ThreadPoolExecutor(3) as ex: list(ex.map(run, jobs))
json.dump(cred, open(cp, 'w'), ensure_ascii=False, indent=1); print('片段', len(cred))
