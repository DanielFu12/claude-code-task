"""素材层：素材登记（<集目录>/media.json）→ 切成 1920×1080 / 30fps 无音轨小段（assets/clips/<id>.mp4）→ 逐帧读取。

media.json 格式：
{"clips": {"<id>": {"src": "下载文件路径（work/src_dl/…，不入库）", "url": "原始页面", "title": "资料名",
                    "author": "作者/机构", "license": "CC BY 4.0", "in": 0.0, "out": 8.0,
                    "crop": [x0, y0, x1, y1] 或 null（源像素，裁台标/字幕/别家 logo）,
                    "label": "实拍 · 维基共享资源 作者", "quality": "1080p 原生", "notes": "审片结论"}}}
照片（src 为 .jpg/.png）：in 固定 0，out = 推拉时长（秒）；可选 "kb": [[x0,y0,x1,y1], [x0,y0,x1,y1]]
（起止取景框，源像素，自动修成 16:9）；缺省为居中最大 16:9 框缓推 8%。照片切出来的片段与视频片段用法相同。
python3 kit/media.py EP prepare    # 切段
python3 kit/media.py EP list       # 生成 素材清单.md
"""
import json, os, subprocess, sys
import numpy as np, cv2
from style import W, H, FPS


def load(ep):
    return json.load(open(os.path.join(ep, 'media.json')))['clips']


def clip_path(ep, cid):
    return os.path.join(ep, 'assets', 'clips', cid + '.mp4')


PHOTO_EXT = ('.jpg', '.jpeg', '.png', '.webp')


def is_photo(m):
    return m['src'].lower().endswith(PHOTO_EXT)


def _fit169(r, iw, ih):
    """把框 [x0,y0,x1,y1] 按中心修成 16:9，并收进图内"""
    x0, y0, x1, y1 = map(float, r); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w = max(x1 - x0, (y1 - y0) * W / H); w = min(w, iw, ih * W / H); h = w * H / W
    cx = min(max(cx, w / 2), iw - w / 2); cy = min(max(cy, h / 2), ih - h / 2)
    return np.array([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2])


