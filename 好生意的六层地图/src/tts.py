"""旁白合成：豆包语音合成 3.0（刘飞 3.0 音色），每章一次请求、一条录完（章内不拼接）。

密钥由会话网络代理注入（X-Api-Key 请求头），代码里只有占位符。
输出 WORK/vo/<章>.wav（48k 单声道）+ <章>.json（逐字时间戳）。按文本 + 语气 + 语速哈希缓存。
用法：python3 src/tts.py WORK [章 ...]   （--force 重录）
"""
import sys, os, json, base64, time, hashlib, subprocess, concurrent.futures as cf, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import SCENES, ORDER, CONTEXT, spoken

URL = 'https://voice.cn-beijing.volces.com/api/v3/text-to-speech/%s/streaming'
MODEL = 'doubao-seed-tts-3.0'
SPEAKER = 'multi_male_liufei2_v3_uranus_bigtts'
SPEED = 1.04
SR = 48000


def chapter_text(k):
    return '\n'.join(spoken(s) for s in SCENES[k])


def key(text):
    return hashlib.sha1(json.dumps([MODEL, SPEAKER, SPEED, CONTEXT, text], ensure_ascii=False).encode()).hexdigest()[:10]


def synth(text, out_wav):
    body = {'text': text, 'model_id': MODEL, 'enable_subtitle': True, 'voice_settings': {'speed': SPEED},
            'additions': {'context_texts': [CONTEXT]}}
    for attempt in range(6):
        try:
            req = urllib.request.Request(URL % SPEAKER, data=json.dumps(body, ensure_ascii=False).encode(), method='POST',
                                         headers={'Content-Type': 'application/json', 'X-Api-Key': 'proxy-injected'})
            raw = urllib.request.urlopen(req, timeout=900).read().decode()
            audio, words = [], []
            for line in raw.splitlines():
                if not line.strip(): continue
                o = json.loads(line)
                if o.get('event') == 'error': raise RuntimeError(str(o)[:300])
                if o.get('audio'): audio.append(base64.b64decode(o['audio']))
                for w in o.get('words') or []: words.append(dict(w=w['word'], s=w['startTime'], e=w['endTime']))
            if not audio: raise RuntimeError('empty audio')
            break
        except Exception as e:
            print('  retry', attempt, str(e)[:200], flush=True); time.sleep(5 * (attempt + 1))
    else:
        raise RuntimeError('tts failed')
    mp3 = out_wav + '.mp3'
    open(mp3, 'wb').write(b''.join(audio))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp3, '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', out_wav], check=True)
    os.remove(mp3)
    json.dump(dict(text=text, key=key(text), words=words), open(out_wav[:-4] + '.json', 'w'), ensure_ascii=False)
    return out_wav


def path(work, k):
    return os.path.join(work, 'vo', k + '.wav')


def fresh(work, k):
    j = path(work, k)[:-4] + '.json'
    return os.path.exists(j) and json.load(open(j)).get('key') == key(chapter_text(k))


if __name__ == '__main__':
    work = sys.argv[1]; ks = [a for a in sys.argv[2:] if not a.startswith('--')] or ORDER
    os.makedirs(os.path.join(work, 'vo'), exist_ok=True)
    todo = [k for k in ks if '--force' in sys.argv or not fresh(work, k)]
    print('synth', todo, flush=True)
    with cf.ThreadPoolExecutor(2) as ex:
        for k, w in zip(todo, ex.map(lambda k: synth(chapter_text(k), path(work, k)), todo)):
            out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', w], capture_output=True, text=True).stdout.strip()
            print('done', k, out, flush=True)
