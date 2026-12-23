"""闪切体检：找成片里相隔太近的两次硬切（素材自带切点没避开时会出现半秒左右的闪镜头）。
python3 src/flash_check.py 起始秒:分块.mp4 ... → 打印每对间隔 <0.9 秒的切点；0 对为合格
按亮度归一化，暗画面（夜景）里的切换也能查出来。"""
import sys, cv2, numpy as np

def cuts(path, t0):
    c = cv2.VideoCapture(path); fps = c.get(cv2.CAP_PROP_FPS); p = None; out = []; i = 0
    while True:
        ok, f = c.read()
        if not ok: break
        h = f.shape[0]; g = cv2.resize(f[int(h * .12):int(h * .74)], (96, 96), interpolation=cv2.INTER_AREA).astype(np.float32).mean(2)
        if p is not None:
            d = np.abs(g - p).mean() / (max(g.mean(), p.mean()) + 6)
            if d > 0.28: out.append((round(t0 + i / fps, 2), round(float(d), 2)))
        p = g; i += 1
    return out

if __name__ == '__main__':
    allc = []
    for a in sys.argv[1:]:
        t, f = a.split(':', 1); allc += cuts(f, float(t))
    allc.sort(); n = 0; m = []
    for c in allc:                       # 连续几帧都在变 = 淡入淡出，并成一处
        if m and c[0] - last < 0.2: last = c[0]; continue
        m.append(c); last = c[0]
    allc = m
    for a, b in zip(allc, allc[1:]):
        if b[0] - a[0] < 0.9: n += 1; print('间隔 %.2f 秒：%s → %s' % (b[0] - a[0], a, b))
    print('硬切 %d 处，过近 %d 对' % (len(allc), n))
