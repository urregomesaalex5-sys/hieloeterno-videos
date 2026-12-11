# Guion, tiempos de frases y utilidades de tiempo del capítulo 13 (la teoría del internet muerto).
# Cada frase sale de VERIFICACION.md (códigos V#). Tema pedido por Edwin el 11 dic 2026 (no es un componente).
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# (texto para ElevenLabs, subtítulo (con "/" para partir), pausa después en el video)
PHRASES = [
    # 0 · gancho: los comentarios iguales se vuelven robots (V1)
    ("[excited] ¿Y si casi nadie de los que comentan aquí... fuera humano? ¿Está MUERTO el internet?",
     "¿Y si casi nadie de los que comentan aquí... / fuera HUMANO? / ¿Está MUERTO el internet?", 0.5),
    # 1 · hoy no es un componente + promesa
    ("[mischievously] Hoy no toca componente: es una teoría. Veamos qué parte es real... y qué parte es cuento.",
     "Hoy no toca componente: / es una TEORÍA. / Veamos qué parte es REAL... / y qué parte es CUENTO", 0.45),
    # 2 · qué dice (V1)
    ("[happy] La teoría del internet muerto dice que casi todo lo que ves lo hacen bots e inteligencia artificial... y que quedan pocas personas.",
     "La teoría del INTERNET MUERTO dice / que casi todo lo que ves / lo hacen BOTS e inteligencia artificial... / y que quedan pocas personas", 0.45),
    # 3 · la versión conspirativa (V1)
    ("[mischievously] La versión más loca dice que murió en el dos mil dieciséis... y que lo hacen a propósito para controlarnos.",
     "La versión más LOCA dice / que murió en 2016... / y que lo hacen A PROPÓSITO / para controlarnos", 0.45),
    # 4 · de dónde salió (V2)
    ("Nació en un foro en el dos mil veintiuno, y una revista de Estados Unidos la volvió famosa.",
     "Nació en un FORO en 2021, / y la revista The Atlantic / la volvió FAMOSA", 0.45),
    # 5 · lo que sí tiene base: tráfico de bots (V3)
    ("[surprised] ¿Lo raro? Una parte sí tiene base: en el dos mil veinticuatro, los bots ya eran el cincuenta y uno por ciento del tráfico de internet.",
     "¿Lo raro? Una parte SÍ tiene base: / en 2024, los bots ya eran / el 51 % del TRÁFICO de internet", 0.45),
    # 6 · artículos hechos con IA (V4)
    ("Y según un estudio, cerca de la mitad de los artículos nuevos en inglés ya los escribe una inteligencia artificial.",
     "Y según un estudio, cerca de la MITAD / de los artículos nuevos en inglés / ya los escribe una IA", 0.45),
    # 7 · Jesús de camarones (V5)
    ("[laughs] En Facebook, una imagen de Jesús hecho de camarones se llenó de miles de amén... y nadie sabe cuántos eran de personas.",
     "En Facebook, una imagen de JESÚS / hecho de CAMARONES / se llenó de miles de \"amén\"... / y nadie sabe cuántos eran de personas", 0.45),
    # 8 · Sam Altman (V6)
    ("[surprised] Hasta el jefe de ChatGPT dijo que nunca se la creyó... pero que ahora ve muchas cuentas manejadas por IA.",
     "Hasta el jefe de ChatGPT dijo / que nunca se la CREYÓ... / pero que ahora ve muchas cuentas / manejadas por IA", 0.45),
    # 9 · lo que NO está probado (V7)
    ("[mischievously] Pero ojo: que haya bots no prueba un plan secreto. Muchos son buscadores que leen páginas, y nadie ha demostrado que el internet esté muerto.",
     "Pero OJO: que haya bots / no prueba un PLAN SECRETO. / Muchos son buscadores que leen páginas, / y nadie ha DEMOSTRADO / que el internet esté muerto", 0.45),
    # 10 · remate + confesión de la voz (V8)
    ("[warmly] Así que: bots, sí. Internet muerto... no. Pero cada vez cuesta más saber quién es humano. [laughs] Y confieso: mi voz la hace una IA.",
     "Así que: bots, SÍ. / Internet muerto... NO. / Pero cada vez cuesta más saber / quién es HUMANO. / Y confieso: / mi voz la hace una IA", 0.55),
    # 11 · CTA + pregunta para comentar
    ("[excited] ¡Dale me gusta, suscríbete y sígueme! [mischievously] Y si eres humano, demuéstralo: escribe en los comentarios algo que un bot nunca diría. [happy] ¡Nos vemos!",
     "¡Dale me gusta, suscríbete y sígueme! / Y si eres HUMANO, demuéstralo: / escribe en los comentarios / algo que un bot NUNCA diría. / ¡Nos vemos!", 2.4),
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
