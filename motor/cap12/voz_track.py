#!/usr/bin/env python3
# Ruta B (nube): corre en el sandbox de ElevenLabs. Con voice.wav + voice_cuts.json arma
# voice_track.wav (la voz puesta en los tiempos del video, misma igualación de volumen que render.py)
# e imprime la envolvente de la boca a 25 Hz como texto (chr(48 + round(v*50))).
import json, wave
import numpy as np
from timeline import TL
SR = 48000
w = wave.open('voice.wav'); voice = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
n = int((TL.END + 0.5) * SR)
vt = np.zeros(n)
for i, c in enumerate(TL.cuts):
    seg = voice[int(c['a'] * SR):int(c['b'] * SR)].copy()
    hop = SR // 100; nn = len(seg) // hop
    if nn > 5:
        r = np.sqrt(np.mean(seg[:nn * hop].reshape(nn, hop) ** 2, axis=1)); act = r[r > 0.01]
        if len(act) > 5:
            seg = seg * float(np.clip(0.1 / (np.median(act) + 1e-9), 0.6, 3.5))
            pk = np.max(np.abs(seg))
            if pk > 0.95:
                seg = np.tanh(seg / pk * 1.6) / np.tanh(1.6) * 0.95
    f = min(len(seg) // 4, int(0.012 * SR))
    if f > 0:
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    s0 = int(TL.T[i] * SR); m = min(len(seg), n - s0)
    vt[s0:s0 + m] += seg[:m]
vt = vt / (np.max(np.abs(vt)) + 1e-9) * 0.85
hop = SR // 100; nw = len(vt) // hop
env = np.sqrt(np.mean(vt[:nw * hop].reshape(nw, hop) ** 2, axis=1))
env = np.clip(env / (np.percentile(env[env > 0.01], 90) + 1e-9), 0, 1.2)
sm = np.zeros_like(env); acc = 0
for k in range(len(env)):
    acc = acc * 0.55 + env[k] * 0.45; sm[k] = acc
e25 = sm[:len(sm) // 4 * 4].reshape(-1, 4).mean(axis=1)
o = wave.open('voice_track.wav', 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR)
o.writeframes((vt * 32767).astype(np.int16).tobytes()); o.close()
print('CUTS=' + json.dumps(TL.cuts))
print('ENV25=' + ''.join(chr(48 + int(round(min(1.2, v) * 50))) for v in e25))
print('END', round(TL.END, 2))
