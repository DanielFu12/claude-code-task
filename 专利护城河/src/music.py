"""原创配乐：按旁白时间线写 MIDI → FluidSynth(FluidR3 GM) 渲染 → 叠加合成低频冲击/气声 → 卷积混响。
第 09 期起按用户要求加强“唤醒感”：96 BPM（每拍 0.625 秒），全片铺一层持续律动（drive：低音弦乐八分音符固定音型 +
底鼓 + 低音通鼓过门 + 十六分音符拨弦 / 钢琴琶音，按段落分三档强度），每章前两小节弦乐与通鼓渐强（riser），
章节句首和关键数字用太鼓 + 定音鼓 + 铜管短促和弦；D 小调为主，答案段转 D 大调推到最高点。
重拍直接取旁白里某个字的发声时刻。没有镲片、没有高频扫频。
python3 src/music.py WORK → WORK/music.wav（48k 立体声）、WORK/hits.json（给画面用的重拍时刻）
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
import pretty_midi as pm
from scipy.signal import butter, sosfilt, fftconvolve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timeline import TL, BEAT, BAR

WORK = sys.argv[1]; tl = TL(WORK); TOTAL = tl.total
SR = 48000; SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
mid = pm.PrettyMIDI(initial_tempo=96)
INS = {}


def ins(name, prog, drum=False):
    if name not in INS:
        INS[name] = pm.Instrument(program=prog, is_drum=drum, name=name); mid.instruments.append(INS[name])
    return INS[name]


def note(name, p, t0, t1, v):
    if t1 <= t0 or v <= 0: return
    ins(name, PROG[name]).notes.append(pm.Note(int(np.clip(v, 1, 127)), int(p), float(t0), float(t1)))


def cc(name, t, val, num=11):
    ins(name, PROG[name]).control_changes.append(pm.ControlChange(num, int(np.clip(val, 0, 127)), float(t)))


def ramp(name, t0, t1, v0, v1, n=24):
    for i in range(n + 1): cc(name, t0 + (t1 - t0) * i / n, v0 + (v1 - v0) * i / n)


PROG = dict(piano=0, celesta=8, strings=48, slow=49, cello=42, bass=43, pizz=45, timp=47, choir=52, horn=60,
            brass=61, pad=89, taiko=116, harp=46)
NOTE = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), 'sus2': (0, 2, 7), 'sus4': (0, 5, 7), 'add9': (0, 4, 7, 14), 'madd9': (0, 3, 7, 14),
        'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10)}


def parse(c):
    r = c[:2] if len(c) > 1 and c[1] in '#b' else c[:1]
    return NOTE[r], QUAL[c[len(r):]]


def voicing(c, lo=50, n=4):
    r, iv = parse(c); pcs = sorted({(r + x) % 12 for x in iv}); out = []; p = lo
    while len(out) < n:
        if p % 12 in pcs: out.append(p)
        p += 1
    return out


def root(c, oct_=36):
    r, _ = parse(c); return oct_ + r


def grid(t): return round(t / BEAT) * BEAT
def bars(t0, t1, prog):
    """把和弦进行按小节铺到 [t0,t1)，返回 [(chord, s, e)]"""
    out = []; t = t0; i = 0
    while t < t1 - 1e-6:
        e = min(t + BAR, t1); out.append((prog[i % len(prog)], t, e)); t += BAR; i += 1
    return out


def pad(t0, t1, prog, v=46, lo=50, name='strings', bassname='bass', bv=None):
    for c, s, e in bars(t0, t1, prog):
        for p in voicing(c, lo): note(name, p, s, e + 0.08, v)
        if bassname: note(bassname, root(c, 38), s, e + 0.05, bv or v + 4)


def piano_motif(t0, tonic=62, v=58, major=False, step=BEAT):
    seq = [0, 7, 3, 2] if not major else [0, 7, 4, 2]
    for i, d in enumerate(seq):
        note('piano', tonic + d, t0 + i * step, t0 + i * step + step * (2.4 if i == 3 else 1.4), v - i * 3)


def arp(t0, t1, prog, v=44, lo=62, step=BEAT / 2, name='piano', pat=(0, 1, 2, 1, 3, 2, 1, 2)):
    for c, s, e in bars(t0, t1, prog):
        ps = voicing(c, lo, 4); t = s; k = 0
        while t < e - 1e-6:
            note(name, ps[pat[k % len(pat)] % 4], t, t + step * 1.6, v + (6 if k % 4 == 0 else 0)); t += step; k += 1


def ostinato(t0, t1, prog, v=50, step=BEAT / 2, name='cello', oct_=38, accent=4):
    for c, s, e in bars(t0, t1, prog):
        t = s; k = 0
        while t < e - 1e-6:
            note(name, root(c, oct_) + (12 if k % 8 == 6 else 0), t, t + step * 0.8, v + (10 if k % accent == 0 else 0))
            t += step; k += 1


def pulse(t0, t1, v=40, every=BEAT):
    """很轻的低鼓脉冲（GM 鼓：36 底鼓）"""
    t = t0
    while t < t1 - 1e-6:
        ins('drums', 0, True).notes.append(pm.Note(int(v), 36, float(t), float(t + 0.2))); t += every


def timp(t, p=38, v=90, roll=0.0):
    if roll > 0:
        n = int(roll / 0.07)
        for i in range(n): note('timp', p, t - roll + i * 0.07, t - roll + i * 0.07 + 0.1, 25 + 60 * i / n)
    note('timp', p, t, t + 2.5, v)


HITS = {}   # name -> time（画面用）
SUBS = []   # (t, gain, kind)

# ─────────────────────────── 时刻表 ───────────────────────────
TITLE = tl.SE('o5') + 0.55; HITS['title'] = TITLE
G = lambda lid: grid(tl.S(lid) - BEAT)
END = tl.SE('z2') + 0.8; HITS['logo'] = END                   # 片尾起点（成片里由 brand/outro.py 接管）
LAND = grid(END + 2.25); HITS['logo_land'] = LAND
BRAND = LAND + 2 * BEAT; HITS['brand'] = BRAND
SLOGAN = BRAND + 3 * BEAT; HITS['slogan'] = SLOGAN
FADE = TOTAL - 1.8; HITS['fade'] = FADE


def hit(name, lid, word, v=80, boom=0.0, end=False):
    t = tl.WT(lid, word, end=end); HITS[name] = t
    if v: timp(t, 38, v)
    if boom: SUBS.append((t, boom, 'boom'))
    return t



def drum(p, t, v, d=0.25):
    ins('drums', 0, True).notes.append(pm.Note(int(np.clip(v, 1, 127)), int(p), float(t), float(t + d)))


def drive(t0, t1, prog, level=1, v=40):
    """持续律动：level 1 = 八分音符低音固定音型 + 每小节一记底鼓；2 = + 第三拍底鼓、第四拍后半低音通鼓、十六分音符拨弦琶音；
    3 = + 太鼓（每拍）与弦乐短促八分音符。"""
    ostinato(t0, t1, prog, v, step=BEAT / 2, name='cello', oct_=38, accent=4)
    for c, s, e in bars(t0, t1, prog):
        drum(36, s, v + 18)
        if level >= 2:
            if s + 2 * BEAT < e: drum(36, s + 2 * BEAT, v + 8)
            if s + 3.5 * BEAT < e: drum(45, s + 3.5 * BEAT, v + 4, 0.15)
        if level >= 3:
            for k in range(4):
                if s + k * BEAT < e: note('taiko', 48 if k % 2 == 0 else 45, s + k * BEAT, s + k * BEAT + 0.3, v + (16 if k == 0 else 4))
            ps = voicing(c, 50, 3); tt = s
            while tt < e - 1e-6:
                for p_ in ps: note('strings', p_, tt, tt + BEAT * 0.3, v - 2)
                tt += BEAT / 2
    if level >= 2:
        arp(t0, t1, prog, v - 8, lo=62, name='pizz', step=BEAT / 4, pat=(0, 1, 2, 3, 2, 1, 2, 3))


def riser(t1, bars_=2, v0=30, v1=96):
    """章节前的渐强：弦乐长音 + 通鼓滚奏（低 → 高）+ 气声，落在 t1。"""
    t0 = t1 - bars_ * BAR
    for p_ in voicing('A', 45, 4): note('slow', p_, t0, t1, 60)
    ramp('slow', t0, t1, v0, v1)
    n = int(bars_ * 8); 
    for i in range(n):
        tt = t0 + i * BAR * bars_ / n; drum((41, 43, 45, 47)[min(3, i * 4 // n)], tt, 30 + 60 * i / n, 0.12)
    SUBS.append((t1 - 1.6, 0.6, 'swell'))
    ramp('slow', t1, t1 + 0.05, v1, 100)


def stab(t, chord='Dm', v=74):
    for p_ in voicing(chord, 38, 3) + voicing(chord, 62, 4): note('brass', p_, t, t + BEAT * 0.9, v)
    note('taiko', 45, t, t + 0.5, v + 10)


def chapter(lid, chord='Dm', boom=0.6):
    t = tl.WT(lid, CHAPKEY[lid]); HITS['gate_' + lid] = t
    timp(t, 38, 92); stab(t, chord, 78); SUBS.append((t, boom, 'boom'))
    return t


CHAPKEY = {'a1': '绕得开吗', 'b1': '还能围多久', 'c1': '守得住吗', 's1': '不公开', 'g1': '两家中国药企', 'v1': '一张清单', 'z1': '回到片名的问题'}

# 引子 · 发明的人没守住，不做手机的在收钱：萨松的相机（钢片琴，好奇）→ 柯达破产（下沉）→ 高通（拨弦像硬币一样一下下落）→ 片名最大的重拍
prO = ['Dm', 'Bb', 'F', 'C']
note('pad', 38, 0.0, TITLE, 30); ramp('pad', 0.0, 2.0, 30, 100)
drive(tl.T('o1'), tl.T('o2'), prO, 1, 36)
hit('date', 'o1', '一九七五年十二月', 50)
for k_, w in enumerate(('三公斤多', '一万个像素', '二十三秒')):
    t = tl.WT('o1', w); HITS['spec%d' % k_] = t; note('celesta', (74, 77, 81)[k_], t, t + 1.2, 54)
hit('first', 'o1', '公认的', 66, 0.3)
drive(tl.T('o2'), tl.T('o3'), ['Dm', 'Gm', 'A', 'Dm'], 2, 38)
hit('leader', 'o2', '领先者', 58)
hit('crush', 'o2', '冲垮的', 70, 0.35)
hit('bk', 'o2', '破产保护', 80, 0.5); timp(HITS['bk'], 34, 92)
drive(tl.T('o3'), TITLE - 2 * BAR, ['F', 'C', 'Dm', 'Bb'], 2, 40)
hit('qcom', 'o3', '高通', 60); stab(HITS['qcom'], 'F', 58)
hit('sell', 'o3', '卖掉手机业务', 66, 0.3)
hit('pay', 'o4', '交专利费', 62)
tq = hit('qtl', 'o4', '五十六亿美元', 72, 0.4)
for i in range(6): note('celesta', (79, 81, 84, 86, 88, 91)[i], tq + 0.12 * i, tq + 0.12 * i + 0.5, 44)
hit('m72', 'o4', '百分之七十二', 66)
hit('notguard', 'o5', '却没守住', 62)
hit('collect', 'o5', '却一直从别人', 66)
hit('why', 'o5', '技术领先', 74, 0.4)
riser(TITLE, 2)
timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.1, 'boom'))
stab(TITLE, 'Dm', 92)
for p in voicing('Dm', 50, 4): note('slow', p, TITLE, G('p1'), 48)

# 01 技术本身不收钱：复制品一圈圈冒出来（拨弦）→ 价格战（下行）→ 两种办法 → 交易 → 秘密 → 四件事 → 围栏立起来（定音鼓）
P1 = G('p1'); prP = ['F', 'C', 'Dm', 'Bb']
pad(P1, G('a1'), prP, 34, name='strings', bassname='bass', bv=36)
drive(P1, G('a1') - 2 * BAR, prP, 1, 36)
hit('earn', 'p1', '一直替你赚钱', 58)
tc = hit('copy', 'p2', '别人也能用', 0)
for i in range(8): note('pizz', (62, 65, 67, 69, 72, 74, 77, 79)[i], tc + i * 0.08, tc + i * 0.08 + 0.4, 50)
hit('same', 'p2', '一样的东西', 58)
hit('eaten', 'p2', '吃掉了', 72, 0.4)
hit('cant', 'p3', '别人不能用', 70, 0.35)
hit('law', 'p3', '法律不许', 62); hit('know', 'p3', '别人不知道', 62)
hit('deal', 'p4', '一笔交易', 64)
hit('open', 'p4', '公开给全社会', 58)
hit('y20', 'p4', '二十年', 70, 0.35)
hit('limit', 'p5', '一是有期限', 58); hit('anyone', 'p5', '谁都可以照着做', 66, 0.3)
hit('secret', 'p6', '技术秘密', 60)
hit('steal', 'p6', '偷来的', 62); hit('rev', 'p6', '倒推出来的', 66)
hit('lead', 'p7', '技术领先', 58); hit('catch', 'p7', '别人迟早追得上', 66, 0.3)
hit('biz', 'p7', '把技术做成生意的本事', 60)
tf = hit('fence', 'p8', '一道围栏', 80, 0.5)
for i in range(5): note('harp', 62 + (0, 4, 7, 11, 14)[i], tf + i * BEAT / 3, tf + i * BEAT / 3 + 1.0, 48)
hit('noenter', 'p8', '别人不能进来用', 66)
for k_, key in enumerate(('绕得开吗', '还能立多久', '你守得住吗')):
    t = tl.WT('p9', key); HITS['ask%d' % k_] = t; note('celesta', (74, 77, 81)[k_], t, t + 1.4, 58); drum(45 + 2 * k_, t, 70, 0.2)
riser(G('a1'), 2)

# 02 绕得开吗：另一条路（拨弦流动）→ 标准（铜管）→ 收费（钢片琴）→ 柯达被绕开（下沉）→ ARM
A1 = G('a1'); prA = ['Dm', 'Bb', 'F', 'C']
pad(A1, G('b1'), prA, 34, name='strings', bassname='bass', bv=38)
drive(A1, G('b1') - 2 * BAR, prA, 2, 38)
chapter('a1', 'Dm')
hit('other', 'a1', '换一个办法', 60)
hit('decor', 'a1', '只是摆设', 66, 0.3)
hit('std', 'a2', '通信标准', 62); stab(HITS['std'], 'F', 60)
hit('sep', 'a2', '标准必要专利', 74, 0.4)
hit('phone', 'a3', '按整部手机的售价', 62)
hit('p325', 'a3', '百分之三点二五', 64)
hit('cap', 'a3', '最多按五百美元算', 66, 0.3)
hit('fee16', 'a3', '最多收十六美元多', 70)
hit('king', 'a4', '这一行的霸主', 58)
hit('nofilm', 'a4', '根本不用胶卷', 72, 0.4)
hit('block', 'a4', '也拦不住', 66, 0.3)
hit('k525', 'a5', '五点二五亿美元', 66)
hit('notbiz', 'a5', '不是你原来的生意', 74, 0.45)
hit('arm', 'a6', 'ARM', 58)
hit('sw', 'a6', '连软件一起换', 66, 0.3)
hit('arm26', 'a6', '二十六亿美元', 70, 0.35)
hit('risc', 'a7', '免费开放的', 62)
hit('must', 'a8', '大家必须走的路', 66); hit('swap', 'a8', '可以换掉的路', 66, 0.3)
riser(G('b1'), 2)

# 03 还能围多久：倒计时（每拍一声木鱼般的低音通鼓）→ 立普妥悬崖（低沉重拍）→ 修美乐延长 → 还是掉了
B1 = G('b1'); prB = ['Dm', 'C', 'Bb', 'A']
pad(B1, G('c1'), prB, 34, name='strings', bassname='bass', bv=38)
drive(B1, G('c1') - 2 * BAR, prB, 2, 38)
chapter('b1', 'Dm')
tcd = tl.WT('b1', '从立起来那天起')
for i in range(8): drum(45 - (i % 2) * 2, tcd + i * BEAT / 2, 58 + 2 * i, 0.12)
hit('count', 'b1', '倒计时', 70, 0.35)
hit('lip', 'b2', '立普妥', 58)
hit('lip1000', 'b2', '一千亿美元', 66)
hit('loe', 'b3', '独占期结束', 72, 0.4)
hit('l395', 'b3', '三十九点五亿美元', 80, 0.55); timp(HITS['l395'], 34, 92)
hit('cliff', 'b4', '专利悬崖', 74, 0.4)
hit('key317', 'b4', '三百一十七亿美元', 66)
hit('k2028', 'b4', '二零二八年底', 70, 0.3)
hit('move', 'b5', '把围栏往后挪', 60)
hit('follow', 'b5', '一百多项后续专利', 66, 0.3)
hit('h2023', 'b5', '挡到了二零二三年', 62)
hit('jungle', 'b6', '专利丛林', 62)
hit('court', 'b6', '驳回了', 60)
hit('h144', 'b6', '一百四十四亿美元', 78, 0.5)
riser(G('c1'), 2)

# 04 守得住吗：闯入（太鼓）→ 宝丽来赢（铜管）→ 规则改了（低沉）→ 发改委
C1 = G('c1'); prC = ['Gm', 'Dm', 'Bb', 'A']
pad(C1, G('s1'), prC, 34, name='strings', bassname='bass', bv=38)
drive(C1, G('s1') - 2 * BAR, prC, 2, 38)
chapter('c1', 'Gm')
hit('intrude', 'c1', '有人闯进来', 66)
hit('sue', 'c1', '要靠打官司', 70, 0.3)
hit('inst', 'c2', '即时成像相机', 58)
hit('suit', 'c2', '宝丽来随即起诉', 66, 0.3)
hit('seven', 'c3', '七项专利', 70); stab(HITS['seven'], 'Gm', 64)
hit('exit', 'c3', '彻底退出', 74, 0.45)
hit('p925', 'c3', '九点二五亿美元', 80, 0.5)
hit('change', 'c4', '法律也能改', 72, 0.4)
hit('cl', 'c5', '强制许可', 66, 0.3)
hit('r8800', 'c5', '八千八百卢比', 76, 0.45)
hit('fine', 'c6', '六十点八八亿元', 78, 0.5); timp(HITS['fine'], 34, 90)
hit('b65', 'c6', '百分之六十五', 64)
riser(G('s1'), 2)

# 05 另一条路：不公开：音色变暗（降 B，低音弦乐 + 钢片琴的神秘感）→ Waymo（更紧，level 3）→ 可乐实验（一亮）
S1 = G('s1'); prS = ['Bb', 'Gm', 'Eb', 'F']
pad(S1, G('g1'), prS, 34, name='strings', bassname='bass', bv=38)
drive(S1, tl.T('s3'), prS, 1, 36)
chapter('s1', 'Bb')
hit('vault', 's1', '保险库', 62)
hit('nolimit', 's2', '没有期限', 58)
hit('noins', 's2', '也没有保险', 66, 0.3)
hit('noback', 's2', '就收不回来了', 70, 0.35)
drive(tl.T('s3'), tl.T('s5') - 0.4, ['Dm', 'Gm', 'A', 'Dm'], 3, 36)
hit('files', 's3', '一万四千多份', 74, 0.45)
hit('uber', 's3', '被优步收购了', 66)
hit('settle', 's4', '和解', 66, 0.3)
hit('deny', 's4', '一直否认', 58)
hit('jail', 's4', '被判刑十八个月', 76, 0.45)
hit('pardon', 's4', '获得特赦', 60)
drive(tl.T('s5') - 0.4, G('g1') - 2 * BAR, ['F', 'C', 'Bb', 'C'], 1, 36)
hit('remain', 's5', '你还剩什么', 62)
hit('label', 's5', '标出牌子', 62)
hit('changed', 's5', '人们的选择就变了', 70, 0.35)
hit('brandw', 's5', '主要是品牌', 72, 0.4)
for k_, key in enumerate(('倒推出来', '管不管得住', '你还剩什么')):
    t = tl.WT('s6', key); HITS['sask%d' % k_] = t; note('celesta', (74, 77, 81)[k_], t, t + 1.2, 54); drum(45 + 2 * k_, t, 62, 0.2)
riser(G('g1'), 2)

# 06 中国考题：稍收（level 1），“过 / 问号”各一声；片仔癀下滑一记低沉的重拍
G1 = G('g1'); prG = ['Dm', 'Gm', 'Bb', 'A']
pad(G1, G('v1'), prG, 34, name='strings', bassname='bass', bv=36)
drive(G1, G('v1') - 2 * BAR, prG, 1, 36)
for c, s_, e_ in bars(tl.T('g2'), tl.T('g10'), prG): note('horn', root(c, 50), s_, e_, 38)
chapter('g1', 'Dm', 0.4)
hit('hr', 'g2', '恒瑞医药', 58)
hit('vbp', 'g2', '百分之五十二', 66, 0.3)
hit('inn', 'g3', '一百六十三亿元', 64)
hit('lic', 'g3', '三十四亿元', 60)
hit('pd1', 'g4', '十五款', 62)
hit('n24', 'g5', '二十四款', 60); hit('rd87', 'g5', '八十七亿元', 62)
hit('nhsa', 'g6', '百分之六十三', 66, 0.3)
hit('pzh', 'g7', '片仔癀', 60)
hit('state', 'g7', '受国家秘密保护', 64)
for k_, (lid, w, nth) in enumerate((('g5', '基本过了', 0), ('g7', '基本过了', 0), ('g7', '基本过了', 1), ('g8', '基本过了', 0))):
    t = tl.WT(lid, w, nth=nth); HITS['pass%d' % k_] = t; note('celesta', 81, t, t + 1.0, 52)
for k_, lid in enumerate(('g4', 'g6')):
    t = tl.WT(lid, '打个问号'); HITS['q%d' % k_] = t; note('celesta', 70, t, t + 1.0, 50); SUBS.append((t, 0.25, 'boom'))
hit('drop1', 'g9', '百分之十六点六', 70, 0.35)
hit('drop2', 'g9', '百分之二十七点五', 76, 0.45); timp(HITS['drop2'], 34, 88)
hit('smaller', 'g9', '围栏里的生意却变小了', 74, 0.4)
hit('result', 'g10', '体检结果', 62)
riser(G('v1'), 2)

# 07 验证清单：level 2，三问三声 + 风险一声，四种失效各一下
V1 = G('v1'); prK = ['F', 'C', 'Bb', 'C']
pad(V1, G('z1'), prK, 34, name='strings', bassname='bass', bv=36)
drive(V1, G('z1') - 2 * BAR, prK, 2, 36)
chapter('v1', 'F', 0.4)
hit('four', 'v2', '先分清', 58)
hit('mid', 'v2', '只有中间两样', 66, 0.3)
for k_, (lid, key) in enumerate((('v3', '绕得开吗'), ('v4', '还能围多久'), ('v5', '守得住吗'), ('v6', '风险'))):
    t = tl.WT(lid, key); HITS['check%d' % k_] = t; note('celesta', (74, 76, 77, 65)[k_], t, t + 1.2, 54); drum(45, t, 64, 0.2)
for k_, w in enumerate(('到期了', '被绕开了', '规则改了', '秘密漏了')):
    t = tl.WT('v6', w); HITS['fail%d' % k_] = t; drum((43, 41, 45, 47)[k_], t, 66, 0.2)
riser(G('z1'), 2)

# 08 答案：转 D 大调，level 3 推到最高点；最后一句最大的重拍
Z1 = G('z1'); prZ = ['D', 'Bm', 'G', 'A']
pad(Z1, END, prZ, 50, name='strings'); arp(Z1, END, prZ, 44, lo=62, step=BEAT / 4)
drive(Z1, END, prZ, 3, 40)
chapter('z1', 'D', 0.5)
hit('ahead', 'z1', '领先只是跑在前面', 66)
hit('cantuse', 'z1', '是别人不能用', 74, 0.4)
hit('kod', 'z2', '柯达跑在了最前面', 62)
hit('qc', 'z2', '高通围住了', 66)
for k_, w in enumerate(('绕不开', '围得久', '守得住')):
    t = tl.WT('z2', w); HITS['cond%d' % k_] = t; drum(45 + 2 * k_, t, 66, 0.2); note('celesta', (74, 78, 81)[k_], t, t + 1.2, 56)
t_last = hit('last', 'z2', '才是护城河', 110, 1.0)
for p in voicing('D', 62, 4): note('choir', p, t_last, END + 0.3, 58)
stab(t_last, 'D', 96)
for p in voicing('D', 50, 4): note('slow', p, END, TOTAL, 40)
ramp('slow', FADE - 0.5, TOTAL, 100, 0)

# ─────────────────────────── 渲染 ───────────────────────────
os.makedirs(os.path.join(WORK, 'music'), exist_ok=True)
mp = os.path.join(WORK, 'music', 'score.mid'); wp = os.path.join(WORK, 'music', 'score.wav')
for i in mid.instruments:
    if not i.is_drum and not any(c.number == 11 for c in i.control_changes): cc(i.name, 0, 100)
    i.control_changes.append(pm.ControlChange(91, 40, 0.0))  # GM 混响发送
mid.write(mp)
subprocess.run(['fluidsynth', '-ni', '-g', '0.6', '-r', str(SR), '-F', wp, SF2, mp], check=True, stdout=subprocess.DEVNULL)
y, sr = sf.read(wp); assert sr == SR
N = int(TOTAL * SR); y = np.pad(y, ((0, max(0, N - len(y))), (0, 0)))[:N]


def lp(x, f, o=4): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)


# 合成层：低频冲击（正弦下滑 + 轻微谐波）、气声渐强（粉噪低通到 1.2k，不刺耳）
fx = np.zeros((N, 2))
rng = np.random.default_rng(7)
for t, g, kind in SUBS:
    i0 = int(t * SR)
    if kind == 'boom':
        n = int(2.8 * SR); tt = np.arange(n) / SR
        f = 32 + 34 * np.exp(-tt * 5.5); ph = 2 * np.pi * np.cumsum(f) / SR
        s = (np.sin(ph) + 0.18 * np.sin(2 * ph)) * np.exp(-tt * 1.6) * np.minimum(1, tt / 0.006)
        s = s * 0.55 * g
    else:  # swell：起于 t，长 1.6 秒
        n = int(1.6 * SR); tt = np.arange(n) / SR
        w = rng.standard_normal(n); w = np.cumsum(w); w -= np.convolve(w, np.ones(400) / 400, 'same')
        w = lp(w, 1200) / (np.abs(w).max() + 1e-9)
        s = w * (tt / tt[-1]) ** 2.5 * 0.16 * g
    j = min(N, i0 + n) - i0
    if j > 0: fx[i0:i0 + j] += s[:j, None]
y = y + fx

# 卷积混响（暗色厅堂，RT60 ≈ 2.4s）
n = int(2.6 * SR); tt = np.arange(n) / SR
ir = rng.standard_normal((n, 2)) * np.exp(-tt * 6.9 / 2.4)[:, None]; ir = lp(ir, 3500)
ir[:int(0.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(y[:, k], ir[:, k])[:N] for k in range(2)], 1)
y = hp(0.82 * y + 0.30 * wet, 28)
y = lp(y, 11000, 2)
# 慢速电平均衡（3 秒窗 RMS，2:1 往中间收），再按响度归一到 −18 LUFS，软限幅
import pyloudnorm as pyln
from scipy.ndimage import uniform_filter1d, minimum_filter1d
rms = np.sqrt(uniform_filter1d((y ** 2).mean(1), int(3 * SR)) + 1e-10); db = 20 * np.log10(rms)
ref = np.median(db[db > -60]); g = np.clip(-(db - ref) * 0.5, -6, 9)
y *= (10 ** (g / 20))[:, None]
meter = pyln.Meter(SR); y *= 10 ** ((-18.0 - meter.integrated_loudness(y)) / 20)
lim = 10 ** (-2 / 20); pk = np.abs(y).max(1)
gg = minimum_filter1d(np.minimum(1, lim / np.maximum(pk, 1e-9)), 480); gg = np.convolve(gg, np.ones(480) / 480, 'same')
y *= np.minimum(gg, 1)[:, None]
sf.write(os.path.join(WORK, 'music.wav'), y.astype(np.float32), SR)
json.dump(HITS, open(os.path.join(WORK, 'hits.json'), 'w'), indent=1)
print('music %.1fs' % (N / SR), {k: round(v, 2) for k, v in HITS.items()})
