# 人走过石拱的镜头（crowd）补强：补帧会让走动的小人带重影，这里把“有人的那一条”按半帧步长逐帧真渲，再贴回原来的画面 → work/r3/crowd2_<v|h>，300 帧
# PYTHONPATH=bpy 目录 python3 src3d/crowd2.py v|h
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); o = sys.argv[1]; sys.argv = [sys.argv[0], 'none']
import arch3d as B, numpy as np, cv2
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as wv
B.PTS.clear(); _, dur, an = B.SH['crowd'](o == 'v'); S = B.C.scene; src = os.path.join(B.WORK, 'r3', 'crowd_' + o); out = os.path.join(B.WORK, 'r3', 'crowd2_' + o); tmp = os.path.join(B.WORK, 'crowd2_tmp_' + o); os.makedirs(out, exist_ok=True); os.makedirs(tmp, exist_ok=True)
an(0); B.C.view_layer.update(); A = B.Arch.__init__.__defaults__; z = B.PTS and 0; lo, hi = [], []
import re; P0 = [x for x in B.D.objects if x.type == 'MESH']; P0 = max((x.matrix_world @ Vector(c)).z for x in P0 for c in x.bound_box if abs(x.dimensions.x - 3.5) < 0.06)
pts = [wv(S, S.camera, Vector((x, y, h))) for x in (-2.0, 2.0) for y in (-0.55, 0.55) for h in (P0 + 0.0, P0 + 0.78)]
y0 = min(p.y for p in pts if 1) ; ya = max(0, y0 - 0.004); yb = min(1, max(p.y for p in pts) + 0.01); xa = max(0, min(p.x for p in pts)); xb = min(1, max(p.x for p in pts)); print('strip', xa, xb, ya, yb, flush=True)
R = S.render; R.use_border = True; R.use_crop_to_border = False; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = xa, xb, ya, yb; n = 300
for i in range(n):
    q = os.path.join(out, '%05d.jpg' % i)
    if os.path.exists(q): continue
    f = min(i / 2, 149.0); an(f / B.FPS); B.C.view_layer.update(); p = os.path.join(tmp, '%05d.jpg' % i); B.shoot(p); s = cv2.imread(p).astype(np.float32); a = cv2.imread(os.path.join(src, '%05d.jpg' % int(f))).astype(np.float32); b = cv2.imread(os.path.join(src, '%05d.jpg' % min(149, int(f) + 1))).astype(np.float32); g = a + (b - a) * (f - int(f))
    H, W = s.shape[:2]; yy = 1 - (np.arange(H) + .5) / H; xx = (np.arange(W) + .5) / W; e = 8 / H; m = np.clip(np.minimum(yy - ya, yb - yy) / e - .25, 0, 1)[:, None] * np.clip(np.minimum(xx - xa + (xa <= 0), xb - xx + (xb >= 1)) / (8 / W) - .25, 0, 1)[None]
    cv2.imwrite(q, np.clip(g + (s - g) * m[..., None], 0, 255).astype(np.uint8), [1, 95])
J = json.load(open(os.path.join(src, 'info.json'))); J['n'] = n; json.dump(J, open(os.path.join(out, 'info.json'), 'w')); print('ok crowd2', o, flush=True)
