# Guion, tiempos de frases y utilidades de tiempo del video de regreso (por qué estuve ausente).
# Guion aprobado por Edwin el 11 dic 2026, tal cual.
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# (texto para ElevenLabs, subtítulo (con "/" para partir), pausa después en el video)
PHRASES = [
    # 0 · la tele se prende: saludo tímido
    ("[warmly] Hola... sí, soy yo. Sé que estuve un tiempo sin aparecer.",
     "Hola... sí, soy yo. / Sé que estuve un tiempo / sin aparecer", 0.5),
    # 1 · el trabajo
    ("La verdad, el trabajo me tuvo muy ocupado.",
     "La verdad, el TRABAJO / me tuvo muy ocupado", 0.45),
    # 2 · videos con IA
    ("Y les confieso algo: hacer estos videos con inteligencia artificial me gusta, pero últimamente me sentía raro.",
     "Y les confieso algo: / hacer estos videos con IA / me GUSTA, / pero últimamente me sentía RARO", 0.45),
    # 3 · hay mucho de eso
    ("Hay muchísimo contenido así, y yo quería hacer algo distinto.",
     "Hay MUCHÍSIMO contenido así, / y yo quería hacer algo DISTINTO", 0.45),
    # 4 · sin saber qué hacer
    ("Me quedé un rato sin saber qué hacer.",
     "Me quedé un rato / sin saber qué hacer", 0.55),
    # 5 · volví
    ("[happy] Pero extrañaba enseñar. Así que volví.",
     "Pero extrañaba ENSEÑAR. / Así que VOLVÍ", 0.5),
    # 6 · poco a poco
    ("[warmly] Todavía no me siento del todo cómodo, no les voy a mentir. Pero prefiero volver poco a poco que quedarme quieto.",
     "Todavía no me siento / del todo cómodo, / no les voy a mentir. / Pero prefiero volver POCO A POCO / que quedarme quieto", 0.45),
    # 7 · la comunidad
    ("[excited] Y aquí entran ustedes: ¿qué les gustaría ver? ¿Cómo hacemos este canal diferente? Los leo en los comentarios.",
     "Y aquí entran USTEDES: / ¿qué les gustaría ver? / ¿Cómo hacemos este canal / DIFERENTE? / Los leo en los comentarios", 0.5),
    # 8 · cierre
    ("[happy] Y sí... ya volvieron los capítulos.",
     "Y sí... / ya VOLVIERON los capítulos", 2.4),
]

START = 1.4


def tts_text():
    return ' [long pause] '.join(p[0] for p in PHRASES)


def _est(sub):
    words = len(re.sub(r'[^\w@ ]', ' ', sub).split())
    pauses = sub.count('...')
    return words / 2.7 + 0.3 * pauses + 0.25


def load_cuts():
    p = os.path.join(HERE, 'voice_cuts.json')
    if os.path.exists(p):
        return json.load(open(p))
    return None


class Timeline:
    def __init__(self):
        cuts = load_cuts()
        self.cuts = cuts
        self.T = []; self.D = []
        t = START
        for i, (tts, sub, gap) in enumerate(PHRASES):
            if cuts:
                d = cuts[i]['b'] - cuts[i]['a']
            else:
                d = _est(sub)
            self.T.append(t); self.D.append(d)
            t += d + (gap * 0.7 if i < len(PHRASES) - 1 else gap)
        self.END = t
        self.words = {}
        if cuts:
            for i, c in enumerate(cuts):
                if 'words' in c:
                    self.words[i] = c['words']

    def s(self, i):
        return self.T[i]

    def e(self, i):
        return self.T[i] + self.D[i]

    def kw(self, i, word, occ=0, after=False):
        """tiempo (en el video) en que empieza 'word' dentro de la frase i"""
        if i in self.words:
            ws = self.words[i]
            n = 0
            for w in ws:
                if word.lower() in w['w'].lower():
                    if n == occ:
                        base = self.cuts[i]['a']
                        return self.T[i] + (w['e'] if after else w['s']) - base
                    n += 1
        sub = PHRASES[i][1].replace(' / ', ' ').lower()
        k = -1
        for _ in range(occ + 1):
            k = sub.find(word.lower(), k + 1)
        if k < 0:
            raise KeyError(f'palabra {word!r} no está en la frase {i}')
        if after:
            k += len(word)
        return self.T[i] + self.D[i] * self.char_to_frac(i, k / max(1, len(sub)))

    def char_to_frac(self, i, c):
        # mapeo por tramos usando las pausas internas reales de la voz
        pts = [(0.0, 0.0)]
        if self.cuts and self.cuts[i].get('anchors'):
            for cf, g0, g1 in self.cuts[i]['anchors']:
                pts.append((cf, g0)); pts.append((cf + 1e-4, g1))
        pts.append((1.0, 1.0))
        for (c0, t0), (c1, t1) in zip(pts, pts[1:]):
            if c <= c1:
                return t0 + (t1 - t0) * (c - c0) / max(1e-6, c1 - c0)
        return 1.0

    def subtitle_at(self, t):
        for i, (tts, sub, gap) in enumerate(PHRASES):
            a, b = self.T[i], self.T[i] + self.D[i]
            if a - 0.05 <= t <= b + 0.25:
                parts = [p.strip() for p in sub.split(' / ')]
                if len(parts) == 1:
                    return parts[0], i
                tot = sum(len(p) for p in parts)
                acc = 0
                for j, p in enumerate(parts):
                    acc += len(p)
                    edge = a + (b - a) * self.char_to_frac(i, acc / tot)
                    if i in self.words:
                        first = parts[j + 1].split()[0].strip('¡¿,.!?').lower() if j + 1 < len(parts) else None
                        if first:
                            try:
                                edge = self.kw(i, first) - 0.05
                            except KeyError:
                                pass
                    if t < edge or j == len(parts) - 1:
                        return p, i
        return None, None


TL = Timeline()

if __name__ == '__main__':
    txt = tts_text()
    open(os.path.join(HERE, 'tts.txt'), 'w').write(txt + '\n')
    words = sum(len(re.sub(r'\[[^\]]*\]', '', p[0]).split()) for p in PHRASES)
    chars = len(re.sub(r'\[[^\]]*\]', '', txt).replace('  ', ' '))
    print('frases', len(PHRASES), 'palabras', words, 'caracteres', len(txt), 'sin etiquetas', chars)
    print('duración estimada', round(TL.END, 1), 's')
    for i in range(len(PHRASES)):
        print(i, round(TL.s(i), 1), round(TL.e(i), 1))
