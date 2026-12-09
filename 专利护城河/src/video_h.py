"""横版（1920×1080）：与竖版共用同一套场景函数（src/video.py 按画幅排版）、旁白、配乐、时间线和字幕切分。
python3 src/video_h.py work still t1 t2 ... / chunk f0 f1 out.mp4 / nf / audit t0 t1 step out.json → 抽帧为 work/hstill_*.png
"""
import os, sys, runpy
os.environ['ORIENT'] = 'h'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if __name__ == '__main__':
    runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'video.py'), run_name='__main__')
else:   # 被 公众号文章/figs.py 导入：直接把本模块换成 video 模块本身（改 VH.subtitle 等于改 video.subtitle）
    import video as _V
    _V.V = _V
    sys.modules[__name__] = _V
