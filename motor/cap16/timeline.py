# Guion, tiempos de frases y utilidades de tiempo del capítulo 16 (rescatar datos de un celular dañado). v2 (más largo, pedido por Edwin el 14 dic).
# Pedido por @CésarSánchezBautista (YouTube, cap. 6). Cada frase sale de VERIFICACION.md (R#).
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# (texto para ElevenLabs, subtítulo (con "/" para partir), pausa después en el video)
PHRASES = [
    ('[excited] ¡CRAC! Se estrelló... y todas sus fotos quedaron atrapadas adentro. ¿Se pueden RESCATAR los datos de un celular dañado?',
     '¡CRAC! Se ESTRELLÓ... / y todas sus fotos quedaron ATRAPADAS. / ¿Se pueden RESCATAR los datos / de un celular dañado?', 0.45),
    ('[happy] César Sánchez preguntó si se puede sacar la información directo de la memoria. [mischievously] Al final te digo lo más fácil para que nunca te pase.',
     '@CésarSánchezBautista preguntó / si se puede sacar directo de la MEMORIA. / Al final te digo lo más FÁCIL / para que nunca te pase', 0.45),
    ('Tus fotos viven en un chip de memoria soldado a la placa: electrones atrapados que guardan unos y ceros, como te mostré en el capítulo seis.',
     'Tus fotos viven en un CHIP de memoria / soldado a la placa: / ELECTRONES atrapados con unos y ceros, / como en el CAP. 6', 0.45),
    ('[surprised] Respuesta corta: depende de qué tan viejo sea el celular.',
     'Respuesta CORTA: / depende de qué tan VIEJO / sea el celular', 0.45),
    ('En los viejos, un laboratorio desoldaba ese chip con aire caliente, lo ponía en un lector... y copiaba todo. Eso se llama chip of.',
     'En los VIEJOS, un laboratorio / desoldaba ese chip con AIRE CALIENTE, / lo ponía en un LECTOR... / y copiaba todo: CHIP-OFF', 0.45),
    ('[mischievously] Pero aquí viene lo raro: hoy casi todos los celulares cifran todo. Tus fotos se guardan revueltas, como un rompecabezas imposible.',
     'Pero aquí viene lo RARO: / hoy casi todos los celulares CIFRAN todo. / Tus fotos se guardan REVUELTAS, / como un rompecabezas imposible', 0.45),
    ('Y la llave para ordenarlas vive en una zona segura dentro del procesador, amarrada a tu clave de bloqueo.',
     'Y la LLAVE para ordenarlas / vive dentro del PROCESADOR, / amarrada a tu clave / de bloqueo', 0.45),
    ('[surprised] Si sacas solo el chip de memoria, te llevas un candado sin llave: puro ruido. Así, si alguien roba el chip, no puede ver tus fotos.',
     'Si sacas solo el chip, / te llevas un CANDADO sin llave: / puro RUIDO. / Si alguien roba el chip, NO ve tus fotos', 0.45),
    ('[happy] Entonces, lo que funciona es revivir el celular original. Un técnico repara la placa: un conector, un corto, la batería... hasta que prenda. Ahí pones tu clave y copias todo.',
     'Lo que funciona es REVIVIR el original. / Un técnico repara la placa: / un conector, un corto, la batería... / hasta que PRENDA', 0.45),
    ('[mischievously] Ojo: no lo calientes ni lo metas al congelador en casa. Y nunca lo restablezcas de fábrica: eso borra la llave para siempre.',
     'OJO: no lo calientes ni lo CONGELES en casa. / Y nunca lo RESTABLEZCAS de fábrica: / eso borra la LLAVE / para siempre', 0.45),
    ('Si solo se rompió la pantalla y el celular prende, en Android puedes conectarle un mouse con un adaptador O T G. Y si tiene microSD, esa la lees en otro aparato.',
     'Si solo se rompió la PANTALLA y prende, / en Android conéctale un MOUSE / con un adaptador OTG. / Y la MICROSD la lees en otro aparato', 0.45),
    ('[warmly] Lo prometido: lo más fácil es activar hoy la copia en la nube. Así, si se estrella, tus fotos ya están a salvo. Gracias, César, por la pregunta.',
     'Lo PROMETIDO: activa HOY / la copia en la NUBE. / Si se estrella, tus fotos ya están a salvo. / Gracias, @CésarSánchezBautista', 0.5),
    ('[excited] ¡Dale me gusta, suscríbete y sígueme! [mischievously] Reto: si borras de fábrica un celular cifrado, ¿se pueden recuperar las fotos con chip of? Respóndeme en los comentarios. [happy] ¡Nos vemos!',
     '¡Dale me gusta, suscríbete y sígueme! / RETO: si lo borras de fábrica, / ¿se recuperan las fotos con CHIP-OFF? / ¡Nos vemos!', 2.4),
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
