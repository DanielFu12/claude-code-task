"""横版两栏重排的版面分析（第三版）：每句旁白取一帧（该句 85% 处，元素基本都已出场），
在竖版内容层里找内容的上下边界和中间最宽的空白带：有合适的空白带就切成上下两块，横版里左右并排；
没有（单个大数字、整幅三维画面）就整块放大居中。结果写到 WORK/hlayout.json，film.py 的 landscape 按句取用。
python3 src/hlayout.py WORK"""
import sys, os, json
import numpy as np, cv2
work = sys.argv[1]
sys.argv = ['film.py', work, 'x']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film
Y0, Y1 = 110, 1440                      # 竖版内容区（上：章节标签，下：字幕）


def rows_energy(v):
    g = cv2.cvtColor((v * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    e = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3))
    e = (e > 40).astype(np.float32)
    r = e[:, 40:-40].mean(1)
    return np.convolve(r, np.ones(9) / 9, 'same')


def gaps(r, lo, hi, thr, minw):
    out = []; k = lo
    while k < hi:
        if r[k] < thr:
            j = k
            while j < hi and r[j] < thr: j += 1
            if j - k >= minw: out.append((k, j))
            k = j
        else: k += 1
    return out


def analyse(v):
    """返回 {header, footer, mode, top/bot 或 box}（竖版 y 坐标）。header：顶部一条（如七要素进度条），footer：底部出处小字"""
    r = rows_energy(v)
    on = np.nonzero(r[Y0:Y1] > 0.004)[0]
    if len(on) == 0: return dict(mode='single', box=[Y0, Y1])
    top, bot = max(int(on[0]) + Y0 - 16, Y0), min(int(on[-1]) + Y0 + 16, Y1)
    res = {}
    g = gaps(r, top, bot, 0.0015, 22)
    if g and bot > 1330:                                     # 出处：最后一条空白带以下、不足 100 px 高
        a_, b_ = g[-1]
        if bot - b_ < 100 and b_ > 1300: res['footer'] = [b_ - 6, bot]; bot = a_ + 6
    g = gaps(r, top, bot, 0.0015, 22)
    if g and top < 260:                                      # 顶部一条（进度条、章节导引）：第一条空白带以上、不足 150 px 高
        a_, b_ = g[0]
        if a_ - top < 150: res['header'] = [top, a_ + 6]; top = b_ - 6
    h = bot - top
    res['box'] = [top, bot]
    if h < 640: res['mode'] = 'single'; return res
    best = None
    for thr, minw in ((0.0015, 24), (0.003, 16)):            # 先找干净的空白带，找不到再放宽
        for a_, b_ in gaps(r, top, bot, thr, minw):
            frac = ((a_ + b_) / 2 - top) / h
            if 0.22 <= frac <= 0.78:
                sc = (b_ - a_) - 260 * abs(frac - 0.5)
                if best is None or sc > best[0]: best = (sc, a_, b_)
        if best: break
    if best is None: res['mode'] = 'single'; return res
    _, a_, b_ = best
    res.update(mode='split', top=[top, a_ + 8], bot=[b_ - 8, bot])
    return res


if __name__ == '__main__':
    out = {}
    from script import LINES
    for l in LINES:
        sg = film.SEG[l[0]]
        t = sg['start'] + sg['dur'] * 0.85
        film.render(int(round(t * film.FPS)))
        out[l[0]] = analyse(film._LASTV[0])
        print(l[0], out[l[0]], flush=True)
    json.dump(out, open(os.path.join(work, 'hlayout.json'), 'w'), indent=0)
