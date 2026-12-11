# Guion, tiempos de frases y utilidades de tiempo del capítulo 12 (las luces de Navidad).
# Cada frase sale de VERIFICACION.md (códigos N#). Tema de temporada pedido por el analista (sale antes del 15 dic).
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# (texto para ElevenLabs, subtítulo (con "/" para partir), pausa después en el video)
PHRASES = [
    # 0 · gancho: enchufa la serie, se prende y titila (N1)
    ("[excited] ¡Enchufo esta serie... y se prende y titila sola! ¿Cómo funcionan las LUCES DE NAVIDAD?",
     "¡Enchufo esta serie... / y se prende y TITILA sola! / ¿Cómo funcionan las LUCES DE NAVIDAD?", 0.5),
    # 1 · promesa (se cumple en las frases 7 y 8) (N5)
    ("[mischievously] Al final, te muestro el truco que las hace bailar.",
     "Al final, te muestro el TRUCO / que las hace bailar", 0.45),
    # 2 · en serie, 2,5 V x 50 = 120 V (N1, N2)
    ("[happy] Las de bombillito van en serie, uno tras otro: cada uno usa unos dos voltios y medio... y cincuenta en fila suman los ciento veinte voltios del enchufe en Colombia.",
     "Las de bombillito van EN SERIE, uno tras otro: / cada uno usa unos 2,5 VOLTIOS... / y 50 en fila suman los 120 V / del enchufe en Colombia", 0.45),
    # 3 · mini gancho: se saca uno y se apaga esa parte (N2)
    ("[surprised] Por eso, si sacas uno... ¡se apaga toda esa parte! El camino quedó cortado.",
     "Por eso, si SACAS uno... / ¡se apaga toda esa parte! / El camino quedó CORTADO", 0.45),
    # 4 · el alambrito escondido (shunt) (N3)
    ("[mischievously] ¿Y si uno se quema? Adentro tiene un alambrito escondido que le abre paso a la corriente... y los demás siguen prendidos.",
     "¿Y si uno se QUEMA? / Adentro tiene un ALAMBRITO escondido / que le abre paso a la corriente... / y los demás siguen prendidos", 0.4),
    # 5 · el bombillito intermitente con lámina bimetálica (N4)
    ("¿Y el parpadeo? En las viejas, un bombillito tiene una lámina que se calienta, se dobla y corta; se enfría y conecta... ¡y titila toda la fila!",
     "¿Y el PARPADEO? En las viejas, un bombillito / tiene una LÁMINA que se calienta, se dobla y CORTA; / se enfría y conecta... / ¡y titila toda la fila!", 0.45),
    # 6 · LED gasta ~70 % menos (N6)
    ("[excited] Las de ahora son LED: gastan como setenta por ciento menos.",
     "Las de ahora son LED: / gastan como 70 % MENOS", 0.45),
    # 7 · promesa: los LED son diodos (N5, cap. 4)
    ("[happy] Y el truco: los LED son diodos, ¡como en el capítulo cuatro! Solo dejan pasar corriente en un sentido.",
     "Y el truco: los LED son DIODOS, / ¡como en el capítulo 4! / Solo dejan pasar la corriente en UN SENTIDO", 0.4),
    # 8 · grupos al revés + la cajita que voltea la corriente (N5)
    ("[mischievously] Unos miran a un lado y otros al revés. La cajita voltea la corriente... ¡y prende unos, luego los otros!",
     "Unos miran a un lado / y otros AL REVÉS. / La cajita VOLTEA la corriente... / ¡y prende unos, luego los otros!", 0.5),
    # 9 · remate (N2–N5)
    ("[warmly] Así que son: un camino en serie, un alambrito salvavidas y una cajita que las hace bailar.",
     "Así que son: un camino EN SERIE, / un alambrito SALVAVIDAS / y una cajita que las hace BAILAR", 0.55),
    # 10 · CTA + reto + feliz Navidad (N7)
    ("[excited] ¡Dale me gusta, suscríbete y sígueme! [mischievously] Reto: tu serie tiene cien bombillitos y se apaga solo la mitad. ¿Cuántos caminos tiene? [happy] ¡Feliz Navidad!",
     "¡Dale me gusta, suscríbete y sígueme! / Reto: tu serie tiene 100 bombillitos / y se apaga solo la MITAD. / ¿Cuántos caminos tiene? / ¡Feliz Navidad!", 2.4),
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
