"""从 archive.org 下载选定影片（只收 CC0 / 公有领域 / CC BY / CC BY-SA），登记署名：work/src_dl/<名>.mp4、assets/media/ia_clips.json
python3 src/ia_get.py 名=标识[/文件] …"""
import sys, os, json, urllib.request, urllib.parse, subprocess, concurrent.futures as cf, threading
D = 'work/src_dl'; J = 'assets/media/ia_clips.json'; os.makedirs(D, exist_ok=True); LK = threading.Lock()
def one(a):
    n, rest = a.split('=', 1); i, _, want = rest.partition('/')
    try: m = json.loads(urllib.request.urlopen('https://archive.org/metadata/' + i, timeout=60).read())
    except Exception as e: return n, 'ERR', str(e)[:80]
    M = m.get('metadata', {}); lic = M.get('licenseurl', ''); lic = lic[0] if isinstance(lic, list) else lic
    if any(x in lic for x in ('-nc', '-nd')): return n, 'NC/ND', lic
    if not want:
        F = [f for f in m['files'] if f['name'].lower().endswith(('.mp4', '.webm', '.mkv', '.m4v', '.ogv', '.mpeg', '.mov', '.avi')) and float(f.get('size', 0)) > 1e6]
        def sc(f): h = int(float(f.get('height') or 0)); s = float(f['size']); return (min(h, 1080), f.get('source') == 'original', -s) if s < 1.3e9 else (0, 0, -s)
        if not F: return n, 'NOFILE', ''
        want = max(F, key=sc)['name']
    e = os.path.splitext(want)[1]; p = f'{D}/{n}{e}'
    if not os.path.exists(p):
        r = subprocess.run(['curl', '-sfL', '--retry', '3', '-m', '1500', '-o', p + '.part', f'https://archive.org/download/{i}/{urllib.parse.quote(want)}'])
        if r.returncode: return n, 'DLFAIL', str(r.returncode)
        os.replace(p + '.part', p)
    q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.split()
    with LK:
        I = json.load(open(J)) if os.path.exists(J) else {}
        c = M.get('creator', ''); I[n] = dict(id=i, file=want, title=M.get('title'), creator=c if isinstance(c, str) else ', '.join(c), year=M.get('year') or M.get('date', '')[:4], license=lic, url='https://archive.org/details/' + i)
        json.dump(I, open(J, 'w'), ensure_ascii=False, indent=1)
    return n, q, f'{os.path.getsize(p) // 1000000}MB', lic[-26:], str(M.get('title'))[:60]
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(one, sys.argv[1:]): print(r, flush=True)
