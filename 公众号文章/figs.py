"""公众号长文配图：从某一期的横版分镜直接渲染干净的画面（不带字幕、不带左上角章节标签，保留右上角「巴芒价值」角标）。
用法（在仓库根目录）：
    python3 公众号文章/figs.py <工程目录> <输出目录> 名字=句子编号[@比例] ...
例：python3 公众号文章/figs.py 低价护城河 公众号文章/img/02 01_价格成本=p11@0.9 02_三个条件=k8@0.8
@比例：取该句开始后、句长的这个比例处的画面（默认 0.85，大多数动画此时已经出全）；也可以写 @+秒数 表示句末再往后几秒；名字=t秒数 直接指定成片里的时刻。
输出 1280 宽 JPG（质量 86），适合公众号正文。
"""
import os, sys
proj, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); specs = sys.argv[3:]
os.makedirs(out, exist_ok=True)
os.chdir(proj); sys.path.insert(0, os.path.join(proj, 'src'))
sys.argv = ['video_h.py', 'work']
import cv2
import video_h as VH
VH.load_clips()
VH.subtitle = lambda cv, t: None          # 配图不要字幕
VH.V.chapter_tag = VH.V.chapter_bar = lambda cv, t: None     # 也不要章节标签 / 顶部章节栏
for sp in specs:
    name, rest = sp.split('=', 1)
    lid, _, frac = rest.partition('@')
    if lid[0] == 't' and lid[1:].replace('.', '').isdigit(): t = float(lid[1:])
    elif frac.startswith('+'): t = VH.SE(lid) + float(frac[1:])
    else:
        f = float(frac) if frac else 0.85
        t = VH.T(lid) + f * (VH.SE(lid) - VH.T(lid))
    img = VH.to8(VH.render(int(round(t * VH.FPS))))[..., ::-1]
    img = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_AREA)
    p = os.path.join(out, name + '.jpg'); cv2.imwrite(p, img, [cv2.IMWRITE_JPEG_QUALITY, 86])
    print('%s  t=%.2f  -> %s' % (name, t, os.path.relpath(p, os.path.dirname(out))))
