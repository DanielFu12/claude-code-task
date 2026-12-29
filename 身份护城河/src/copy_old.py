"""把往期用过的照片连同署名复制进本期 media/：python3 src/copy_old.py key…（key 已在本期存在就跳过）"""
import os, sys, json, glob, shutil
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); M = os.path.join(R, 'media'); cp = os.path.join(M, 'credits.json'); cred = json.load(open(cp)) if os.path.exists(cp) else {}; new = {}
for k in sys.argv[1:]:
    if os.path.exists(os.path.join(M, k + '.jpg')): continue
    for f in sorted(glob.glob(os.path.join(R, '..', '*', 'media', 'credits.json'))):
        d = json.load(open(f)); p = os.path.join(os.path.dirname(f), k + '.jpg')
        if isinstance(d, dict) and k in d and os.path.exists(p) and os.path.dirname(f) != M: shutil.copy(p, os.path.join(M, k + '.jpg')); new[k] = d[k]; break
    else: print('没找到', k)
cred = json.load(open(cp)) if os.path.exists(cp) else {}; cred.update(new); json.dump(cred, open(cp, 'w'), ensure_ascii=False, indent=1); print('复制', len(new))
