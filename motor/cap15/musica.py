# Música original del capítulo 15: "el celular y el agua".
# Un groove suave a 84 BPM (Ebmaj7–Cm9–Abmaj7–Bb6), con gotitas de marimba que caen por el estéreo,
# burbujas en el hi-hat y una campanita grave en los compases del modo que expulsa el agua.
import numpy as np
from sfx import SR, lp_fast, hp_fast
from music import Track, epiano, slow_pad, bass, kick, snare_brush, pluck, bell, celesta, midi

BPM = 84
BEAT = 60 / BPM
BAR = 4 * BEAT
CHORDS = [[51, 55, 58, 62, 65], [48, 51, 55, 58, 62], [44, 48, 51, 55, 58], [46, 50, 53, 55, 58]]
ROOTS = [39, 36, 32, 34]

def drip(f, vel=1.0):
    n = int(0.16 * SR); t = np.arange(n) / SR
    fs = f * (1 + 0.6 * np.exp(-t * 60))
    ph = 2 * np.pi * np.cumsum(fs) / SR
    return np.sin(ph) * np.exp(-t * 28) * vel

def bub(seed):
    n = int(0.05 * SR); t = np.arange(n) / SR
    f = 700 + 500 * np.random.default_rng(seed).random()
    return np.sin(2 * np.pi * f * (1 + 2.5 * t) * t) * np.exp(-t * 70) * 0.5

def _bar(tr, t, bar, deep, vol=1.0):
    ci = bar % 4
    ch = CHORDS[ci]
    for off, v in ((0.0, 0.55), (2.5 * BEAT, 0.38)):
        for j, nn in enumerate(ch):
            tr.add(t + off + j * 0.012, epiano(midi(nn), 1.1, v), 0.034 * vol, -0.25 + 0.12 * j)
    tr.add(t, slow_pad([midi(n + 12) for n in ch[:3]], BAR, attack=0.8, tail=0.5), 0.028 * vol, 0.0)
    for b in range(4):
        if b in (0, 2):
            tr.add(t + b * BEAT, bass(midi(ROOTS[ci]), BEAT * 1.6), 0.20 * vol, 0.0)
            tr.add(t + b * BEAT, kick(), 0.20 * vol, 0.0)
        if b in (1, 3):
            tr.add(t + b * BEAT, snare_brush(bar * 4 + b), 0.085 * vol, 0.1)
        for h in (0.0, 0.5):
            tr.add(t + (b + h) * BEAT, bub(bar * 8 + b * 2 + int(h * 2)), 0.03 * vol, 0.35 if h else -0.35)
    # gotitas: corcheas que caen por la escala del acorde
    notes = [ch[4] + 12, ch[3] + 12, ch[2] + 12, ch[1] + 12]
    rng = np.random.default_rng(bar)
    for s in range(8):
        if rng.random() < 0.7:
            nn = notes[s % 4]
            tr.add(t + s * BEAT / 2, drip(midi(nn), 0.6), 0.02 * vol, -0.6 + 1.2 * rng.random())
    if deep:
        tr.add(t, bell(midi(ch[0] - 12), 0.6), 0.02 * vol, 0.0)
    if bar % 2 == 1:
        tr.add(t + 2 * BEAT, celesta(midi(ch[4] + 24), 0.5), 0.016 * vol, 0.3)

def build(V):
    dur = V.T_END + 0.5
    tr = Track(dur)
    # entrada: gotas que caen tras el chapuzón
    t_s = V.T_BONK
    for j, nn in enumerate([79, 75, 72, 70, 67]):
        tr.add(t_s + 0.15 + j * 0.09, drip(midi(nn), 0.8), 0.03, -0.5 + 0.25 * j)
    tr.add(t_s + 0.05, slow_pad([midi(n + 12) for n in (51, 58, 62)], 2.0, attack=0.25, tail=1.0), 0.045, 0.0)
    t = t_s + 0.8; bar = 0
    while t < V.T_END_SNAP + BAR:
        _bar(tr, t, bar, V.P(6) - 0.2 <= t <= V.P(7), 1.0)
        t += BAR; bar += 1
    st = np.stack([tr.L, tr.R], axis=1)
    tm = np.arange(st.shape[0]) / SR
    g = np.ones_like(tm)
    g *= np.clip(tm / 0.05, 0, 1)
    g *= np.clip((V.T_END_SNAP - tm) / 0.5, 0, 1)
    st *= g[:, None]
    d = int(0.32 * SR)
    st[d:, 0] += st[:-d, 1] * 0.2
    st[d:, 1] += st[:-d, 0] * 0.2
    return st[:int(dur * SR)]
