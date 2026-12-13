"""豆包 Seed-TTS 3.0（voice.cn-beijing.volces.com，X-Api-Key 由环境代理注入，代码里只放占位符）。
沿用仓库《企业的护城河》系列 `专利护城河/src/tts.py`（分支 claude/zen-davinci-29zbct）的接口与音色，原样复制，只改了这段说明。
synth(text, mp3, **extra) → 返回逐字对齐 [(word, start, end), ...]（秒）
每次请求都记账：时间、字数、结果、用途写进 TTS_LEDGER（默认 work/tts_usage.tsv），
`python3 src/tts.py usage` 汇总本期实际消耗。"""
import json, sys, os, base64, urllib.request, time
VOICE = 'multi_male_liufei2_v3_uranus_bigtts'
URL = 'https://voice.cn-beijing.volces.com/api/v3/text-to-speech/%s/streaming'
LEDGER = os.environ.get('TTS_LEDGER', os.path.join('work', 'tts_usage.tsv'))


def _log(n, status, tag):
    try:
        os.makedirs(os.path.dirname(LEDGER) or '.', exist_ok=True)
        with open(LEDGER, 'a') as f: f.write('%s\t%d\t%s\t%s\n' % (time.strftime('%Y-%m-%d %H:%M:%S'), n, status, tag))
    except OSError: pass


def synth(text, mp3, voice=VOICE, tries=3, tag='', **extra):
    """tries 只针对网络 / 服务报错（没有拿到音频）；拿到音频后一律不在这里重试。"""
    body = {"text": text, "model_id": "doubao-seed-tts-3.0", "enable_subtitle": True}
    body.update(extra)
    req = urllib.request.Request(URL % voice, json.dumps(body, ensure_ascii=False).encode(),
                                 {'Content-Type': 'application/json', 'X-Api-Key': 'proxy-injected'})
    raw = None
    for k in range(tries):
        try:
            raw = urllib.request.urlopen(req, timeout=600).read().decode(); break
        except Exception as e:
            _log(len(text), 'http-error', tag); print('retry', e, file=sys.stderr); time.sleep(5 * (k + 1))
    if raw is None: raise RuntimeError('TTS 请求失败 %d 次' % tries)
    audio = b''; words = []
    dbg = os.environ.get('TTS_RAW')                 # 调试：把非音频事件存下来（不含密钥）
    dbg = open(dbg, 'w') if dbg else None
    for line in raw.splitlines():
        if not line.strip(): continue
        o = json.loads(line); ev = o.get('event')
        if dbg and ev != 'audio': dbg.write(line + '\n')
        if ev == 'audio': audio += base64.b64decode(o['audio'])
        elif ev == 'alignment':
            for w in o.get('words', []): words.append((w['word'], w['startTime'], w['endTime']))
        elif ev == 'error': _log(len(text), 'error', tag); raise RuntimeError(o)
    _log(len(text), 'ok', tag)
    open(mp3, 'wb').write(audio)
    return words


def usage(path=LEDGER):
    rows = [l.rstrip('\n').split('\t') for l in open(path)] if os.path.exists(path) else []
    tot = {}
    for _, n, st, tag in rows: k = (tag.split(':')[0] or '其他', st); tot[k] = tot.get(k, 0) + int(n)
    for (tag, st), n in sorted(tot.items()): print('%-10s %-10s %8d 字' % (tag, st, n))
    print('合计（成功返回音频）%d 字；请求 %d 次' % (sum(n for (t, s), n in tot.items() if s == 'ok'), len(rows)))


if __name__ == '__main__':
    if sys.argv[1] == 'usage': usage(); sys.exit()
    w = synth(sys.argv[1], sys.argv[2], tag='test', **(json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}))
    print(json.dumps(w, ensure_ascii=False))
