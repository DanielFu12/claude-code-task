"""小改动补片：只重渲给定时间段（向外扩到最近的关键帧），按关键帧切开成片、换掉这几段，其余画面与音轨逐包原样保留。
原片是两遍目标码率编码（初始量化值 26），补片也用目标码率模式，参数头才一致；REPLACE=1 先把原片切成分段并校验、再删原片后拼接，省一份磁盘。
ORIENT=v|h python3 src/patch.py 成片.mp4 输出.mp4 起-止,起-止…（秒；止写 end 表示到片尾）"""
import os, re, subprocess, sys, tempfile, shutil
src, out, spec = sys.argv[1:4]; FPS = 30
def run(*a): return subprocess.run(a, check=True, capture_output=True, text=True).stdout
P = [l.split(',') for l in run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts_time,flags', '-of', 'csv=p=0', src).split()]
n = len(P); K = sorted(round(float(t) * FPS) for t, f, *_ in P if 'K' in f); t0 = min(round(float(t) * FPS) for t, *_ in P); K = [k - t0 for k in K] + [n]
W = []
for s in spec.split(','):
    a, b = s.split('-'); a = float(a) * FPS; b = n if b == 'end' else float(b) * FPS
    W.append((max(k for k in K if k <= a), min(k for k in K if k >= b)))
d = tempfile.mkdtemp(dir='work')
cuts = sorted({x for w in W for x in w if 0 < x < n})
run('ffmpeg', '-v', 'error', '-i', src, '-map', '0:v', '-c', 'copy', '-f', 'segment', '-segment_frames', ','.join(map(str, cuts)), '-reset_timestamps', '1', f'{d}/p%02d.mp4')
E = [0] + cuts + [n]; ps = []
def job(j, a, b):
    ps.append(subprocess.Popen(['bash', '-c', f'python3 src/film.py work chunk {a} {b} {d}/r{j:02d}.mp4 && ffmpeg -v error -y -i {d}/r{j:02d}.mp4 -c:v libx264 -b:v 6M -preset medium -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 {d}/n{j:02d}.mp4']))
for j, (a, b) in enumerate(zip(E, E[1:])):
    if (a, b) in W:
        if len(ps) >= 4: ps[len(ps) - 4].wait()
        job(j, a, b)
assert all(p.wait() == 0 for p in ps)
def cnt(f): return int(run('ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f).strip())
def ext(f): return run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_data_hash', 'sha256', '-show_entries', 'stream=extradata_hash', '-of', 'csv=p=0', f).strip()
with open(f'{d}/l.txt', 'w') as fl:
    for j, (a, b) in enumerate(zip(E, E[1:])):
        f = f'{d}/{"n" if (a, b) in W else "p"}{j:02d}.mp4'; assert cnt(f) == b - a, (f, cnt(f), b - a); print(f, a, b, ext(f)[:24]); fl.write(f"file '{os.path.abspath(f)}'\n")
assert len({ext(f'{d}/{"n" if (a, b) in W else "p"}{j:02d}.mp4') for j, (a, b) in enumerate(zip(E, E[1:]))}) == 1, '参数头不一致'
run('ffmpeg', '-v', 'error', '-i', src, '-map', '0:a', '-c', 'copy', f'{d}/a.m4a'); aud = src
if os.environ.get('REPLACE'): aud = f'{d}/a.m4a'; os.remove(src)
run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{d}/l.txt', '-i', aud, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', out)
assert cnt(out) == n and os.path.getsize(out) < 400 * 2 ** 20, os.path.getsize(out); shutil.rmtree(d); print(out, n, os.path.getsize(out))