def photo_clip(src, m, out):
    """照片推拉（Ken Burns）：从框 kb[0] 匀缓移到 kb[1]（源像素，自动修成 16:9），时长 out-in 秒。
    kb 缺省 = 居中最大 16:9 框缓慢推近 8%。不旋转、不加特效，只做淡缓的推拉/平移。"""
    img = cv2.imread(src, cv2.IMREAD_COLOR); ih, iw = img.shape[:2]
    if m.get('crop'):
        x0, y0, x1, y1 = m['crop']; img = img[y0:y1, x0:x1]; ih, iw = img.shape[:2]
    kb = m.get('kb')
    if kb:
        r0, r1 = _fit169(kb[0], iw, ih), _fit169(kb[1], iw, ih)
    else:
        r0 = _fit169([0, 0, iw, ih], iw, ih); c = (r0[:2] + r0[2:]) / 2; hw = (r0[2:] - r0[:2]) / 2 / 1.08
        r1 = np.concatenate([c - hw, c + hw])
    f = min(1.0, W * 1.02 / min(r0[2] - r0[0], r1[2] - r1[0]))      # 大图先缩到够用，避免逐帧缩放出锯齿
    if f < 1:
        img = cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_AREA); r0, r1 = r0 * f, r1 * f
    n = max(1, round((m['out'] - m['in']) * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(n):
        u = i / max(1, n - 1); u = u * u * (3 - 2 * u)          # 首尾缓、中间匀
        r = r0 + (r1 - r0) * u; s = W / (r[2] - r[0])
        M = np.float32([[s, 0, -r[0] * s], [0, s, -r[1] * s]])
        fr = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()


def prepare(ep):
    os.makedirs(os.path.join(ep, 'assets', 'clips'), exist_ok=True)
    for cid, m in load(ep).items():
        out = clip_path(ep, cid)
        if os.path.exists(out): continue
        if is_photo(m):
            photo_clip(os.path.join(ep, m['src']), m, out); print('photo', cid, out); continue
        vf = []
        if m.get('crop'):
            x0, y0, x1, y1 = m['crop']; vf.append(f'crop={x1 - x0}:{y1 - y0}:{x0}:{y0}')
        vf += [f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos', f'crop={W}:{H}', f'fps={FPS}', 'format=yuv420p']
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(m['in']), '-t', str(m['out'] - m['in']), '-i', os.path.join(ep, m['src']),
                        '-an', '-vf', ','.join(vf), '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', out], check=True)
        print('clip', cid, out)


def listing(ep):
    sites = 'Mixkit、Coverr' if any('Coverr' in m['license'] for m in load(ep).values()) else 'Mixkit'
    rows = ['# 素材清单', '', f'由 `kit/media.py list` 从 `media.json` 生成。只收 CC0 / 公有领域 / CC BY / CC BY-SA 和 {sites} 免费许可（逐条核对）；每条都已抽帧审过，只用下表的干净时段。', '',
            '| id | 资料 | 作者 / 机构 | 授权 | 可用时段（秒） | 裁切 | 画质 | 用途 | 画面标注 | 审片结论 |', '|---|---|---|---|---|---|---|---|---|---|']
    for cid, m in load(ep).items():
        rows.append(f"| `{cid}` | [{m['title']}]({m['url']}) | {m['author']} | {m['license']} | {m['in']}–{m['out']} | "
                    f"{m.get('crop') or '无'} | {m.get('quality', '')} | {'只作虚化底' if m.get('use') == 'blur_only' else '清晰镜头 / 虚化底'} | {m['label']} | {m.get('notes', '')} |")
    open(os.path.join(ep, '素材清单.md'), 'w').write('\n'.join(rows) + '\n')


class Reader:
    """顺序读帧为主（分块渲染时间单调递增），跳转时重新定位"""

    def __init__(self, path):
        self.path = path; self.cap = cv2.VideoCapture(path); self.pos = -1; self.cur = None; self.prev = None
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.cache = {}; self._uniq = None

    def get(self, i):
        i = int(max(0, min(i, self.n - 1)))
        if i == self.pos: return self.cur
        if i in self.cache: return self.cache[i]                              # 插帧时前后两帧来回取
        fr = self._read(i); self.cache[i] = fr
        if len(self.cache) > 4: self.cache.pop(next(iter(self.cache)))
        return fr

    def uniq(self):
        """去掉重复帧后的帧号表。24p 素材转成 30fps 时每 5 帧有 1 帧重复，正常速度看不出，放慢插帧时会变成每半秒停一下"""
        if self._uniq is None:
            cap = cv2.VideoCapture(self.path); prev = None; d = []
            while True:
                ok, fr = cap.read()
                if not ok: break
                g = cv2.cvtColor(cv2.resize(fr, (480, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
                d.append(np.abs(g - prev).mean() if prev is not None else 1e9); prev = g
            d = np.array(d); m = float(np.median(d[1:])) if len(d) > 1 else 0
            keep = np.arange(len(d)) if m < 0.5 else np.flatnonzero(d >= 0.05 * m)
            self._uniq = keep if 0.6 <= len(keep) / max(1, len(d)) < 0.95 else np.arange(len(d))
        return self._uniq

    def _read(self, i):
        if i < self.pos or i > self.pos + 30:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, i); self.pos = i - 1; self.cur = None
        while self.pos < i:
            ok, fr = self.cap.read()
            if not ok: break
            self.pos += 1; self.prev, self.cur = self.cur, fr
        return self.cur


class Footage:
    def __init__(self, ep):
        self.ep = ep; self.meta = load(ep); self.readers = {}; self.slow = []; self.uniqs = {}

    def length(self, cid):
        return self.meta[cid]['out'] - self.meta[cid]['in']

    def reader(self, cid):
        """只留最近用过的 4 条素材开着：每条解码器加帧缓存约 60–100 MB，全开着 4 个进程会把内存占满（S01E07 第 1 版渲染因此中断）"""
        r = self.readers.pop(cid, None)
        if r is None: r = Reader(clip_path(self.ep, cid)); r._uniq = self.uniqs.get(cid)
        self.readers[cid] = r
        while len(self.readers) > 4:
            k = next(iter(self.readers)); o = self.readers.pop(k); self.uniqs[k] = o._uniq; o.cap.release()
        return r

    def frame(self, cid, sec):
        """片段内第 sec 秒的画面 → float32 RGB"""
        fr = self.reader(cid).get(round(sec * FPS))
        return fr[..., ::-1].astype(np.float32) / 255

    def frame_smooth(self, cid, sec):
        """放慢的虚化底用：按小数帧位置混合前后两帧，推镜匀速滑动，不会一格一格地跳（四舍五入取帧时 0.3 倍速会同一帧连放 3 帧）"""
        r = self.reader(cid); u = r.uniq()
        x = sec * FPS * len(u) / max(1, r.n); k = int(np.floor(x)); w = x - k     # 只在不重复的帧之间插值，24p 素材按原始节奏匀速走
        k = min(k, len(u) - 1); a = r.get(u[k]).astype(np.float32)
        if w > 1e-3 and k + 1 < len(u):
            b = r.get(u[k + 1]).astype(np.float32); a = a * (1 - w) + b * w
        return a[..., ::-1] / 255

    @staticmethod
    def blur_dark(img, k=0.5):
        """信息图底：同场景素材高斯虚化 + 压暗约一半"""
        s = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        s = cv2.GaussianBlur(s, (0, 0), 7)
        return cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR) * k


if __name__ == '__main__':
    ep, cmd = sys.argv[1], sys.argv[2]
    {'prepare': prepare, 'list': listing}[cmd](ep)
