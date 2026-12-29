"""旁白音色一致性验收（声纹模型，第 14 期起）。
python3 src/timbre_qc.py WORK [候选目录]      候选目录里有同名 wav 的句子用候选替换后再算
做法：拼起全部逐句录音，10 秒一窗取声纹向量，和“第 3 分钟以后”的主体中心比余弦相似度；逐句再算一遍。
参考（第 14 期 / 第 13 期）：主体 0.93–0.96；第 14 期原开头 0.75–0.86，用户能听出来；开头低于约 0.86 要处理。
需要 sherpa-onnx 与 3dspeaker 中文声纹模型（环境变量 SPK_LIB / SPK_MODEL 指定位置）。"""
import sys, os, json, numpy as np, soundfile as sf, librosa
if os.environ.get('SPK_LIB'): sys.path.append(os.environ['SPK_LIB'])
import sherpa_onnx as so
EX = so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model=os.environ['SPK_MODEL'], num_threads=4))


def emb(y):
    s = EX.create_stream(); s.accept_waveform(16000, y.astype(np.float32)); s.input_finished(); e = np.array(EX.compute(s)); return e / np.linalg.norm(e)


if __name__ == '__main__':
    WORK = sys.argv[1]; C = sys.argv[2] if len(sys.argv) > 2 else None
    ids = [s['id'] for s in json.load(open(os.path.join(WORK, 'timeline.json')))['segs']]; Y = {}
    for i in ids:
        p = os.path.join(C, i + '.wav') if C and ids.index(i) < 11 and os.path.exists(os.path.join(C, i + '.wav')) else os.path.join(WORK, 'vo', i + '.wav')
        y, sr = sf.read(p); Y[i] = librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000)
    a = np.concatenate([Y[i] for i in ids]); W = 160000; E = np.array([emb(a[x:x + W]) for x in range(0, len(a) - W // 2, W)])
    c = E[18:].mean(0); c /= np.linalg.norm(c); s = E @ c
    print('前 3 分钟逐 10 秒：' + ' '.join('%.2f' % v for v in s[:18])); print('每分钟：' + ' '.join('%.3f' % s[k:k + 6].mean() for k in range(0, len(s), 6)) + '  最低窗 %.3f @%d 秒' % (s.min(), 10 * s.argmin()))
    print('逐句：' + ' '.join('%s %.2f' % (i, emb(Y[i]) @ c) for i in ids[:18]))
