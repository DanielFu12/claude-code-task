"""把旁白逐句交给多模态模型听：多音字、声调、漏字、怪声、停顿。python3 src/listen.py WORK 组号…（每组 8 句，结果写 WORK/listen_组.json）"""
import sys, os, json, base64, subprocess, tempfile, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES
W = sys.argv[1]; MODEL = os.environ.get('GM', 'gemini-3.1-pro-preview')
def ask(parts, model=MODEL):
    b = json.dumps({'contents': [{'parts': parts}], 'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json'}}).encode()
    r = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent', b, {'Content-Type': 'application/json', 'x-goog-api-key': 'proxy-injected'})
    d = json.loads(urllib.request.urlopen(r, timeout=170).read()); return ''.join(p.get('text', '') for p in d['candidates'][0]['content']['parts'])
def mp3(f):
    o = tempfile.mktemp('.mp3'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ac', '1', '-ar', '24000', '-b:a', '64k', o], check=True); return base64.b64encode(open(o, 'rb').read()).decode()
if __name__ == '__main__':
    N_ = int(os.environ.get('NL', 8))
    for g in map(int, sys.argv[2:]):
        L = LINES[g * N_:g * N_ + N_]
        if not L: continue
        P = [{'text': '你是普通话播音质检员。下面逐句给出旁白文字和对应录音。请仔细听每一句，只报告真实存在、普通观众会察觉的问题：读错字、多音字读错（注意“得、长、切、磨、行、薄、只、为、教、量、应、分、重、削、转、挣、要”等在语境中的正确读音）、声调明显错、漏字多字、怪声杂音、断句断错词、英文或数字读错。没有问题的句子不要列。返回 JSON 数组：[{"id","词","实际读成","应读","严重度1-5","说明"}]，没有问题就返回 []。'}]
        for l in L: P += [{'text': f'id={l[0]}：{l[2]}'}, {'inlineData': {'mimeType': 'audio/mp3', 'data': mp3(f'{W}/vo/{l[0]}.wav')}}]
        try: t = ask(P)
        except Exception as e: t = json.dumps({'err': str(e) + (e.read().decode()[:300] if hasattr(e, 'read') else '')}, ensure_ascii=False)
        open(f'{W}/listen_{N_}_{g}.json', 'w').write(t); print(g, t, flush=True)
