"""BrandEnding：全系列共用的片尾品牌动画（12 秒）。

直接调用仓库现成的 brand/outro.py（画面元素汇聚成官方 logo → logo 居中浮现 → 「巴芒价值」与「BUFFETT · MUNGER」
随 brand/outro_sting.wav 的重拍落下、扫过流光 → 细金线引出关注语 → 整体淡出）。粒子取样自官方 logo 透明通道，
最后显示的是 brand/logo_baman.png 原图。本系列按主分支 brand/BRAND.md 取片尾 logo 220px（CLAUDE.md 冲突表 C1）。
右上角标 Hud 由 kit/render.py 照常逐帧绘制（C2），随片尾整体淡出。
"""
import os
from style import BRAND_DIR
from outro import Outro, DUR, LAND, BRAND, SLOGAN, FADE, STING   # brand/outro.py

LOGO_PX = 220
assert os.path.exists(STING)


class BrandEnding:
    DUR, LAND, BRAND, SLOGAN, FADE, STING = DUR, LAND, BRAND, SLOGAN, FADE, STING

    def __init__(self, last_frame, t0):
        """last_frame：片尾前最后一帧（float32 RGB 0..1，不含角标）；t0：片尾起点（秒）"""
        self.o = Outro(last_frame, logo_px=LOGO_PX); self.t0 = t0

    def render(self, t):
        return self.o.render(t - self.t0).astype('float32')

    def hud_alpha(self, t):
        """角标跟随片尾整体淡出"""
        u = t - self.t0
        if u < FADE: return 1.0
        return max(0.0, 1 - (u - FADE) / (DUR - 0.05 - FADE))
