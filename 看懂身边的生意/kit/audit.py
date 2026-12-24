"""成片自动审查 → EP/work/audit.md（自查报告的机检部分）。

python3 kit/audit.py EP        # 需要先跑完 kit/render.py EP chunks N（读 work/audit/boxes_*.json）

检查项（系列 CLAUDE.md 第三、四、五、六节）：
  1. 屏幕文字互相重叠 / 被遮挡（每 0.25 秒采样的文字框）
  2. 任何文字进入右上角标区 HUD_ZONE；信息图文字进入字幕带 SUB_ZONE
  3. 数字锚点间隔 ≤ 30 秒（屏幕上出现新的带数字的组件文字）；旁白说到数字时画面有对应组件变化（±3 秒）
  4. 慢于 0.62 倍速的镜头清单；实拍素材不够长（停帧）的镜头
  5. 「AI 复原示意」镜头清单；来源标注齐全
  6. 字幕逐句对齐表（每条字幕的起止时间、字数；过短 < 0.8 秒、过长 > 24 字报警）
  7. 章节与子节拍刻度
有“✗”的项必须改完再交付；“!”是提醒，需人工判断。
"""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from style import HUD_ZONE, SUB_ZONE, FPS, XFADE
from voice import TL
from render import Film, make_cues
from media import Footage, load as load_media

NUM_SCREEN = re.compile(r'\d')
NUM_SPOKEN = re.compile(r'(\d[\d.,]*|[零一二两三四五六七八九十百千万亿半]+)(块|元|毛|分钱|万吨|万|亿|%|倍|吨|成|折|斤|平米|平方米|小时|天|个月)')


def inter(a, b, pad=2):
    return not (a[2] <= b[0] + pad or b[2] <= a[0] + pad or a[3] <= b[1] + pad or b[3] <= a[1] + pad)


def used_clips(film):
    """成片用到的全部素材 id：主镜头 + 小窗组件（连麦、手机里播的 ClipBox）。署名按这份名单写，只数主镜头会漏（S01E07 起）。"""
    ids = {s['clip'] for s in film.shots}
    for c in [c for s in film.shots for c in s['comps']] + list(film.overlays):
        ids |= {v.clip for v in vars(c).values() if type(v).__name__ == 'ClipBox'}
    return sorted(ids)


