# Guion, tiempos de frases y utilidades de tiempo del capítulo 14 (la tarjeta madre). v2 (más largo, pedido por Edwin el 14 dic).
# Pedido por @EmmanuelAbaunza-t1s (YouTube, caps. 5 y 6). Cada frase sale de VERIFICACION.md (M#).
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# (texto para ElevenLabs, subtítulo (con "/" para partir), pausa después en el video)
PHRASES = [
    ('[excited] ¡Aprieto el botón... BIP, y todo el PC despierta! ¿Qué es una TARJETA MADRE?',
     '¡Aprieto el botón... BIP, / y todo el PC DESPIERTA! / ¿Qué es una TARJETA MADRE?', 0.45),
    ('[happy] Emmanuel Abaunza me preguntó eso... y cómo funciona una computadora. [mischievously] Al final te muestro qué es lo primero que despierta cuando prendes el PC.',
     '@EmmanuelAbaunza-t1s me preguntó eso... / y cómo funciona una COMPUTADORA. / Al final te muestro qué es / lo PRIMERO que despierta', 0.45),
    ('Imagina una ciudad: el procesador es el alcalde que piensa, la RAM es su escritorio con lo que usa ahora mismo... y el disco es la bodega donde se guarda todo.',
     'Imagina una CIUDAD: / el PROCESADOR es el alcalde que piensa, / la RAM es su ESCRITORIO... / y el DISCO es la bodega', 0.45),
    ('[surprised] ¿Y quién los conecta? La tarjeta madre: el mapa de calles de la ciudad. Sin ella, cada pieza estaría sola.',
     '¿Y quién los CONECTA? / La tarjeta madre: / el MAPA DE CALLES de la ciudad. / Sin ella, cada pieza estaría SOLA', 0.45),
    ('Por dentro es fibra de vidrio con varias capas de cobre, como un sánduche. Esas líneas son caminos de cobre, algunos más delgados que un pelo, y por ahí viajan los datos.',
     'Por dentro es FIBRA DE VIDRIO / con varias capas de COBRE, como un sánduche. / Esas líneas son CAMINOS de cobre, / algunos más delgados que un PELO', 0.45),
    ('[mischievously] Pero aquí viene lo raro: la fuente le da doce voltios... y el procesador solo quiere cerca de uno.',
     'Pero aquí viene lo RARO: / la fuente le da 12 VOLTIOS... / y el procesador solo quiere / cerca de 1', 0.45),
    ('[happy] Por eso, alrededor del procesador están los reguladores: bobinas como las del capítulo ocho y condensadores como los del cinco, que bajan el voltaje y lo dejan parejito.',
     'Por eso están los REGULADORES: / BOBINAS como las del cap. 8 / y CONDENSADORES como los del cap. 5, / que bajan el voltaje y lo dejan PAREJITO', 0.45),
    ('El chipset es el agente de tránsito: reparte el tráfico entre el procesador, los USB, los discos y el sonido.',
     'El CHIPSET es el agente de TRÁNSITO: / reparte el tráfico entre el procesador, / los USB, los discos y el sonido', 0.45),
    ('[surprised] ¿Y esa pila redonda? Es una C R dos cero tres dos: mantiene el reloj andando, y en muchos PC tus ajustes, aunque lo desconectes.',
     '¿Y esa PILA redonda? Es una CR2032: / mantiene el RELOJ andando, / y en muchos PC tus AJUSTES, / aunque lo desconectes', 0.45),
    ('[excited] Y lo prometido: lo primero que despierta es el chip de la BIOS. Revisa que estén la memoria, el disco y la pantalla... y le pasa el mando al sistema.',
     'Y lo PROMETIDO: lo primero que despierta / es el chip de la BIOS. / Revisa la memoria, el disco y la pantalla... / y le pasa el MANDO al sistema', 0.45),
    ('[happy] Si algo falta, te avisa con pitidos. Ese bip del principio... era la BIOS diciendo: todo bien.',
     'Si algo FALTA, te avisa con PITIDOS. / Ese BIP del principio... / era la BIOS diciendo: / ¡todo bien!', 0.45),
    ('[warmly] Así que: la tarjeta madre no piensa ni guarda... pero sin ella nada se habla. Gracias, Emmanuel, por la idea: este es el capítulo uno de la serie del PC.',
     'La tarjeta madre no PIENSA ni GUARDA... / pero sin ella NADA se habla. / Gracias, @EmmanuelAbaunza-t1s: / CAPÍTULO 1 de la serie del PC', 0.5),
    ('[excited] ¡Dale me gusta, suscríbete y sígueme! [mischievously] Reto: si le quitas la pila al PC y lo desconectas, ¿qué es lo primero que olvida? Respóndeme en los comentarios. [happy] ¡Nos vemos!',
     '¡Dale me gusta, suscríbete y sígueme! / RETO: si le quitas la pila y lo desconectas, / ¿qué es lo PRIMERO que olvida? / ¡Nos vemos!', 2.4),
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
