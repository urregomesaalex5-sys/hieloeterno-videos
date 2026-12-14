# Guion, tiempos de frases y utilidades de tiempo del capítulo 15 (el celular contra el agua).
# Pedido por @eselpa_YT1 (YouTube, cap. 6). Cada frase sale de VERIFICACION.md (A#).
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# (texto para ElevenLabs, subtítulo (con "/" para partir), pausa después en el video)
PHRASES = [
    ('[excited] ¿Cómo un celular aguanta el AGUA si tiene huecos? Eselpa ye te uno me lo preguntó.',
     '¿Cómo un celular aguanta el AGUA / si tiene HUECOS? / @eselpa_YT1 me lo preguntó', 0.45),
    ('[mischievously] El truco: el agua no pasa... pero el aire y el sonido sí.',
     'El truco: el agua NO pasa... / pero el AIRE y el SONIDO sí', 0.45),
    ('Primero, pegante y empaques de caucho sellan la pantalla y la tapa, como una caja hermética.',
     'Primero, PEGANTE y EMPAQUES de caucho / sellan la pantalla y la tapa, / como una caja HERMÉTICA', 0.45),
    ('[surprised] En el parlante y el micrófono hay una telita con poros tan pequeños que el agua no entra... pero las vibraciones del sonido sí pasan.',
     'En el parlante y el micrófono hay una TELITA / con poros tan pequeños que el agua NO entra... / pero las VIBRACIONES del sonido sí pasan', 0.45),
    ('Y el puerto de carga está sellado por dentro: el agua moja los contactos, pero no llega a la placa.',
     'Y el puerto de carga está SELLADO por dentro: / el agua moja los contactos, / pero NO llega a la placa', 0.45),
    ('[happy] ¿Y el IP sesenta y ocho? El seis: no entra polvo. El ocho: aguanta sumergido más de un metro, en lo que diga la marca... y en agua dulce.',
     '¿Y el IP68? / El 6: NO entra polvo. / El 8: aguanta SUMERGIDO más de 1 metro, / en lo que diga la marca... y en agua DULCE', 0.45),
    ('[mischievously] Pero ojo: el pegante se gasta con los años, los golpes y el calor... y el mar, la piscina y el jabón lo dañan más.',
     'Pero OJO: el pegante se GASTA / con los años, los golpes y el calor... / y el mar, la piscina y el jabón / lo dañan MÁS', 0.45),
    ('Por eso casi ninguna garantía cubre el agua.',
     'Por eso casi ninguna GARANTÍA / cubre el agua', 0.45),
    ('[warmly] Y si se moja: apágalo... y nada de meterlo en arroz. Gracias, eselpa, por la pregunta.',
     'Y si se moja: APÁGALO... / y nada de meterlo en ARROZ. / Gracias, @eselpa_YT1, por la pregunta', 0.5),
    ('[excited] ¡Dale me gusta, suscríbete y sígueme! Y cuéntame en los comentarios: ¿a tu celular se le ha metido agua? [happy] ¡Nos vemos!',
     '¡Dale me gusta, suscríbete y sígueme! / Cuéntame en los comentarios: / ¿a tu celular se le ha metido AGUA? / ¡Nos vemos!', 2.4),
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
