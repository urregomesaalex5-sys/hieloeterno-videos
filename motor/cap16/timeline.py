# Guion, tiempos de frases y utilidades de tiempo del capítulo 16 (rescatar datos de un celular dañado).
# Pedido por @CésarSánchezBautista (YouTube, cap. 6). Cada frase sale de VERIFICACION.md (R#).
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# (texto para ElevenLabs, subtítulo (con "/" para partir), pausa después en el video)
PHRASES = [
    ('[excited] ¿Se pueden RESCATAR los datos de un celular dañado? César Sánchez preguntó si se puede sacar la información directo de la memoria. [mischievously] Depende de qué tan viejo sea.',
     '¿Se pueden RESCATAR los datos / de un celular DAÑADO? / @CésarSánchezBautista preguntó / si se puede sacar directo de la MEMORIA. / Depende de qué tan VIEJO sea', 0.45),
    ('Tus fotos viven en un chip de memoria soldado a la placa. En el capítulo seis te mostré cómo.',
     'Tus fotos viven en un CHIP de memoria / soldado a la placa. / En el CAP. 6 te mostré cómo', 0.45),
    ('En los celulares viejos, un laboratorio desoldaba ese chip y lo leía con un lector. Eso se llama chip of.',
     'En los celulares VIEJOS, un laboratorio / desoldaba ese chip y lo LEÍA. / Eso se llama CHIP-OFF', 0.45),
    ('[surprised] Pero hoy casi todos los celulares cifran todo: tus fotos se guardan revueltas... y la llave vive dentro del procesador, junto con tu clave.',
     'Pero HOY casi todos los celulares / CIFRAN todo: / tus fotos se guardan REVUELTAS... / y la LLAVE vive dentro del procesador, / junto con tu clave', 0.45),
    ('[mischievously] Si sacas solo el chip, te llevas un candado sin llave: puro ruido.',
     'Si sacas solo el chip, / te llevas un CANDADO sin llave: / puro RUIDO', 0.45),
    ('Lo que funciona es revivir el celular original: un técnico repara la placa hasta que prenda... y ahí copias todo.',
     'Lo que funciona es REVIVIR el celular original: / un técnico repara la placa hasta que PRENDA... / y ahí copias todo', 0.45),
    ('[happy] Si solo se rompió la pantalla, en Android puedes conectarle un mouse con un adaptador O T G.',
     'Si solo se rompió la PANTALLA, / en Android puedes conectarle un MOUSE / con un adaptador OTG', 0.45),
    ('Y si tiene microSD, esa sí la lees en otro aparato.',
     'Y si tiene MICROSD, / esa sí la lees en otro aparato', 0.45),
    ('[warmly] Y lo más fácil: activa hoy la copia en la nube. Gracias, César, por la pregunta.',
     'Y lo más FÁCIL: / activa HOY la copia en la nube. / Gracias, @CésarSánchezBautista, por la pregunta', 0.5),
    ('[excited] ¡Dale me gusta, suscríbete y sígueme! Y cuéntame en los comentarios: ¿has perdido fotos por un celular dañado? [happy] ¡Nos vemos!',
     '¡Dale me gusta, suscríbete y sígueme! / Cuéntame en los comentarios: / ¿has perdido FOTOS por un celular dañado? / ¡Nos vemos!', 2.4),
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
