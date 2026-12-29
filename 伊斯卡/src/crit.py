"""把成片的一段（音频或视频）交给多模态模型挑毛病，只作线索，结论自己核。python3 src/crit.py 文件 "问题" [模型]"""
import sys, os, json, base64, urllib.request
f, q = sys.argv[1:3]; mt = {'mp3': 'audio/mp3', 'mp4': 'video/mp4', 'jpg': 'image/jpeg', 'png': 'image/png'}[f.rsplit('.', 1)[1]]
for m in sys.argv[3:] or ['gemini-3-flash-preview', 'gemini-flash-lite-latest']:
    b = json.dumps({'contents': [{'parts': [{'inlineData': {'mimeType': mt, 'data': base64.b64encode(open(f, 'rb').read()).decode()}}, {'text': q}]}], 'generationConfig': {'temperature': .2}}).encode()
    try:
        r = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent', b, {'Content-Type': 'application/json', 'x-goog-api-key': 'proxy-injected'})
        print(m, '\n', ''.join(p.get('text', '') for p in json.loads(urllib.request.urlopen(r, timeout=55).read())['candidates'][0]['content']['parts'])); break
    except Exception as e: print(m, str(e)[:120])
