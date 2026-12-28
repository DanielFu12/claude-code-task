# 石头在动、却还是光流补出来的帧：python3 src3d/moving.py <镜头_v|h> [步长]  → 打印帧号。已被 bad_fill（阈值 12）挑出重渲过的不再列
import cv2, os, sys, json, subprocess
H_ = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H_, '..', 'work', 'r3', sys.argv[1]); S = int(sys.argv[2]) if len(sys.argv) > 2 else 3; n = json.load(open(os.path.join(D, 'info.json')))['n']; out = []
old = subprocess.run([sys.executable, os.path.join(H_, 'bad_fill.py'), sys.argv[1], '12', str(S)], stdout=subprocess.PIPE, text=True).stdout.strip(); old = set(map(int, old.split(','))) if old else set()
for i in range(0, n - S, S):
    a, b = [cv2.imread(os.path.join(D, '%05d.jpg' % k)) for k in (i, i + S)]
    if (cv2.absdiff(a, b).max(2) > 30).sum() >= 150: out += [k for k in range(i + 1, i + S) if k not in old]
print(','.join(map(str, out)))
