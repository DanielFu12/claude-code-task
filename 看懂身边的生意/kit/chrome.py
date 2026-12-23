"""常驻包装层：ChapterTag（左上章节牌 + 进度刻度）、Subtitle（底部字幕）、SourceLabel（素材来源小字）。
右上品牌角标不在这里画——由 kit/render.py 每帧调用 brand.Hud().draw(frame, t)。"""
import re
from style import (YELLOW, WHITE, GREY, DARK, BLACK, SUB_Y, DUR, XFADE, prog, fade_out, life, fill, cl)
from canvas import text_width


class ChapterTag:
    """chapters = [dict(no='01', name='一碗面的账', t0=0.0, t1=30.0, beats=[('拆开算账', 4.2), ...]), ...]
    换章：章号 + 章名淡入，刻度全灰；旁白说到节拍时，子节拍名出现、对应刻度逐格点亮（先出后入）。"""
    X, Y = 60, 62            # 章号牌左缘、文字中线
    BOX = (58, 40)
    NAME_PX, BEAT_PX = 34, 34
    TICK_Y, TICK_W, TICK_H, TICK_GAP = 106, 42, 5, 12

    def __init__(self, chapters, t_end=None):
        self.ch = chapters; self.t_end = t_end

    def draw(self, cv, t):
        for c in self.ch:
            if c['t0'] <= t < c['t1']:
                self._draw(cv, t, c); return

    def _draw(self, cv, t, c):
        a = life(t, c['t0'], c['t1'] - XFADE if c['t1'] < 1e8 else None)
        if self.t_end is not None: a *= fade_out(t, self.t_end)
        if a <= 0.003: return
        x, y = self.X, self.Y; bw, bh = self.BOX
        # 亮画面上的可读性：牌子背后一层很淡的柔和暗角（不是底板，看不出边）
        wmax = bw + 16 + text_width(c['name'], 'sans_b', self.NAME_PX) + 36 + max(
            [text_width(b, 'sans_b', self.BEAT_PX) for b, _ in c.get('beats', [])] or [0])
        cv.shadow(x - 10, y - 30, x + wmax + 10, self.TICK_Y + 12, a=0.42 * a, sigma=26, dy=0)
        cv.shadow(x, y - bh / 2, x + bw, y + bh / 2, a=0.25 * a, sigma=8, dy=3)
        cv.rect(x, y - bh / 2, x + bw, y + bh / 2, YELLOW, a, r=7)
        cv.text(c['no'], x + bw / 2, y, 26, 'sans_k', BLACK, a, 'm', kind='tag')
        xn = x + bw + 16
        cv.text(c['name'], xn, y, self.NAME_PX, 'sans_b', WHITE, a, 'l', shadow=0.6, kind='tag')
        xd = xn + text_width(c['name'], 'sans_b', self.NAME_PX) + 18
        beats = c.get('beats', [])
        cur = [i for i, (_, tb) in enumerate(beats) if tb is not None and tb <= t]
        if cur:
            i = cur[-1]; tb = beats[i][1]
            cv.rect(xd, y - 17, xd + 2.5, y + 17, GREY, a * 0.8 * prog(t, beats[0][1]), r=1)
            # 先出后入：上一个子节拍 0.3 秒淡出，新的随后淡入
            if i > 0:
                ao = fade_out(t, tb)
                if ao > 0.003: cv.text(beats[i - 1][0], xd + 18, y, self.BEAT_PX, 'sans_b', YELLOW, a * ao, 'l', shadow=0.6, kind='tag')
            ai = prog(t, tb + (XFADE * 0.6 if i > 0 else 0))
            cv.text(beats[i][0], xd + 18, y, self.BEAT_PX, 'sans_b', YELLOW, a * ai, 'l', shadow=0.6, kind='tag')
        # 进度刻度：已完成黄、未完成灰，点亮时由左向右填充
        for k, (_, tb) in enumerate(beats):
            x0 = x + k * (self.TICK_W + self.TICK_GAP); y0 = self.TICK_Y
            cv.rect(x0, y0, x0 + self.TICK_W, y0 + self.TICK_H, GREY, a * 0.55, r=2.5)
            p = fill(t, tb, DUR) if tb is not None else 0
            if p > 0: cv.rect(x0, y0, x0 + self.TICK_W * p, y0 + self.TICK_H, YELLOW, a, r=2.5)


