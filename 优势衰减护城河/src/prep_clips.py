"""按 src/clips_list.txt 从本地下载目录截取片段到 media/clips/（1080p、去声音），并登记来源。
python3 -I src/prep_clips.py <下载目录>  其中 mx/<编号>.mp4、ar/<名>.*；old = 从往期 media/clips/ 复制（连同来源登记）"""
import os, sys, json, subprocess, glob, shutil
from concurrent.futures import ThreadPoolExecutor
D = sys.argv[1]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); C = os.path.join(R, 'media', 'clips'); os.makedirs(C, exist_ok=True)
cp = os.path.join(R, 'media', 'clip_credits.json'); cred = json.load(open(cp)) if os.path.exists(cp) else {}; OLD = {}
for f in sorted(glob.glob(os.path.join(R, '..', '*', 'media', 'clip_credits.json'))):
    for k, v in json.load(open(f)).items(): OLD.setdefault(k, (os.path.join(os.path.dirname(f), 'clips', k + '.mp4'), v))
PD = 'Public domain'; PR = 'Prelinger Archives'
ARCH = {'ice19': ('amateur_film_ice_harvest_pocono_manor_1919', '家庭影片：波科诺采冰，1919 年', PR), 'loc1': ('loc-film-00564559-cutting-and-canaling-ice', '《Cutting and Canaling Ice》1902，美国国会图书馆', PD),
        'loc2': ('loc-film-00564558-circular-panorama-of-housing-the-ice', '《Circular Panorama of Housing the Ice》1902，美国国会图书馆', PD), 'loc3': ('loc-film-00564563-loading-the-ice-on-cars-conveying-it-across-the-mountains-an', '《Loading the Ice on Cars…》1902，美国国会图书馆', PD),
        'dan': ('gov.archives.arc.39084', '新闻片《Sailing Ship “Danmark” Goes Home Again》1945，美国国家档案馆', PD), 'calc45': ('FB-202', '美国陆军影片《Traffic Control in CBI》1945', PD), 'mkbook': ('MakingBo1947', '短片《Making Books》1947', PD),
        'sellcar': ('selling_as_a_career', '短片《Selling as a Career》1953', PD), 'photog': ('Photogra1946', '职业介绍片《Photography》1946', PD), 'kinsta': ('kodak_instamatic', '柯达相机电视广告，1960 年代', PD), 'homeec': ('HomeEcon1951', '短片《The Home Economics Story》1951', PD), 'tel46': ('Telephon1946', '职业介绍片《Telephone and Telegraph》1946', PD)}
NASA = {}
F43 = 'yadif,scale=640:480:flags=lanczos,hqdn3d=3:2:7:7,crop=612:456,scale=1296:968:flags=lanczos,unsharp=5:5:0.5,'      # 老影片（4:3）去噪、裁掉黑边、放大到 1296×968
jobs = []
for l in open(os.path.join(R, 'src', 'clips_list.txt'), encoding='utf-8'):
    l = l.strip()
    if not l or l[0] == '#': continue
    k, kind, n, ss, du = l.split('|')[:5]; o = os.path.join(C, k + '.mp4'); vf = ''
    if k in cred and os.path.exists(o) and not (kind == 'old' and not os.path.islink(o)): continue
    if kind == 'old':
        f, v = OLD[k]
        if not os.path.exists(f): f = next((x for x in glob.glob(os.path.join(R, '..', '*', 'media', 'clips', k + '.mp4'))), f)
        if not os.path.exists(f): print('缺旧片段', k); continue
        os.path.lexists(o) and os.remove(o); os.symlink(os.path.relpath(f, C), o); cred[k] = v; continue      # 往期片段只做链接，不占空间
    if kind == 'mixkit': s = os.path.join(D, 'mx', n + '.mp4'); c = dict(license='Mixkit Stock Video Free License', artist='Mixkit', page='https://mixkit.co/free-stock-video/%s/' % n)
    elif kind == 'nasa': s = os.path.join(D, 'nasa', n + '.mp4'); c = dict(license='Public domain', artist='NASA', page='https://images.nasa.gov/details/' + NASA[n].replace(' ', '%20')); vf = 'crop=1140:2160:1350:0,scale=1080:-2,' if n == 'spx' else ''
    else: s = next(iter(glob.glob(os.path.join(D, 'ar', n + '.mp*g' if 'seg/' in n else n + '.mp*'))), ''); a = ARCH[n.replace('seg/', '').split('_')[0]]; c = dict(license=a[2], artist=a[1], page='https://archive.org/details/' + a[0]); vf = 'scale=640:480:flags=lanczos,crop=612:456,scale=1296:968:flags=spline,eq=contrast=0.80:brightness=-0.03,noise=alls=9:allf=t,' if n == 'calc45' else F43 if 'loc' not in n else 'hqdn3d=3:2:5:5,crop=1400:1050:20:15,'
    if not s or not os.path.exists(s) or s.endswith('.part'): print('缺', k, n); continue
    cred[k] = dict(source=kind, id=n, **c)
    if not os.path.exists(o): jobs.append((s, o, ss, du, vf))
def run(j):
    s, o, ss, du, vf = j
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', ss, '-i', s, '-t', du, '-an', '-vf', vf + 'fps=30', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-g', '15', '-pix_fmt', 'yuv420p', '-threads', '2', o + '.tmp.mp4'], check=True); os.replace(o + '.tmp.mp4', o)
json.dump(cred, open(cp, 'w'), ensure_ascii=False, indent=1)
with ThreadPoolExecutor(4) as ex: list(ex.map(run, jobs))
json.dump(cred, open(cp, 'w'), ensure_ascii=False, indent=1); print('片段', len(cred))
