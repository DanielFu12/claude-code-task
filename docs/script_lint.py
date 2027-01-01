#!/usr/bin/env python3
"""旁白脚本机械筛查：python3 docs/script_lint.py <期目录>/视频脚本.md
只列“值得再问一遍”的句子，不代替通读；逐条看完，或改，或说明为什么不改。方法见 docs/旁白脚本终审清单.md。
“必改”一类不清零就返回 1。"""
import re, sys

BAN = ['过两关', '第一关', '第二关', '是不是真的', '本片', '综上', '赋能', '底层逻辑', '鼓声', '给了我们一句话', '有她这句话', '有她一句话', '家里还有像', '像在天堂', '遭到攻击', '的崇拜者', '请相信我', '治伤', '不是福气', '名声很差的生意']
VAGUE = r'(一句话|那句话|这句话|这件事|那件事|这一点|那一点|这一条|那一层|这一层)'
TIME = r'(如今|现在|目前|最近|近年|不久前|今年|去年)'
TA = r'(?<![其犹吉])[他她它]'   # “其他、犹他州、吉他”不算人称
CAPITAL = r'(前前后后|某种程度|可以说|众所周知|不仅.{0,20}而且)'

def paras(path):
    t = open(path, encoding='utf-8').read()
    m = re.search(r'^## 旁白全文.*?$(.*?)^(?:---|## )', t, re.S | re.M)
    if not m: sys.exit('找不到“## 旁白全文”一节')
    ch, out = '', []
    for p in m.group(1).split('\n'):
        p = p.strip()
        if not p or p.startswith('>'): continue
        if p.startswith('**') and p.endswith('**'): ch = p.strip('*'); continue
        out.append((ch, p))
    return out

def main(path):
    P = paras(path); hit = {}
    add = lambda k, c, s: hit.setdefault(k, []).append((c, s))
    for c, p in P:
        for b in BAN:
            if b in p: add('必改：禁用说法、直译', c, f'「{b}」…{p[max(0, p.index(b) - 20):p.index(b) + 25]}')
        for m in re.finditer(VAGUE, p):
            tail = p[m.end():m.end() + 30]
            if not re.match(r'[^。？！]{0,16}：', tail): add('指代：听的人会不会问“什么话 / 哪件事”', c, p[max(0, m.start() - 28):m.end() + 14])
        if re.match(r'(他|她|它|他们|她们)(?!说起)', p): add('指代：段首就用代词，隔了一段还记得是谁吗', c, p[:40])
        for m in re.finditer(TIME, p): add('时间：这个词放在这里，时间倒跳或会过期吗', c, p[max(0, m.start() - 18):m.end() + 18])
        ys = [(int(m.group(1)), m.start()) for m in re.finditer(r'(1[89]\d\d|20\d\d) 年', p)]
        for (a, _), (b, i) in zip(ys, ys[1:]):
            if b < a: add('时间：同一段里年份往回走，有没有交代', c, f'{a} → {b}：{p[max(0, i - 12):i + 26]}')
        for s in re.split(r'(?<=[。？！])', p):
            n = len(re.sub(r'\W', '', s))
            if n > 60 and '：' not in s: add('长句：一口气读得完、听得懂吗（超过 60 字）', c, f'{n} 字：{s[:46]}…')
            if len(re.findall(r'\d[\d.,]*', s)) >= 4: add('数字：一句里四个以上，听得过来吗', c, s[:60])
            if s.endswith('？'): add('提问：后文有没有明确回答', c, s)
        ss = re.split(r'(?<=[。？！])', p)
        for i, s in enumerate(ss):
            k = re.findall(TA, s); near = re.findall(TA, ss[i + 1]) if i + 1 < len(ss) else []
            if len(k) >= 3 or len(set(k)) > 1: add('必改：一句里 ta 太多，或“他、她、它”混用，念出来是同一个音', c, f'{len(k)} 个：{s[:60]}')
            elif len(set(k + near)) > 1 and k: add('必改：相邻两句的 ta 不是同一个人', c, (s + ss[i + 1])[:80])
            elif len(k) == 2: add('ta：一句里两个，换成名字、称呼，或者干脆省掉', c, s[:60])
            elif k and re.search('巴菲特|芒格', s) and '她' in k + near: add('ta：同一句里有两个人，听得出是谁吗', c, s[:70])
        for w, m in ((w, p.count(w)) for w in set(re.findall(r'巴菲特|芒格|[A-Z] 太太|老太太', p))):
            if m >= 5: add('名字：一段里念了五次以上，会不会啰嗦', c, f'{w} {m} 次：{p[:30]}…')
        for m in re.finditer(CAPITAL, p): add('空话、口水话', c, p[max(0, m.start() - 15):m.end() + 15])
    if '致股东信' in open(path, encoding='utf-8').read() and '语境与意思' not in open(path, encoding='utf-8').read():
        add('必改：引语表缺“语境与意思”一栏（先看上下文，再翻译）', '引语', '见 docs/旁白脚本终审清单.md 第五节')
    for k in sorted(hit, key=lambda k: not k.startswith('必改')):
        print(f'\n## {k}（{len(hit[k])}）')
        for c, s in hit[k]: print(f'  [{c[:4]}] {s}')
    bad = [k for k in hit if k.startswith('必改')]
    print('\n必改：' + ('未清零' if bad else '0'), '；全文', sum(len(re.sub(r'\W', '', p)) for _, p in P), '字')
    return 1 if bad else 0

if __name__ == '__main__': sys.exit(main(sys.argv[1]))
