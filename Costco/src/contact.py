"""审片用：从片源每隔 step 秒取一帧，拼成带时间码的联系表（work/sheets/<名>_<k>.jpg，每张 6×5 帧）。
python3 src/contact.py 片源 step [起 止]"""
import sys, os, subprocess, json
import numpy as np, cv2
src, step = sys.argv[1], float(sys.argv[2])
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS) or 30; n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); dur = n / fps
a = float(sys.argv[3]) if len(sys.argv) > 3 else 0; b = float(sys.argv[4]) if len(sys.argv) > 4 else dur
name = os.path.splitext(os.path.basename(src))[0][:24]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'sheets')
tiles = []; ts = np.arange(a, b, step)
for t in ts:
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read()
    if not ok: continue
    fr = cv2.resize(fr, (320, int(320 * fr.shape[0] / fr.shape[1])))
    cv2.rectangle(fr, (0, 0), (96, 22), (0, 0, 0), -1)
    cv2.putText(fr, f'{t:.0f}s', (4, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    tiles.append(fr)
h = max(x.shape[0] for x in tiles)
tiles = [cv2.copyMakeBorder(x, 0, h - x.shape[0], 0, 0, cv2.BORDER_CONSTANT) for x in tiles]
per = 30
for k in range(0, len(tiles), per):
    grp = tiles[k:k + per]
    while len(grp) % 6: grp.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(grp[i:i + 6]) for i in range(0, len(grp), 6)]
    cv2.imwrite(os.path.join(out, f'{name}_{k // per}.jpg'), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80])
print(name, f'{dur:.0f}s', len(tiles), 'frames ->', (len(tiles) + per - 1) // per, 'sheets')
