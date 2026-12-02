"""下载素材并截取原声 / 真实影像（素材版权归原作者，不入库）。
- 公司照片：Wikimedia Commons（CC / 公共领域，作者与许可见 src/photos_commons.json）
- 原声与影像：HBO / Kunhardt Film Foundation《成为沃伦·巴菲特》官方片段的互联网档案馆镜像（截取时间见 src/voice.json）
- 德克斯特、通用再保险两段没有合适照片，用 src/make_cards.py 生成“付出的伯克希尔股票”示意卡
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
# 片尾黑白肖像：沿用第一部致敬视频的照片清单
tribute = {p['id']: p for p in json.load(open(os.path.join(ROOT, '..', '巴菲特致敬视频', 'src', 'photos.json')))['photos']}
get(tribute['portrait']['url'], os.path.join(A, 'buffett_portrait.jpg'))
get(tribute['office1966']['url'], os.path.join(A, 'buffett_1966.jpg'))       # 封面：1966 年 5 月（奥马哈世界先驱报）
subprocess.run(['python3', os.path.join(HERE, 'make_cards.py')], check=True)

V = json.load(open(os.path.join(HERE, 'voice.json')))
for k, s in V['sources'].items():
    get(f"https://archive.org/download/{s['id']}/{s['file']}", os.path.join(Wk, k + '_src.mp4'))
for name, c in V['clips'].items():
    ff('-ss', str(c['start']), '-to', str(c['end']), '-i', os.path.join(Wk, c['source'] + '_src.mp4'),
       '-vn', '-ac', '1', '-ar', '48000', os.path.join(Wk, f'voice_{name}.wav'))
# 真实影像：裁掉右上角时间码、下方台标与片名水印
c = V['clips']['ruthless']      # 1991 年 9 月 4 日众议院听证会（C-SPAN）
ff('-ss', str(c['start'] - 2.0), '-to', str(c['end'] + 1.0), '-i', os.path.join(Wk, 'kffsal_src.mp4'), '-an',
   '-vf', 'crop=544:350:106:2', '-r', '30', os.path.join(Wk, 'salomon_footage.mp4'))
c = V['clips']['report']        # 2017 年 HBO 纪录片采访
ff('-ss', str(c['start'] - 1.0), '-to', str(c['end'] + 1.5), '-i', os.path.join(Wk, 'kffint_src.mp4'), '-an',
   '-vf', 'crop=560:330:81:70', '-r', '30', os.path.join(Wk, 'open_footage.mp4'))
print('assets ready')
