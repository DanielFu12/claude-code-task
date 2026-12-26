"""从自有老影片里取两张实物定格：Price Club 的门口牌子（摆正后裁出）与会员卡，放在留空底图的右侧，左侧留给字。
python3 src/make_portrait.py → assets/media/pc_sign.jpg、pc_card.jpg（1920×1080）"""
import subprocess, numpy as np, cv2
SRC = 'work/src_dl/sol82.webm'                      # CBS 8 圣地亚哥，1982 年
def grab(t):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '9', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    F = np.frombuffer(r, np.uint8).reshape(-1, 1080, 1920, 3); return F[len(F) // 2]
def lay(im, name, w, cx, cy):
    h = int(im.shape[0] * w / im.shape[1]); im = cv2.resize(im, (w, h), interpolation=cv2.INTER_CUBIC); im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 2.2), -.35, 0)
    bg = cv2.GaussianBlur(cv2.resize(im, (1920, 1080)), (0, 0), 60).astype(np.float32) * .16 + np.array([20, 14, 11], np.float32) * .8
    x, y = cx - w // 2, cy - h // 2; m = np.zeros((1080, 1920), np.float32); m[y + 14:y + h - 14, x + 14:x + w - 14] = 1; m = cv2.GaussianBlur(m, (0, 0), 7)[..., None]
    sh = np.zeros((1080, 1920), np.float32); sh[y + 20:y + h + 26, x + 10:x + w + 10] = .55; bg *= 1 - cv2.GaussianBlur(sh, (0, 0), 26)[..., None]
    full = np.zeros((1080, 1920, 3), np.float32); full[y:y + h, x:x + w] = im; cv2.imwrite(f'assets/media/{name}.jpg', (bg * (1 - m) + full * m).clip(0, 255), [1, 93])
f = grab(15.0); M = cv2.getPerspectiveTransform(np.float32([[300, 96], [1606, 238], [1644, 1040], [296, 1030]]), np.float32([[0, 0], [1300, 0], [1300, 910], [0, 910]]))
lay(cv2.warpPerspective(f, M, (1300, 910)), 'pc_sign', 1010, 1330, 520)
lay(grab(21.4)[205:850, 246:1254], 'pc_card', 1040, 1330, 520)
