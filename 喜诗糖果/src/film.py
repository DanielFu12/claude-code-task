"""第五期《一盒糖的学费——芒格怎样改变了巴菲特》渲染入口。

python3 src/film.py WORK frame 12.5s,40s out_#.jpg   # 渲染单帧（调试；# 替换为时间）
python3 src/film.py WORK chunk 0 900 seg0.mp4         # 渲染帧区间
ORIENT=h python3 src/film.py ...                       # 横版：原生 1920×1080 画布，镜头逐块重新摆位（见 common.at / place，2026-12-09 起）
竖版成片保留原片；横版与它共用旁白、配乐（取自原竖版音轨）、时间线与绘图构件，单独原生渲染。
"""
import sys, os, subprocess, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *          # noqa
# ------------------------------------------------------------------ 章节镜头（见 film_ch*.py）
from sot import sot_layer
from gg import shot_hook, shot_title, shot_ch1, shot_ch2, shot_ch3, shot_ch4, shot_ch5, shot_ch6, shot_ch7   # 第五期全部镜头


def shots(cv, t):
    if t < CH['title'][0] + 0.1: shot_hook(cv, t)
    if CH['title'][0] - 0.1 <= t < CH['ch1'][0] + 0.8: shot_title(cv, t)
    if CH['ch1'][0] <= t < CH['ch2'][0] + 0.8: shot_ch1(cv, t)
    if CH['ch2'][0] <= t < CH['ch3'][0] + 0.8: shot_ch2(cv, t)
    if CH['ch3'][0] <= t < CH['ch4'][0] + 0.8: shot_ch3(cv, t)
    if CH['ch4'][0] <= t < CH['ch5'][0] + 0.8: shot_ch4(cv, t)
    if CH['ch5'][0] <= t < CH['ch6'][0] + 0.8: shot_ch5(cv, t)
    if CH['ch6'][0] <= t < CH['ch7'][0] + 0.8: shot_ch6(cv, t)
    if CH['ch7'][0] <= t < CH['end'][0] + 0.8: shot_ch7(cv, t)
    if t >= CH['end'][0] - 0.6: shot_end(cv, t)
    cv.T = I3                      # 横版：镜头里 place() 设的版块变换不带到原声、章节卡、字幕上


def cards(cv, t):
    if not getattr(cv, 'dry', False): interlude_dim(cv, t)      # 幕间：要点卡 → 章节卡连续压暗（v3）
    takeaway(cv, t)
    chapter_card(cv, t)


def render(i):
    t = i / FPS
    cv = Canvas(t, background(t))
    if HZ:          # 横版：预演本帧与下一帧的所有文字与图形（含原声、章节卡、要点卡），交叉淡化时互相压住的先出后入
        dc = DryCanvas(t); shots(dc, t); sot_layer(dc, t); cards(dc, t)
        dn = DryCanvas(t + 1 / FPS); shots(dn, t + 1 / FPS); sot_layer(dn, t + 1 / FPS); cards(dn, t + 1 / FPS)
        cv.dodge = dodge_plan(dc.boxes, dn.boxes, gfx=dc.gfx, gnxt=dn.gfx)
    shots(cv, t)
    if CH['ch1'][0] <= t < CH['end'][0]:
        import fx
        fx.dust(cv, t, 0.35, seed=9)
    sot_layer(cv, t)                      # 巴菲特原声段落：整屏转入采访现场
    # 镜头呼吸：极缓的推拉与漂移，让静态排版也有摄影机的生命感（字幕/角标不受影响）
    z = 1.012 + 0.012 * math.sin(t * 0.37)
    dx, dy = 6 * math.sin(t * 0.23), 8 * math.sin(t * 0.29 + 1)
    M = np.array([[z, 0, (1 - z) * W / 2 + dx], [0, z, (1 - z) * H / 2 + dy]], np.float32)
    cv.img = cv2.warpAffine(cv.img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    cv.glow = cv2.warpAffine(cv.glow, M, (W, H), flags=cv2.INTER_LINEAR)
    if cv.U.any(): cv.U = cv2.warpAffine(cv.U, M, (W, H), flags=cv2.INTER_LINEAR)
    cards(cv, t)                                   # 章节卡、要点卡不随镜头呼吸；文字编号接着镜头往下排，避让系数照常生效
    cv.dodge = None
    nav(cv, t)
    follow_pill(cv, t)
    subtitles(cv, t)
    fade = 1.0
    if t > TOTAL - 1.8: fade = eio((TOTAL - t) / 1.8)          # 整体淡出（含角标）
    if t < 0.4: fade = eio(t / 0.4)
    return finish(cv, i, bloom_k=1.0, fade=fade)


if __name__ == '__main__':
    mode = sys.argv[2]
    if mode == 'frame':
        for k in sys.argv[3].split(','):
            fi = int(round(float(k.rstrip('s')) * FPS)) if k.endswith('s') else int(k)
            out = render(fi)
            path = sys.argv[4].replace('#', k)
            cv2.imwrite(path, out[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    elif mode == 'chunk':
        a, b, path = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        b = min(b, NFRAMES)
        p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                              '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast',
                              '-crf', '15', '-pix_fmt', 'yuv420p', '-threads', '1', path], stdin=subprocess.PIPE)
        for i in range(a, b):
            p.stdin.write(render(i).tobytes())
            if (i - a) % 150 == 0: print(path, i, flush=True)
        p.stdin.close(); p.wait()
