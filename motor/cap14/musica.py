# Música original del capítulo 14: "la tarjeta madre".
# Arranque: acorde de encendido (Do mayor que sube en arpegio, nada copiado de ningún sistema).
# Luego un groove tranquilo a 96 BPM (Cmaj9–Am9–Fmaj9–G6) con un arpegio rapidito de "datos" que corre
# por el estéreo como los cuadritos por las pistas, un tic de reloj en el hi-hat (la pila CR2032)
# y, en el remate, un bip suave de la BIOS al principio de cada compás.
import math
import numpy as np
from sfx import SR, lp_fast, hp_fast
from music import Track, epiano, slow_pad, bass, kick, snare_brush, shaker, pluck, bell, celesta, midi

BPM = 96
BEAT = 60 / BPM
BAR = 4 * BEAT
CHORDS = [[48, 55, 59, 62, 64], [45, 52, 55, 59, 60], [41, 48, 52, 55, 57], [43, 50, 55, 59, 64]]
ROOTS = [36, 33, 29, 31]

def tick(seed):
    n = int(0.03 * SR)
    x = np.random.default_rng(seed).standard_normal(n)
    return hp_fast(x, 6000) * np.exp(-np.arange(n) / SR * 120) * 0.6

def blip(f, vel=1.0):
    n = int(0.09 * SR); t = np.arange(n) / SR
    y = np.sign(np.sin(2 * np.pi * f * t)) * 0.4 + np.sin(2 * np.pi * f * t) * 0.6
    return lp_fast(y, 3500) * np.exp(-t * 35) * vel

def _bar(tr, t, bar, bios, vol=1.0):
    ci = bar % 4
    ch = CHORDS[ci]
    for off, v in ((0.0, 0.6), (2.5 * BEAT, 0.42)):
        for j, nn in enumerate(ch):
            tr.add(t + off + j * 0.01, epiano(midi(nn), 1.0, v), 0.036 * vol, -0.25 + 0.12 * j)
    tr.add(t, slow_pad([midi(n + 12) for n in ch[:3]], BAR, attack=0.7, tail=0.4), 0.026 * vol, 0.0)
    for b in range(4):
        if b in (0, 2):
            tr.add(t + b * BEAT, bass(midi(ROOTS[ci]), BEAT * 1.5), 0.20 * vol, 0.0)
            tr.add(t + b * BEAT, kick(), 0.22 * vol, 0.0)
        if b in (1, 3):
            tr.add(t + b * BEAT, snare_brush(bar * 4 + b), 0.09 * vol, 0.1)
        for h in (0.0, 0.5):
            tr.add(t + (b + h) * BEAT, tick(bar * 8 + b * 2 + int(h * 2)), 0.06 * vol, 0.4 if h else -0.3)
    # datos: arpegio de dieciseisavos que cruza el estéreo
    notes = [ch[1] + 24, ch[2] + 24, ch[3] + 24, ch[4] + 12]
    for s in range(16):
        nn = notes[s % 4] if (s // 4) % 2 == 0 else notes[3 - s % 4]
        tr.add(t + s * BEAT / 4, blip(midi(nn), 0.5 if s % 4 == 0 else 0.3), 0.012 * vol, -0.6 + 1.2 * (s / 15))
    if bios:
        tr.add(t, blip(midi(91), 0.8), 0.02 * vol, 0.0)
    if bar % 2 == 1:
        tr.add(t + 2 * BEAT, bell(midi(ch[4] + 24), 0.5), 0.014 * vol, 0.3)

def build(V):
    dur = V.T_END + 0.5
    t_on = V.T_BONK
    tr = Track(dur)
    # acorde de encendido
    for j, nn in enumerate([48, 52, 55, 60, 64, 67, 72]):
        tr.add(t_on + 0.06 + j * 0.06, celesta(midi(nn + 12), 0.8), 0.03, -0.4 + 0.13 * j)
    tr.add(t_on + 0.05, slow_pad([midi(n + 12) for n in (48, 55, 64)], 2.2, attack=0.3, tail=1.0), 0.05, 0.0)
    t = V.T_TITLE + 0.9; bar = 0
    t_bios = V.P(9)
    while t < V.T_END_SNAP + BAR:
        _bar(tr, t, bar, t_bios - 0.2 <= t <= V.P(11), 1.0)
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
