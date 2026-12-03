"""下载素材并截取原声 / 真实影像（素材版权归原作者，不入库）。
- 人物照片：Wikimedia Commons（公共领域，作者与原始页面见 src/photos_commons.json）
- 巴菲特照片：沿用第一部致敬视频的照片清单（版权归原作者，见该片 README）
- 原声与影像：HBO / Kunhardt Film Foundation《成为沃伦·巴菲特》官方片段的互联网档案馆镜像（截取时间见 src/voice.json）
"""
import os, json, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
A = os.path.join(ROOT, 'assets'); Wk = os.path.join(ROOT, 'work'); os.makedirs(A, exist_ok=True); os.makedirs(Wk, exist_ok=True)


def get(url, out):
    if os.path.exists(out) and os.path.getsize(out) > 0: return
    subprocess.run(['curl', '-sSL', '--retry', '4', '--retry-all-errors', '--max-time', '600', '-A',
                    'video-tribute-research/1.0', '-o', out, url], check=True)


def ff(*args):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *args], check=True)


for p in json.load(open(os.path.join(HERE, 'photos_commons.json'))):
    get(p['url'], os.path.join(A, p['id'] + '.jpg'))
tribute = {p['id']: p for p in json.load(open(os.path.join(ROOT, '..', '巴菲特致敬视频', 'src', 'photos.json')))['photos']}
for pid in ('portrait', 'duo_late', 'duo_chairs', 'office1966'):
    get(tribute[pid]['url'], os.path.join(A, 'buffett_' + pid + '.jpg'))

V = json.load(open(os.path.join(HERE, 'voice.json')))
for k, s in V['sources'].items():
    get(f"https://archive.org/download/{s['id']}/{s['file']}", os.path.join(Wk, k + '_src.mp4'))
for name, c in V['clips'].items():
    ff('-ss', str(c['start']), '-to', str(c['end']), '-i', os.path.join(Wk, c['source'] + '_src.mp4'),
       '-vn', '-ac', '1', '-ar', '48000', os.path.join(Wk, f'voice_{name}.wav'))
# 结尾真实影像：巴菲特在课堂上（HBO 纪录片），抹掉右上角时间码，裁掉下方片名水印
c = V['clips']['lucky']
ff('-ss', str(c['start'] - 0.5), '-to', str(c['end'] + 2.0), '-i', os.path.join(Wk, 'kffluck_src.mp4'), '-an',
   '-vf', 'delogo=x=648:y=44:w=134:h=40,crop=854:404:0:0', '-r', '30', os.path.join(Wk, 'class_footage.mp4'))
print('assets ready')
