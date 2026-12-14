# Música original del capítulo 16: "rescatar tus datos".
# 92 BPM en La menor (Am9–Fmaj7–Dm9–E7sus): una cajita musical con un motivo de "rescate" que sube,
# pulsos suaves de datos y, cuando el celular prende, el acorde se abre a La mayor un compás.
import numpy as np
from sfx import SR, lp_fast, hp_fast
from music import Track, epiano, slow_pad, bass, kick, snare_brush, bell, celesta, midi

BPM = 92
BEAT = 60 / BPM
BAR = 4 * BEAT
CHORDS = [[45, 52, 55, 59, 60], [41, 48, 52, 55, 57], [38, 45, 48, 52, 53], [40, 47, 50, 52, 57]]
BRIGHT = [45, 52, 56, 59, 61]
ROOTS = [33, 29, 26, 28]
MOTIF = [0, 3, 7, 10, 12, 10, 7, 3]

def tick(seed):
    n = int(0.03 * SR)
    x = np.random.default_rng(seed).standard_normal(n)
    return hp_fast(x, 6500) * np.exp(-np.arange(n) / SR * 120) * 0.6

def _bar(tr, t, bar, bright, vol=1.0):
    ci = bar % 4
    ch = BRIGHT if bright else CHORDS[ci]
    for off, v in ((0.0, 0.55), (2.5 * BEAT, 0.4)):
        for j, nn in enumerate(ch):
            tr.add(t + off + j * 0.01, epiano(midi(nn), 1.0, v), 0.034 * vol, -0.25 + 0.12 * j)
    tr.add(t, slow_pad([midi(n + 12) for n in ch[:3]], BAR, attack=0.7, tail=0.4), 0.026 * vol, 0.0)
    for b in range(4):
        if b in (0, 2):
            tr.add(t + b * BEAT, bass(midi(ROOTS[ci] if not bright else 33), BEAT * 1.5), 0.20 * vol, 0.0)
            tr.add(t + b * BEAT, kick(), 0.21 * vol, 0.0)
        if b in (1, 3):
            tr.add(t + b * BEAT, snare_brush(bar * 4 + b), 0.085 * vol, 0.1)
        for h in (0.0, 0.5):
            tr.add(t + (b + h) * BEAT, tick(bar * 8 + b * 2 + int(h * 2)), 0.05 * vol, 0.4 if h else -0.3)
    if bar % 2 == 0:
        root = ch[0] + 24
        for s, iv in enumerate(MOTIF):
            tr.add(t + s * BEAT / 2, celesta(midi(root + iv), 0.45), 0.016 * vol, -0.4 + 0.1 * s)
    else:
        tr.add(t + 2 * BEAT, bell(midi(ch[4] + 24), 0.5), 0.014 * vol, 0.3)

def build(V):
    dur = V.T_END + 0.5
    tr = Track(dur)
    t_c = V.T_BONK
    tr.add(t_c + 0.1, slow_pad([midi(n + 12) for n in (45, 52, 60)], 2.2, attack=0.3, tail=1.0), 0.045, 0.0)
    for j, nn in enumerate([81, 76, 72, 69]):
        tr.add(t_c + 0.2 + j * 0.12, celesta(midi(nn), 0.7), 0.025, -0.4 + 0.25 * j)
    t = t_c + 0.9; bar = 0
    t_on = V.KW(8, 'PRENDA')
    while t < V.T_END_SNAP + BAR:
        _bar(tr, t, bar, t_on - 0.3 <= t <= t_on + BAR, 1.0)
        t += BAR; bar += 1
    st = np.stack([tr.L, tr.R], axis=1)
    tm = np.arange(st.shape[0]) / SR
    g = np.ones_like(tm)
    g *= np.clip(tm / 0.05, 0, 1)
    g *= np.clip((V.T_END_SNAP - tm) / 0.5, 0, 1)
    st *= g[:, None]
    d = int(0.3 * SR)
    st[d:, 0] += st[:-d, 1] * 0.18
    st[d:, 1] += st[:-d, 0] * 0.18
    return st[:int(dur * SR)]
