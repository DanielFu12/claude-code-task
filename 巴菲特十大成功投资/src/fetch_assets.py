"""下载素材到 assets/ 与 work/：
- 公司照片：Wikimedia Commons（均为 CC / 公共领域授权，作者与许可见 src/photos_commons.json）
- 巴菲特照片：沿用《致敬 · 沃伦·巴菲特》的照片清单
- 巴菲特原声与影像：互联网档案馆镜像的 YouTube 视频，按 src/voice.json 截取片段
用法：python3 src/fetch_assets.py
"""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
A = os.path.join(ROOT, 'assets'); Wk = os.path.join(ROOT, 'work'); os.makedirs(A, exist_ok=True); os.makedirs(Wk, exist_ok=True)


def get(url, out):
    if os.path.exists(out): return
    subprocess.run(['curl', '-sSL', '--retry', '4', '--retry-all-errors', '--max-time', '300', '-A',
                    'video-tribute-research/1.0', '-o', out, url], check=True)


for p in json.load(open(os.path.join(HERE, 'photos_commons.json'))):
    get(p['url'], os.path.join(A, p['id'] + '.jpg'))
tribute = {p['id']: p for p in json.load(open(os.path.join(ROOT, '..', '巴菲特致敬视频', 'src', 'photos.json')))['photos']}
get(tribute['portrait']['url'], os.path.join(A, 'buffett_portrait.jpg'))
get(tribute['office1966']['url'], os.path.join(A, 'buffett_1966.jpg'))
# 片头：1995 年 4 月巴菲特在奥马哈小联盟球赛开球（奥马哈世界先驱报，图说见 README）
get('https://bloximages.chicago2.vip.townnews.com/tucson.com/content/tncms/assets/v3/editorial/6/a1/6a17db25-fb37-5825-b529-dc53f101ffe6/60d33d5685245.image.jpg',
    os.path.join(A, 'buffett_pitch1995.jpg'))

V = json.load(open(os.path.join(HERE, 'voice.json')))
for k, s in V['sources'].items():
    get(f"https://archive.org/download/{s['id']}/{s['file']}", os.path.join(Wk, k + '_src.mp4'))
for name, c in V['clips'].items():
    src = os.path.join(Wk, c['source'] + '_src.mp4')
    out = os.path.join(Wk, f'voice_{name}.wav')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(c['start']), '-to', str(c['end']), '-i', src,
                    '-vn', '-ac', '1', '-ar', '48000', out], check=True)
# 比亚迪段的真实影像（2010 年 Fox Business 专访画面，裁掉台标字幕条）
c = V['clips']['byd']
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(c['start'] - 0.5), '-to', str(c['end'] + 0.5), '-i',
                os.path.join(Wk, 'byd_src.mp4'), '-an', '-vf', 'crop=768:250:0:74', '-r', '30',
                os.path.join(Wk, 'byd_footage.mp4')], check=True)
print('assets ready')