PUNCT = '，。？！；：、,.?!;:'


SENT_END = set('。？！；…')


def _soft_cut(s):
    """超长分句对半拆：优先在书名号 / 引号的外沿、“的”字后面断开，不拆散《…》（S01E06 出现过“……施行的《”）"""
    mid = len(s) / 2; best = (1e9, len(s) // 2)
    for k in range(4, len(s) - 3):
        if s[:k].count('《') > s[:k].count('》') or s[:k].count('“') > s[:k].count('”'): continue
        d = abs(k - mid) + (0 if s[k] in '《“' or s[k - 1] in '》”' else 2 if s[k - 1] == '的' else 8)
        if d < best[0]: best = (d, k)
    return best[1]


def split_cues(text, max_chars=24, merge=18):
    """一句旁白 → 字幕分句。按标点断，标点不上屏；逗号隔开的短分句合并成一屏（中间空一格），
    合并后不超过 merge 字（18 字约 1000px）——避免“四块”这种不到 1 秒的闪屏；超过 max_chars 再对半断。
    返回 [(分句文本, 起始字下标)]"""
    out = []; start = 0; buf = ''
    for i, ch in enumerate(text):
        if ch in PUNCT:
            if buf.strip(): out.append([buf, start, ch in SENT_END])
            elif out and ch in SENT_END: out[-1][2] = True
            buf = ''; start = i + 1
        else:
            if not buf: start = i
            buf += ch
    if buf.strip(): out.append([buf, start, True])
    merged = []
    for s, k, end in out:
        lim = merge
        if merged and merged[-1][0].count('“') > merged[-1][0].count('”'): lim = max_chars      # 引号没收口：放宽到一屏上限，不让后半截引语单独闪过
        if merged and not merged[-1][2] and len(merged[-1][0]) + 1 + len(s) <= lim:
            merged[-1][0] += '\u3000' + s; merged[-1][2] = end
        else:
            merged.append([s, k, end])
    res = []
    for s, k, _ in merged:
        s2 = s
        while len(s2) > max_chars:
            cut = _soft_cut(s2)
            res.append((s2[:cut], k)); k += cut; s2 = s2[cut:]
        res.append((s2, k))
    return res


class Subtitle:
    """cues = [(文本, t0, t1)]；底部居中，Noto Sans SC Bold 56px 白字 + 黑描边 + 投影，单行，硬切。"""
    PX = 56

    def __init__(self, cues):
        self.cues = cues

    def draw(self, cv, t):
        for s, t0, t1 in self.cues:
            if t0 <= t < t1:
                cv.text(s, 960, SUB_Y, self.PX, 'sans_b', WHITE, 1.0, 'm', stroke=3, shadow=0.55, kind='sub')
                return


LABEL_OK = ('实拍', 'AI 复原示意', '示意')


class SourceLabel:
    """素材镜头右下角来源小字。text 必须以「实拍」「AI 复原示意」「示意」开头，可接“ · 资料名”（一行写完）。"""
    PX = 22

    def __init__(self, text):
        assert text.split(' · ')[0] in LABEL_OK, '来源标注必须是 实拍 / AI 复原示意 / 示意：%s' % text
        bad = [w for w in ('.md', 'docs/', 'research', '本片', '同上') if w in text]
        if '_' in text.split('Flickr ')[0]: bad.append('_')      # Flickr 作者名里可以有下划线（署名要照原样写）
        assert not bad, '来源小字里不能出现制作备注或文件名：%s' % text
        self.s = text

    def draw(self, cv, t, a=1.0):
        if a <= 0.003: return
        w = text_width(self.s, 'sans_m', self.PX)
        x1, yc = 1880, 914; x0 = x1 - w - 26
        cv.rect(x0, yc - 18, x1, yc + 18, DARK, 0.58 * a, r=7)
        cv.text(self.s, (x0 + x1) / 2, yc, self.PX, 'sans_m', (0.92, 0.92, 0.92), a, 'm', kind='label')
