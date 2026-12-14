# Guion, tiempos de frases y utilidades de tiempo del capítulo 15 (el celular contra el agua). v2 (más largo, pedido por Edwin el 14 dic).
# Pedido por @eselpa_YT1 (YouTube, cap. 6). Cada frase sale de VERIFICACION.md (A#).
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# (texto para ElevenLabs, subtítulo (con "/" para partir), pausa después en el video)
PHRASES = [
    ('[excited] ¡SPLASH! Cayó al agua... y ahora escupe gotas mientras suena. ¿Cómo un celular aguanta el AGUA si tiene huecos?',
     '¡SPLASH! Cayó al agua... / y ahora ESCUPE gotas mientras suena. / ¿Cómo un celular aguanta el AGUA / si tiene HUECOS?', 0.45),
    ('[happy] Eselpa ye te uno me lo preguntó. [mischievously] Y al final te digo si meterlo en arroz sirve... o no.',
     '@eselpa_YT1 me lo preguntó. / Y al final te digo / si meterlo en ARROZ sirve... / o NO', 0.45),
    ('El truco: el agua no puede pasar... pero el aire y el sonido sí.',
     'El TRUCO: / el agua NO puede pasar... / pero el AIRE y el SONIDO sí', 0.45),
    ('Primero, pegante y empaques de caucho rodean la pantalla, la tapa y los botones. Todo el cuerpo queda sellado, como una caja hermética.',
     'Primero, PEGANTE y EMPAQUES de caucho / rodean la pantalla, la tapa y los botones. / Todo queda sellado, / como una caja HERMÉTICA', 0.45),
    ('[surprised] Pero el parlante y el micrófono necesitan aire. Ahí ponen una telita parecida a la de las chaquetas impermeables, con poros diminutos.',
     'Pero el parlante y el micrófono / necesitan AIRE. / Ahí ponen una TELITA, como la de las chaquetas / impermeables, con poros DIMINUTOS', 0.45),
    ('[happy] El agua tiene tensión superficial: sus gotas se mantienen juntas y no se meten por poros tan pequeños... pero las vibraciones del sonido sí atraviesan la telita.',
     'El agua tiene TENSIÓN SUPERFICIAL: / sus gotas se mantienen JUNTAS / y no se meten por poros tan pequeños... / pero el SONIDO sí atraviesa', 0.45),
    ('[mischievously] ¿Y las gotas del principio? Algunos celulares tienen un modo que pone un sonido grave: la telita vibra y empuja el agua para afuera.',
     '¿Y las gotas del PRINCIPIO? / Algunos celulares ponen un sonido GRAVE: / la telita VIBRA / y empuja el agua para AFUERA', 0.45),
    ('El puerto de carga está sellado por dentro: el agua moja los contactos, pero no llega a la placa. Por eso algunos te avisan que no cargues hasta que se seque.',
     'El puerto de carga está SELLADO por dentro: / el agua moja los contactos, / pero NO llega a la placa. / Algunos avisan: no cargues hasta que se seque', 0.45),
    ('[happy] ¿Y el IP sesenta y ocho? El seis significa que no entra polvo. El ocho, que aguanta sumergido más de un metro, en lo que diga la marca... y probado en agua dulce.',
     '¿Y el IP68? / El 6: NO entra polvo. / El 8: aguanta SUMERGIDO más de 1 metro, / en lo que diga la marca... en agua DULCE', 0.45),
    ('[mischievously] Pero ojo: el pegante se gasta con los años, los golpes y el calor. El mar, la piscina y el jabón lo dañan más rápido. Por eso casi ninguna garantía cubre el agua.',
     'Pero OJO: el pegante se GASTA / con los años, los golpes y el calor. / El mar, la piscina y el jabón lo dañan MÁS. / Casi ninguna GARANTÍA cubre el agua', 0.45),
    ('[surprised] Y adentro tienen un papelito que se pone rojo si le cae agua. Así el técnico sabe si se mojó.',
     'Y adentro tienen un PAPELITO / que se pone ROJO si le cae agua. / Así el técnico SABE / si se mojó', 0.45),
    ('[warmly] Lo prometido: el arroz no sirve. Lo mejor es apagarlo, secarlo por fuera y dejarlo secar al aire. Gracias, eselpa, por la pregunta.',
     'Lo PROMETIDO: el arroz NO sirve. / Apágalo, sécalo por fuera / y déjalo secar al AIRE. / Gracias, @eselpa_YT1, por la pregunta', 0.5),
    ('[excited] ¡Dale me gusta, suscríbete y sígueme! [mischievously] Reto: IP sesenta y siete o IP sesenta y ocho, ¿cuál aguanta más hondo? Respóndeme en los comentarios. [happy] ¡Nos vemos!',
     '¡Dale me gusta, suscríbete y sígueme! / RETO: ¿IP67 o IP68? / ¿Cuál aguanta más HONDO? / ¡Nos vemos!', 2.4),
]

START = 0.8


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
