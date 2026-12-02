"""下载素材并截取原声 / 真实影像（素材版权归原作者，不入库）。
- 照片：Wikimedia Commons（CC / 公共领域，作者与许可见 src/photos_commons.json）
- 原声与影像：HBO / Kunhardt Film Foundation《成为沃伦·巴菲特》对巴菲特的完整采访（2015 年 10 月 7 日录制）
  官方发布版的互联网档案馆镜像；截取时间见 src/voice.json
"""
import os, json, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
A = os.path.join(ROOT, 'assets'); Wk = os.path.join(ROOT, 'work'); os.makedirs(A, exist_ok=True); os.makedirs(Wk, exist_ok=True)


def get(url, out):
    if os.path.exists(out) and os.path.getsize(out) > 0: return
    subprocess.run(['curl', '-sSL', '--retry', '6', '--retry-all-errors', '--retry-delay', '10', '--max-time', '900', '-A',
                    'video-research/1.0', '-o', out, url], check=True)


def ff(*args):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *args], check=True)


for p in json.load(open(os.path.join(HERE, 'photos_commons.json'))):
    get(p['url'], os.path.join(A, p['id'] + '.jpg'))
# 结尾黑白肖像、封面照片：沿用第一部致敬视频的照片清单
tribute = {p['id']: p for p in json.load(open(os.path.join(ROOT, '..', '巴菲特致敬视频', 'src', 'photos.json')))['photos']}
get(tribute['portrait']['url'], os.path.join(A, 'buffett_portrait.jpg'))

V = json.load(open(os.path.join(HERE, 'voice.json')))
for k, s in V['sources'].items():
    get(f"https://archive.org/download/{s['id']}/{s['file']}", os.path.join(Wk, k + '_src.mp4'))
for name, c in V['clips'].items():
    src = os.path.join(Wk, c['source'] + '_src.mp4')
    ff('-ss', str(c['start']), '-to', str(c['end']), '-i', src, '-vn', '-ac', '1', '-ar', '48000', os.path.join(Wk, f'voice_{name}.wav'))
    # 同一时段的采访影像（前后各留余量）：裁掉右上角时间码与底部片名水印
    ff('-ss', str(c['start'] - 2.0), '-to', str(c['end'] + 2.0), '-i', src, '-an',
       '-vf', 'crop=560:303:81:72', '-r', '30', os.path.join(Wk, f'{name}_footage.mp4'))
print('assets ready')
