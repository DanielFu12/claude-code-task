"""按 src/clips_list.txt 从本地下载目录截取片段到 media/clips/（1080p、去声音），并登记来源。
python3 -I src/prep_clips.py <下载目录>  其中 mkv/<编号>.mp4、nasa/<名>.mp4、ar/<名>.*；old = 从往期 media/clips/ 复制（连同来源登记）"""
import os, sys, json, subprocess, glob, shutil
from concurrent.futures import ThreadPoolExecutor
D = sys.argv[1]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); C = os.path.join(R, 'media', 'clips'); os.makedirs(C, exist_ok=True)
cp = os.path.join(R, 'media', 'clip_credits.json'); cred = json.load(open(cp)) if os.path.exists(cp) else {}; OLD = {}
for f in sorted(glob.glob(os.path.join(R, '..', '*', 'media', 'clip_credits.json'))):
    for k, v in json.load(open(f)).items(): OLD.setdefault(k, (os.path.join(os.path.dirname(f), 'clips', k + '.mp4'), v))
ARCH = {'detroit': ('DetroitC1965', '城市宣传片《Detroit: City on the Move》1965', 'Public domain'), 'textile': ('HowTexti1948', '行业短片《How Textile Mills Are Modernizing》1948', 'Public domain'),
        'bay': ('0254_San_Francisco-Oakland_Bay_Bridge_Construction_01_43_25_08', '旧金山—奥克兰海湾大桥施工资料镜头，1930 年代', 'Prelinger Archives'), 'ny29': ('098633', '纽约工地家庭影片，约 1929 年', 'Prelinger Archives'),
        'rail': ('ThisIsMy1940', '铁路公司短片《This Is My Railroad》1940 年代', 'Public domain'), 'trans': ('Transpor1946', '职业介绍片《Transportation: Bus, Truck, Taxi》1946', 'Public domain'),
        'atom': ('AtomicPo1958', '西屋电气短片《Atomic Power at Shippingport》1958', 'Public domain'), 'power': ('PowertoS1957', '供电行业短片《Power to Serve》1957', 'Public domain'), 'art': ('Arteries1941', '城市短片《Arteries of New York City》1941', 'Public domain')}
NASA = {}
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
