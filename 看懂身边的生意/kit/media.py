"""素材层：素材登记（<集目录>/media.json）→ 切成 1920×1080 / 30fps 无音轨小段（assets/clips/<id>.mp4）→ 逐帧读取。

media.json 格式：
{"clips": {"<id>": {"src": "下载文件路径（work/src_dl/…，不入库）", "url": "原始页面", "title": "资料名",
                    "author": "作者/机构", "license": "CC BY 4.0", "in": 0.0, "out": 8.0,
                    "crop": [x0, y0, x1, y1] 或 null（源像素，裁台标/字幕/别家 logo）,
                    "label": "实拍 · 维基共享资源 作者", "quality": "1080p 原生", "notes": "审片结论"}}}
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


def prepare(ep):
    os.makedirs(os.path.join(ep, 'assets', 'clips'), exist_ok=True)
    for cid, m in load(ep).items():
        out = clip_path(ep, cid)
        if os.path.exists(out): continue
        vf = []
        if m.get('crop'):
            x0, y0, x1, y1 = m['crop']; vf.append(f'crop={x1 - x0}:{y1 - y0}:{x0}:{y0}')
        vf += [f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos', f'crop={W}:{H}', f'fps={FPS}', 'format=yuv420p']
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(m['in']), '-t', str(m['out'] - m['in']), '-i', os.path.join(ep, m['src']),
                        '-an', '-vf', ','.join(vf), '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', out], check=True)
        print('clip', cid, out)


def listing(ep):
    rows = ['# 素材清单', '', '由 `kit/media.py list` 从 `media.json` 生成。只收 CC0 / 公有领域 / CC BY / CC BY-SA；每条都已抽帧审过，只用下表的干净时段。', '',
            '| id | 资料 | 作者 / 机构 | 授权 | 可用时段（秒） | 裁切 | 画质 | 用途 | 画面标注 | 审片结论 |', '|---|---|---|---|---|---|---|---|---|---|']
    for cid, m in load(ep).items():
        rows.append(f"| `{cid}` | [{m['title']}]({m['url']}) | {m['author']} | {m['license']} | {m['in']}–{m['out']} | "
                    f"{m.get('crop') or '无'} | {m.get('quality', '')} | {'只作虚化底' if m.get('use') == 'blur_only' else '清晰镜头 / 虚化底'} | {m['label']} | {m.get('notes', '')} |")
    open(os.path.join(ep, '素材清单.md'), 'w').write('\n'.join(rows) + '\n')


class Reader:
    """顺序读帧为主（分块渲染时间单调递增），跳转时重新定位"""

    def __init__(self, path):
        self.path = path; self.cap = cv2.VideoCapture(path); self.pos = -1; self.cur = None
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))

    def get(self, i):
        i = int(max(0, min(i, self.n - 1)))
        if i == self.pos: return self.cur
        if i < self.pos or i > self.pos + 30:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, i); self.pos = i - 1
        while self.pos < i:
            ok, fr = self.cap.read()
            if not ok: break
            self.pos += 1; self.cur = fr
        return self.cur


class Footage:
    def __init__(self, ep):
        self.ep = ep; self.meta = load(ep); self.readers = {}; self.slow = []

    def length(self, cid):
        return self.meta[cid]['out'] - self.meta[cid]['in']

    def frame(self, cid, sec):
        """片段内第 sec 秒的画面 → float32 RGB"""
        if cid not in self.readers: self.readers[cid] = Reader(clip_path(self.ep, cid))
        fr = self.readers[cid].get(round(sec * FPS))
        return fr[..., ::-1].astype(np.float32) / 255

    @staticmethod
    def blur_dark(img, k=0.5):
        """信息图底：同场景素材高斯虚化 + 压暗约一半"""
        s = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        s = cv2.GaussianBlur(s, (0, 0), 7)
        return cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR) * k


if __name__ == '__main__':
    ep, cmd = sys.argv[1], sys.argv[2]
    {'prepare': prepare, 'list': listing}[cmd](ep)