def audit(ep):
    work = os.path.join(ep, 'work')
    samples = []
    for f in sorted(glob.glob(os.path.join(work, 'audit', 'boxes_*.json')), key=lambda p: int(re.findall(r'\d+', os.path.basename(p))[0])):
        samples += json.load(open(f))
    samples.sort(key=lambda s: s[0])
    film = Film(ep); T, F, plan = film.T, film.F, film.plan     # 用渲染器处理后的镜头（含结论停留、虚化底配速）
    shots, end = film.shots, film.end
    out, bad = [], 0
    W = out.append

    def flag(ok, msg):
        nonlocal bad
        if not ok: bad += 1
        W(('✓ ' if ok else '✗ ') + msg)

    W(f'# 机检报告：{os.path.basename(ep)}\n')
    W(f'正片 {end:.1f} 秒 + 片尾 12 秒；采样 {len(samples)} 帧（每 0.25 秒）。\n')

    # 1 & 2 文字重叠、区域
    W('## 1. 文字重叠与区域\n')
    ov, hud, sub = {}, {}, {}
    for t, boxes in samples:
        for i in range(len(boxes)):
            k, s, *b = boxes[i]
            if inter(b, HUD_ZONE, 0): hud.setdefault(s, t)
            if k != 'sub' and k != 'label' and inter(b, SUB_ZONE, 0): sub.setdefault(s, t)
            for j in range(i + 1, len(boxes)):
                k2, s2, *b2 = boxes[j]
                if inter(b, b2):
                    ov.setdefault((s, s2), []).append(t)
    real = {p: ts for p, ts in ov.items() if len(ts) >= 2}          # 只出现在单个采样点的，多半是 0.3 秒交叉淡化
    flag(not real, f'文字互相重叠：{len(real)} 处' + ''.join(f'\n    - 「{a}」×「{b}」 {ts[0]:.2f}–{ts[-1]:.2f}s（{len(ts)} 次采样）' for (a, b), ts in real.items()))
    blips = {p: ts for p, ts in ov.items() if len(ts) < 2}
    if blips: W(f'! 只在单个采样点重叠（交叉淡化瞬间）{len(blips)} 处：' + '；'.join(f'「{a}」×「{b}」@{ts[0]:.2f}s' for (a, b), ts in blips.items()))
    flag(not hud, '右上角标区无其他文字' + ''.join(f'\n    - 「{s}」 @{t:.2f}s' for s, t in hud.items()))
    flag(not sub, '字幕带无信息图文字' + ''.join(f'\n    - 「{s}」 @{t:.2f}s' for s, t in sub.items()))

    banned = {}                              # CLAUDE.md 8.2：成片里不出现 AI 配音声明、工具名、署名页、来源页
    for t, boxes in samples:
        for k, x, *_ in boxes:
            if re.search(r'AI ?(合成|配音|生成)|语音合成|豆包|署名|CC BY|Licensed|incompetech|^资料　|^画面　|^配乐　', x): banned.setdefault(x, t)
    flag(not banned, '没有 AI 配音声明、署名页、资料来源页' + ''.join(f'\n    - 「{x}」 @{t:.2f}s' for x, t in banned.items()))

    # 3 数字锚点
    W('\n## 2. 数字锚点\n')
    seen, anchors, run = set(), [], {}
    for t, boxes in samples:                 # 稳定出现 ≥ 0.5 秒（两次采样）才算锚点，滚动中途的数字不算
        now = {s for k, s, *b in boxes if k == 'comp' and NUM_SCREEN.search(s)}
        run = {s: run.get(s, t) for s in now}
        for s, t0 in run.items():
            if t - t0 >= 0.25 and s not in seen:
                seen.add(s); anchors.append((t0, s))
    pts = [0.0] + [a[0] for a in anchors] + [end]
    gaps = [(pts[i + 1] - pts[i], pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    mx = max(gaps)
    flag(mx[0] <= 30.0, f'数字锚点最大间隔 {mx[0]:.1f} 秒（{mx[1]:.1f}–{mx[2]:.1f}s），要求 ≤ 30 秒' + ''.join(
        f'\n    - {a_:.1f}–{b_:.1f}s：{g:.1f} 秒' for g, a_, b_ in gaps if g > 30.0))      # 全部列出：只报最大的一处会盖住别处（S01E06）
    W('    屏幕数字首次出现：' + '；'.join(f'{t:.1f}s「{s}」' for t, s in anchors))
    miss = []; idioms = {tuple(x) for x in plan.get('not_numbers', [])}
    for l in T.d['lines']:
        for m in NUM_SPOKEN.finditer(l['text']):
            if m.group(1) in ('一',) and m.group(2) in ('个', '天', '个月'): continue      # “一个月的账”“一天”是说法，不是数据
            if (l['id'], m.group(0)) in idioms: continue                                  # 分镜登记的习语（如“多收一块钱”）
            tw = l['ct'][m.start()]
            near = [a for a in anchors if abs(a[0] - tw) <= 3.0]
            changed = any(abs(t - tw) <= 3.0 for t, boxes in samples for k, s, *b in boxes if k == 'comp' and NUM_SCREEN.search(s))
            if not near and not changed: miss.append((l['id'], m.group(0), tw))
    flag(not miss, '旁白说到的数字，±3 秒内画面都有带数字的组件' + ''.join(f'\n    - {i} 「{w}」 @{t:.1f}s 画面无数字' for i, w, t in miss))

    # 停留过短（提示，不算不通过）：文字连续亮起不到 1.2 秒，观众来不及读（S01E03 第四版：开场“仓储经理”只亮了半秒）
    on, brief = {}, []
    for n, (t, boxes) in enumerate(samples):
        now = {x for k, x, *_ in boxes if k == 'comp' and len(x) > 1}
        for x in now: on.setdefault(x, t)
        for x in [x for x in on if x not in now]:
            t0 = on.pop(x); d = t - t0
            if 0.4 < d < 1.1: brief.append((t0, d, x))            # 0.4 秒以内是数字滚动、打字光标
    if brief: W('! 停留不到 1.2 秒的文字（请看一眼来不来得及读）：' + ''.join(f'\n    - {t0:.1f}s 「{x}」 约 {d:.1f}s' for t0, d, x in brief))

    # 4 慢镜头、停帧
    W('\n## 3. 镜头速度与素材长度\n')
    slow, over = [], []
    for i, s in enumerate(shots):
        sp = s.get('speed', 1.0)
        if sp < 0.62 and s['kind'] == 'footage': slow.append((i, s['clip'], sp, s.get('slowmo_reason')))   # 虚化底放慢看不出来，不算
        if s['kind'] == 'footage':
            need = s.get('at', 0.0) + (s['t1'] + 0.15 - s['t0']) * sp
            if need > F.length(s['clip']) + 1e-3: over.append((i, s['clip'], need, F.length(s['clip'])))
    W(f'镜头 {len(shots)} 个（实拍 {sum(s["kind"] == "footage" for s in shots)}，信息图 / 标题 {sum(s["kind"] != "footage" for s in shots)}）；'
      f'平均 {end / len(shots):.1f} 秒。')
    flag(all(r for *_, r in slow), f'慢于 0.62 倍速的镜头：{len(slow)} 个' + ''.join(
        f'\n    - #{i} {c} ×{sp}：{r or "未注明慢镜头理由"}' for i, c, sp, r in slow))
    jump = []                                  # 虚化底：同一素材连用不跳回、不走过头（S01E02 07:30 卡顿）
    for i, s in enumerate(shots):
        if s['kind'] == 'footage': continue
        L = F.length(s['clip'])
        if s.get('at', 0.0) + (s['t1'] + XFADE - s['t0']) * s.get('speed', 1.0) > L + 1e-3: jump.append((i, s['clip'], '素材走过头'))
        p = shots[i - 1] if i else None
        if p and p['clip'] == s['clip'] and abs(p['t1'] - s['t0']) < 1e-6:
            e = p.get('at', 0.0) + (p['t1'] - p['t0']) * p.get('speed', 1.0)
            if abs(min(e, L) - s.get('at', 0.0)) > 0.05: jump.append((i, s['clip'], f'接上一镜跳了 {s.get("at", 0.0) - e:+.2f}s'))
    flag(not jump, '虚化底连续（同一素材连用不跳回，不在末尾掉头）' + ''.join(f'\n    - #{i} {c}：{r}' for i, c, r in jump))
    blank = []                                 # 信息图 / 标题镜头里只剩虚化底、没有任何元素超过 1 秒（S01E06 审片：15 处，像画面没加载出来）
    for i, s in enumerate(shots):
        if s['kind'] == 'footage': continue
        run_ = 0
        for t, boxes in [x for x in samples if s['t0'] <= x[0] < s['t1']] + [(s['t1'], [('comp',)])]:
            if any(b[0] == 'comp' for b in boxes):
                if run_ > 4: blank.append((i, t - run_ * 0.25, run_ * 0.25))
                run_ = 0
            else: run_ += 1
    flag(not blank, '信息图镜头没有超过 1 秒的空屏' + ''.join(f'\n    - #{i} {t:.1f}s 起空 {d:.2f}s' for i, t, d in blank))
    flag(not over, '实拍镜头素材够长（不停帧）' + ''.join(f'\n    - #{i} {c} 需要 {n:.2f}s，素材只有 {L:.2f}s' for i, c, n, L in over))
    durs = [(s['t1'] - s['t0'], i) for i, s in enumerate(shots)]
    long_ = [(d, i) for d, i in durs if shots[i]['kind'] == 'footage' and d > 8]
    if long_: W('! 超过 8 秒的实拍镜头：' + '；'.join(f'#{i} {d:.1f}s' for d, i in long_))
    info = sum(s['t1'] - s['t0'] for s in shots if s['kind'] == 'infographic')
    ttl = sum(s['t1'] - s['t0'] for s in shots if s['kind'] == 'title')
    W(f'实拍 / 信息图 / 标题时长比：{(end - info - ttl) / end:.0%} / {info / end:.0%} / {ttl / end:.0%}（实拍与信息图目标约各半）')

    # 5 标注
    W('\n## 4. 来源标注与 AI 镜头\n')
    media = load_media(ep)
    ai = [(i, s['clip'], s.get('label', '')) for i, s in enumerate(shots) if s.get('label', '').startswith('AI')]
    nolab = [i for i, s in enumerate(shots) if s['kind'] == 'footage' and not s.get('label')]
    flag(not nolab, '实拍镜头都有来源标注')
    W(f'AI 复原示意镜头：{len(ai)} 个' + ''.join(f'\n    - #{i} {c}：{l}' for i, c, l in ai))
    for cid in used_clips(film):
        m = media[cid]; W(f'    - {cid}：《{m.get("title", "")}》 {m.get("author", "")} · {m.get("license", "")} · 原片 {m["in"]}–{m["out"]}s')

    # 6 字幕
    W('\n## 5. 字幕逐句对齐\n')
    cues = make_cues(T)
    W('| # | 起 | 止 | 时长 | 字数 | 字幕 |\n|---|---|---|---|---|---|')
    short = []
    for n, (s, a, b) in enumerate(cues, 1):
        L = len(s.replace('　', ''))
        if b - a < 0.8: short.append((n, s, b - a))
        W(f'| {n} | {a:.2f} | {b:.2f} | {b - a:.2f} | {L} | {s} |')
    flag(not short, '字幕每条至少 0.8 秒' + ''.join(f'\n    - #{n}「{s}」只有 {d:.2f}s' for n, s, d in short))
    flag(all(len(s.replace('　', '')) <= 24 for s, *_ in cues), '字幕单行不超过 24 字（不计分句间的空格）')

    # 7 章节
    W('\n## 6. 章节与子节拍\n')
    for c in plan['chapters']:
        W(f'- {c["no"]} {c["name"]}（{c["t0"]:.1f}s 起）：' + ' → '.join(f'{b}@{t:.1f}s' for b, t in c.get('beats', [])))
    long_names = [b for c in plan['chapters'] for b, _ in c.get('beats', []) if len(b) > 8] + [c['name'] for c in plan['chapters'] if len(c['name']) > 8]
    flag(not long_names, '章名 / 子节拍名为四字短语或短钩子（≤ 8 字）' + ''.join(f'\n    - {b}' for b in long_names))

    W(f'\n**结论：{"全部通过" if bad == 0 else f"{bad} 项未通过"}**')
    rep = '\n'.join(out)
    open(os.path.join(work, 'audit.md'), 'w').write(rep + '\n')
    print(rep)
    return bad


if __name__ == '__main__':
    sys.exit(1 if audit(sys.argv[1].rstrip('/')) else 0)
