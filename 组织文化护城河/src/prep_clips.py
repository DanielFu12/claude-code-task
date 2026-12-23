"""按 src/clips_list.txt 从本地下载目录截取片段到 media/clips/（1080p、去声音），并登记来源。
python3 -I src/prep_clips.py <下载目录>  其中 mkv/<编号>.mp4、nasa/<名>.mp4、kc/<名>.mp4"""
import os, sys, json, subprocess
from concurrent.futures import ThreadPoolExecutor
D = sys.argv[1]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); C = os.path.join(R, 'media', 'clips'); os.makedirs(C, exist_ok=True)
cp = os.path.join(R, 'media', 'clip_credits.json'); cred = json.load(open(cp)) if os.path.exists(cp) else {}
SRC = {'mixkit': ('mkv', 'Mixkit Stock Video Free License', 'Mixkit'), 'nasa': ('nasa', 'Public domain', 'NASA'), 'ks': ('kc', '', ''), 'arch': ('ar', 'Public domain', '')}
ARCH = {'hymn': ('gov.fdr.127', '美国战时新闻局《Hymn of the Nations》1944'), 'mh1': ('MasterHa1936', 'Jam Handy《Master Hands》1936'), 'mh2': ('MasterHa1936_2', 'Jam Handy《Master Hands》1936'), 'mh3': ('MasterHa1936_3', 'Jam Handy《Master Hands》1936'), 'mh4': ('MasterHa1936_4', 'Jam Handy《Master Hands》1936')}
KS = {'wh_crowd': ('CC BY 3.0', 'Walking China', 'Walking China - Riding Wuhan Subway to Jiang Han Road Shopping Street - Wuhan Metro Ride.webm'),
      'gz_mall': ('CC BY 3.0', 'Walking China', 'Walking China, Guangzhou Metro Station, GuangZhou Underground Station Shopping Mall at Rush Hour.webm'),
      'nj_street': ('CC BY 3.0', 'Walking China', 'Walking China - A Short Stroll Along Nanjing Road, THE Most Famous Shopping Street in Shanghai.webm'),
      'stall_bowls': ('CC BY 4.0', '驭龙飞车手', 'Making hot and sour cold noodles (20240709).webm'), 'stall_worker': ('CC BY 4.0', '驭龙飞车手', 'Making hot and sour cold noodles (20240709).webm')}
jobs = []      # 老影片（640×480）去噪、裁掉黑边、放大到 1296×968
for l in open(os.path.join(R, 'src', 'clips_list.txt'), encoding='utf-8'):
    l = l.strip()
    if not l or l[0] == '#': continue
    k, kind, n, ss, du = l.split('|')[:5]; d, lic, au = SRC[kind]; s = os.path.join(D, d, n + '.mp4'); o = os.path.join(C, k + '.mp4')
    page = 'https://mixkit.co/free-stock-video/%s/' % n if kind == 'mixkit' else 'https://images.nasa.gov/details/GSFC_20170412_Lights_m12573_EarthAtNight' if kind == 'nasa' else ''
    if kind == 'ks': lic, au, f = KS.get(n, ('Mixkit Stock Video Free License', 'Mixkit', n)); page = 'https://commons.wikimedia.org/wiki/File:' + f.replace(' ', '_') if n in KS else 'https://mixkit.co/'
    if kind == 'arch': page = 'https://archive.org/details/' + ARCH[n][0]; au = ARCH[n][1]; s = os.path.join(D, d, n + ('.mpeg' if n == 'hymn' else '.mp4'))
    if k in cred and os.path.exists(o): continue
    if not os.path.exists(s): print('缺', k, n); continue
    cred[k] = dict(source=kind, id=n, license=lic, artist=au, page=page)
    if not os.path.exists(o): jobs.append((s, o, ss, du))
def run(j):
    s, o, ss, du = j
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', ss, '-i', s, '-t', du, '-an', '-vf', ('yadif,' if s.endswith('.mpeg') else '') + ('scale=640:480:flags=lanczos,hqdn3d=2:1.5:4:4,crop=616:460,scale=1296:968:flags=lanczos,unsharp=5:5:0.6,' if '/ar/' in s else '') + 'fps=30', '-c:v', 'libx264', '-crf', '16', '-preset', 'superfast', '-g', '15', '-pix_fmt', 'yuv420p', '-threads', '1', o + '.tmp.mp4'], check=True); os.replace(o + '.tmp.mp4', o); print('ok', os.path.basename(o), flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(run, jobs))
json.dump(cred, open(cp, 'w'), ensure_ascii=False, indent=1)
