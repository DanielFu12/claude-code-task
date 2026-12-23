"""曲库体检：每首的长度、速度、亮度、高频沙沙比例，以及每 5 秒的响度走势（0–9），用来挑段落。python3 src/music_scan.py"""
import glob, os, subprocess, numpy as np, concurrent.futures as cf
SR = 22050
def one(p):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); n = SR * 5; m = len(x) // n; e = 10 * np.log10((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-9)
    F = np.abs(np.fft.rfft(x[:len(x) // 2048 * 2048].reshape(-1, 2048) * np.hanning(2048), axis=1)) ** 2; f = np.fft.rfftfreq(2048, 1 / SR); s = F.sum(1) + 1e-9; hi = np.median(F[:, f > 6000].sum(1) / s); c = np.median((F * f).sum(1) / s); lo = np.median(F[:, f < 150].sum(1) / s)
    d = np.maximum(np.diff(np.log(F + 1e-4), axis=0), 0).mean(1); d -= d.mean(); ac = np.correlate(d, d, 'full')[len(d) - 1:]; hp = 2048 / SR; L = np.arange(len(ac)) * hp; k = (L > .33) & (L < 1.3); b = 60 / L[k][ac[k].argmax()] if k.sum() else 0
    r = np.clip((e - e.max() + 27) / 3, 0, 9).astype(int); return f'{os.path.basename(p)[:-4][:32]:32s} {len(x) / SR:4.0f}s {b:4.0f}bpm 亮{c:5.0f} 沙{hi * 100:4.1f} 低{lo * 100:3.0f} ' + ''.join(map(str, r))[:75]
if __name__ == '__main__':
    with cf.ProcessPoolExecutor(3) as ex: print('\n'.join(ex.map(one, sorted(glob.glob('work/music_src/*.mp3')))))
