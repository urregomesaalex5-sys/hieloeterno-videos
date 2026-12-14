# Guion, tiempos de frases y utilidades de tiempo del capítulo 14 (la tarjeta madre).
# Pedido por @EmmanuelAbaunza-t1s (YouTube, caps. 5 y 6). Cada frase sale de VERIFICACION.md (M#).
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# (texto para ElevenLabs, subtítulo (con "/" para partir), pausa después en el video)
PHRASES = [
    ('[excited] ¿Qué es una TARJETA MADRE? Emmanuel Abaunza me preguntó eso... y cómo funciona una computadora. Hoy empezamos por la base.',
     '¿Qué es una TARJETA MADRE? / @EmmanuelAbaunza-t1s me preguntó eso... / y cómo funciona una COMPUTADORA. / Hoy empezamos por la BASE', 0.45),
    ('[happy] Imagina una ciudad: el procesador es el alcalde que piensa, la RAM es su escritorio con lo que usa ahora mismo... y el disco es la bodega donde se guarda todo.',
     'Imagina una CIUDAD: / el PROCESADOR es el alcalde que piensa, / la RAM es su ESCRITORIO... / y el DISCO es la bodega', 0.45),
    ('[surprised] ¿Y quién los conecta? La tarjeta madre: el mapa de calles de la ciudad.',
     '¿Y quién los CONECTA? / La tarjeta madre: / el MAPA DE CALLES de la ciudad', 0.45),
    ('Por dentro es fibra de vidrio con varias capas de cobre, como un sánduche... y esas líneas son caminos por donde viajan los datos.',
     'Por dentro es FIBRA DE VIDRIO / con varias capas de COBRE, como un sánduche... / y esas líneas son CAMINOS / por donde viajan los datos', 0.45),
    ('Los reguladores bajan los doce voltios de la fuente a cerca de un voltio para el procesador.',
     'Los REGULADORES bajan / los 12 V de la fuente / a cerca de 1 V / para el procesador', 0.45),
    ('[mischievously] El chipset es el agente de tránsito: reparte el tráfico hacia los USB y los discos.',
     'El CHIPSET es el agente de TRÁNSITO: / reparte el tráfico / hacia los USB y los discos', 0.45),
    ('La pila redonda es una C R dos cero tres dos: mantiene la hora y, en muchos PC, tus ajustes cuando está apagado.',
     'La pila redonda es una CR2032: / mantiene la HORA / y, en muchos PC, tus AJUSTES / cuando está apagado', 0.45),
    ('[excited] Y el chip de la BIOS es lo primero que despierta al prender: revisa que todo esté... y le pasa el mando al sistema.',
     'Y el chip de la BIOS / es lo PRIMERO que despierta al prender: / revisa que todo esté... / y le pasa el MANDO al sistema', 0.45),
    ('[warmly] Gracias, Emmanuel, por la idea. Este es el capítulo uno de la serie del PC.',
     'Gracias, @EmmanuelAbaunza-t1s, por la idea. / Este es el CAPÍTULO 1 / de la serie del PC', 0.5),
    ('[excited] ¡Dale me gusta, suscríbete y sígueme! Y cuéntame en los comentarios: ¿qué parte del PC abrimos después? [happy] ¡Nos vemos!',
     '¡Dale me gusta, suscríbete y sígueme! / Cuéntame en los comentarios: / ¿qué parte del PC abrimos DESPUÉS? / ¡Nos vemos!', 2.4),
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
