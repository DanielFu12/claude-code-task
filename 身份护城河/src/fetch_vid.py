"""Commons 视频（转码版）：python3 src/fetch_vid.py 输出目录 —— 只取转码 720p / 1080p，来源写进 media/clip_credits.json 由 prep_clips 登记。"""
import sys, os, hashlib, urllib.request, urllib.parse, time
UA = {'User-Agent': 'ArticleResearch/1.0 (non-commercial research; low rate)'}; D = sys.argv[1]; os.makedirs(D, exist_ok=True)
W = {'v_bj': '实探LABUBU北京快闪店_外国游客：女儿特地让我来买.webm', 'v_hk': '香港设计火爆全球_Labubu撬动香港潮玩经济、旅游热.webm', 'v_ap': '7米高特别版LABUBU亮相香港国际机场.webm', 'v_pea': 'Peacock_displaying_in_Sri_Lanka.webm', 'v_lhasa': '一“Bu”难求没关系_拉萨八廓街超多藏式手办也很“香”.webm'}
for k, n in W.items():
    p = os.path.join(D, k + '.webm')
    if os.path.exists(p): continue
    h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n)
    for u in ['transcoded/%s/%s/%s/%s.%s.vp9.webm' % (h[0], h[:2], q, q, r) for r in ('1080p', '720p', '480p')] + ['%s/%s/%s' % (h[0], h[:2], q)]:
        try: d = urllib.request.urlopen(urllib.request.Request('https://upload.wikimedia.org/wikipedia/commons/' + u, headers=UA), timeout=200).read(); open(p, 'wb').write(d); print('ok', k, len(d), u[-14:], flush=True); break
        except Exception as e:
            print(k, str(e)[:60], u[-14:], flush=True); time.sleep(45 if '429' in str(e) else 3)
    time.sleep(8)
