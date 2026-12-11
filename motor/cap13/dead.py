# Dibujos del capítulo 13: la teoría del internet muerto.
# Celular con comentarios, caritas humano/robot, mapa de internet, lápida, titiritero, foro viejo,
# revista, medidor de tráfico, pila de artículos, cuadro de camarones, tuit, bot buscador, tarjetas.
import math
import random
from PIL import Image, ImageDraw
import scene as S
import diagrams as D

L = D.L
_c = {}


def cached(key, fn):
    if key not in _c:
        _c[key] = fn()
    return _c[key]


# ---------------- caritas ----------------
def robot_face(size=64, eye=(80, 230, 255)):
    def mk():
        l = L(size, size)
        s = size / 10
        l.circle((size / 2, size / 2), size / 2 - 1, fill=(56, 62, 76, 255))
        l.line([(5 * s, 1.2 * s), (5 * s, 2.4 * s)], (200, 205, 215, 255), max(2, int(s * 0.5)))
        l.circle((5 * s, 1.1 * s), 0.6 * s, fill=(255, 80, 80, 255))
        l.rrect([2.3 * s, 2.6 * s, 7.7 * s, 7.6 * s], 1.0 * s, fill=(170, 178, 192, 255), outline=(90, 96, 110, 255), width=max(1, s * 0.3))
        l.rect([3.1 * s, 3.8 * s, 4.4 * s, 5.0 * s], fill=eye + (255,))
        l.rect([5.6 * s, 3.8 * s, 6.9 * s, 5.0 * s], fill=eye + (255,))
        for k in range(4):
            l.rect([3.2 * s + k * 0.95 * s, 6.0 * s, 3.8 * s + k * 0.95 * s, 6.8 * s], fill=(60, 66, 80, 255))
        return l.done()
    return cached(('robot', size, eye), mk)


def human_face(size=64, col=(70, 120, 200)):
    def mk():
        l = L(size, size)
        s = size / 8
        l.circle((size / 2, size / 2), size / 2 - 1, fill=(222, 190, 140, 255))
        l.rect([2.5 * s, 1.8 * s, 5.5 * s, 4.6 * s], fill=(120, 80, 50, 255))
        l.rect([3 * s, 2.8 * s, 5 * s, 4.4 * s], fill=(240, 200, 160, 255))
        l.rect([3.3 * s, 3.2 * s, 3.7 * s, 3.6 * s], fill=(40, 40, 60, 255))
        l.rect([4.3 * s, 3.2 * s, 4.7 * s, 3.6 * s], fill=(40, 40, 60, 255))
        l.rect([2.2 * s, 4.8 * s, 5.8 * s, 7.6 * s], fill=col + (255,))
        return l.done()
    return cached(('human', size, col), mk)


def unknown_face(size=64):
    def mk():
        l = L(size, size)
        l.circle((size / 2, size / 2), size / 2 - 1, fill=(120, 126, 140, 255))
        l.text((size / 2, size / 2 + 1), '?', int(size * 0.62), fill=(255, 255, 255))
        return l.done()
    return cached(('unk', size), mk)


def flip_face(f, size=64, human_col=(70, 120, 200)):
    """f = 0 humano, 1 robot; en medio se voltea como una moneda"""
    im = human_face(size, human_col) if f < 0.5 else robot_face(size)
    k = abs(math.cos(math.pi * S.clamp(f)))
    return im, max(0.04, k)


def flame(size=26):
    def mk():
        l = L(size, size)
        s = size
        l.poly([(s * 0.5, 0), (s * 0.85, s * 0.45), (s * 0.78, s * 0.85), (s * 0.5, s), (s * 0.22, s * 0.85), (s * 0.15, s * 0.5), (s * 0.32, s * 0.3)],
               fill=(255, 120, 30, 255))
        l.poly([(s * 0.5, s * 0.35), (s * 0.68, s * 0.65), (s * 0.6, s * 0.92), (s * 0.4, s * 0.92), (s * 0.32, s * 0.68)], fill=(255, 220, 80, 255))
        return l.done()
    return cached(('flame', size), mk)


# ---------------- celular con comentarios ----------------
PH_W, PH_H = 420, 760
ROW_H = 104
NAMES = ['user84721', 'mario_v99', 'xx_luz_xx', 'juanp.2009', 'ana.sofia', 'gamer_k7', 'pipe_rx', 'lauri.m', 'el_brayan', 'dani_77',
         'santi.o', 'cami_lp', 'nico_444', 'vale.r', 'toño_mc', 'kevin.zz']


def phone_body():
    def mk():
        l = L(PH_W, PH_H)
        l.rrect([4, 4, PH_W - 4, PH_H - 4], 54, fill=(22, 24, 30, 255), outline=(120, 126, 140, 255), width=6)
        l.rrect([22, 70, PH_W - 22, PH_H - 40], 18, fill=(250, 250, 252, 255))
        l.rrect([PH_W / 2 - 50, 26, PH_W / 2 + 50, 44], 9, fill=(10, 10, 14, 255))
        return l.done()
    return cached('phone', mk)


def comment_row(i, f, w=PH_W - 60):
    """fila de comentario: carita (volteable), usuario y '¡Qué buen video!' con llama"""
    key = ('row', i % len(NAMES))
    if key not in _c:
        l = L(w, ROW_H)
        l.text((92, 32), '@' + NAMES[i % len(NAMES)], 20, fill=(110, 110, 120), anchor='lm')
        l.text((92, 66), '¡Qué buen video!', 27, fill=(20, 20, 26), anchor='lm')
        l.line([(14, ROW_H - 2), (w - 14, ROW_H - 2)], (226, 226, 232, 255), 2)
        im = l.done()
        tw = S.text_size('¡Qué buen video!', S.font(27))[0]
        im.alpha_composite(flame(28), (92 + tw + 8, 51))
        _c[key] = im
    base = _c[key].copy()
    face, k = flip_face(f, 66, [(70, 120, 200), (200, 80, 90), (60, 160, 90), (160, 90, 200)][i % 4])
    fw = max(1, int(66 * k))
    base.alpha_composite(face.resize((fw, 66)), (14 + (66 - fw) // 2, 18))
    return base


def phone_feed(scroll, flips, count, glow=0.0):
    """scroll en filas; flips(i) -> 0..1; count = número del contador"""
    ph = phone_body().copy()
    scr_x0, scr_y0, scr_x1, scr_y1 = 22, 70, PH_W - 22, PH_H - 40
    screen = Image.new('RGBA', (scr_x1 - scr_x0, scr_y1 - scr_y0), (250, 250, 252, 255))
    d = ImageDraw.Draw(screen)
    head_h = 64
    rows_y0 = head_h
    first = int(scroll)
    frac = scroll - first
    for j in range(-1, 8):
        i = first + j
        y = rows_y0 + (j - frac) * ROW_H
        if y > screen.size[1] or y + ROW_H < rows_y0 - ROW_H:
            continue
        r = comment_row(i, flips(i))
        screen.alpha_composite(r, (8, int(y))) if y >= 0 else S._paste(screen, r, 8, int(y))
    d.rectangle([0, 0, screen.size[0], head_h], fill=(245, 245, 248))
    d.text((20, head_h / 2), 'Comentarios', font=S.font(26), fill=(20, 20, 26), anchor='lm')
    d.text((screen.size[0] - 20, head_h / 2), f'{count:,}'.replace(',', '.'), font=S.font(26), fill=(230, 40, 60), anchor='rm')
    d.line([(0, head_h), (screen.size[0], head_h)], fill=(210, 210, 216), width=2)
    mask = Image.new('L', screen.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, screen.size[0] - 1, screen.size[1] - 1], 18, fill=255)
    ph.paste(screen, (scr_x0, scr_y0), mask)
    return ph


# ---------------- transistor (el que tira) ----------------
def transistor(h=120):
    def mk():
        l = L(90, h)
        l.rrect([10, 6, 80, 62], 10, fill=(30, 30, 34, 255))
        l.rect([10, 40, 80, 62], fill=(30, 30, 34, 255))
        l.text((45, 34), 'BC', 18, fill=(200, 200, 200))
        for x in (24, 45, 66):
            l.line([(x, 62), (x, h - 4)], (205, 210, 215, 255), 6)
        return l.done()
    return cached(('tr', h), mk)


# ---------------- balanza REAL / CUENTO ----------------
def balance(tilt=0.0, w=520):
    """tilt > 0 baja REAL (izquierda); tilt < 0 baja CUENTO"""
    l = L(w, 460)
    cx = w / 2
    l.poly([(cx - 70, 440), (cx + 70, 440), (cx + 30, 410), (cx - 30, 410)], fill=(140, 100, 50, 255))
    l.rect([cx - 9, 110, cx + 9, 412], fill=(176, 130, 66, 255))
    a = tilt * 0.28
    half = w / 2 - 70
    p1 = (cx - half * math.cos(a), 120 + half * math.sin(a))
    p2 = (cx + half * math.cos(a), 120 - half * math.sin(a))
    l.line([p1, p2], (210, 160, 80, 255), 12)
    l.circle((cx, 120), 18, fill=(240, 200, 90, 255), outline=(120, 80, 30, 255), width=4)
    for p, txt, col in ((p1, 'REAL', (60, 200, 110)), (p2, 'CUENTO', (230, 70, 70))):
        x, y = p
        l.line([(x, y), (x - 70, y + 120)], (200, 200, 200, 255), 3)
        l.line([(x, y), (x + 70, y + 120)], (200, 200, 200, 255), 3)
        l.poly([(x - 100, y + 120), (x + 100, y + 120), (x + 70, y + 150), (x - 70, y + 150)], fill=col + (255,), outline=(30, 30, 30, 255), width=4)
        l.text((x, y + 182), txt, 36, fill=(255, 255, 255), stroke=4, stroke_fill=(20, 20, 20), black=True)
    return l.done()


# ---------------- mapa del internet ----------------
ICONS = ['page', 'video', 'chat', 'photo']


def web_tile(kind, size=100):
    def mk():
        l = L(size, size)
        l.rrect([3, 3, size - 3, size - 3], 16, fill=(236, 240, 248, 255), outline=(150, 165, 190, 255), width=3)
        s = size
        if kind == 'page':
            for k in range(4):
                l.rect([s * 0.22, s * (0.28 + 0.13 * k), s * (0.78 - 0.1 * (k % 2)), s * (0.33 + 0.13 * k)], fill=(120, 140, 180, 255))
        elif kind == 'video':
            l.rrect([s * 0.18, s * 0.25, s * 0.82, s * 0.75], 8, fill=(220, 50, 50, 255))
            l.poly([(s * 0.43, s * 0.38), (s * 0.43, s * 0.62), (s * 0.63, s * 0.5)], fill=(255, 255, 255, 255))
        elif kind == 'chat':
            l.rrect([s * 0.18, s * 0.24, s * 0.82, s * 0.64], 12, fill=(70, 160, 240, 255))
            l.poly([(s * 0.3, s * 0.62), (s * 0.44, s * 0.62), (s * 0.28, s * 0.78)], fill=(70, 160, 240, 255))
        else:
            l.rrect([s * 0.18, s * 0.24, s * 0.82, s * 0.76], 8, fill=(120, 200, 240, 255))
            l.poly([(s * 0.2, s * 0.74), (s * 0.45, s * 0.45), (s * 0.62, s * 0.62), (s * 0.7, s * 0.52), (s * 0.8, s * 0.74)], fill=(70, 160, 90, 255))
            l.circle((s * 0.66, s * 0.36), s * 0.07, fill=(255, 230, 90, 255))
        return l.done()
    return cached(('tile', kind, size), mk)


def web_window(w=600, h=520, title='INTERNET'):
    def mk():
        l = L(w, h)
        l.rrect([4, 4, w - 4, h - 4], 22, fill=(28, 32, 44, 240), outline=(120, 150, 200, 255), width=5)
        l.rrect([4, 4, w - 4, 62], 22, fill=(52, 60, 82, 255))
        l.rect([4, 40, w - 4, 62], fill=(52, 60, 82, 255))
        for k, col in enumerate([(240, 90, 90), (240, 200, 70), (90, 210, 110)]):
            l.circle((34 + k * 30, 33), 10, fill=col + (255,))
        l.text((w / 2 + 40, 33), title, 28, fill=(230, 236, 250))
        return l.done()
    return cached(('win', w, h, title), mk)


# ---------------- lápida y titiritero ----------------
def tombstone(w=330):
    def mk():
        h = int(w * 1.2)
        l = L(w + 40, h + 30)
        l.rrect([20, 10, w + 20, h + 40], int(w * 0.45), fill=(130, 134, 142, 255), outline=(70, 72, 80, 255), width=6)
        # bloquecitos (estilo de piedra)
        r = random.Random(3)
        for k in range(26):
            x = r.uniform(40, w); y = r.uniform(60, h)
            c = r.choice([(118, 122, 130), (142, 146, 154), (110, 112, 120)])
            l.rect([x, y, x + 18, y + 18], fill=c + (255,))
        l.text((w / 2 + 20, h * 0.34), 'INTERNET', int(w * 0.15), fill=(40, 40, 46), black=True)
        l.text((w / 2 + 20, h * 0.54), '2016 – ?', int(w * 0.13), fill=(40, 40, 46), black=True)
        l.rect([10, h + 10, w + 30, h + 30], fill=(80, 140, 60, 255))
        for k in range(4):
            x = 40 + k * (w - 40) / 3
            l.circle((x, h + 6), 10, fill=[(240, 80, 120), (255, 220, 80), (150, 120, 240), (255, 255, 255)][k] + (255,))
        return l.done()
    return cached(('tomb', w), mk)


def puppeteer(w=420):
    def mk():
        h = int(w * 0.9)
        l = L(w, h)
        cx = w / 2
        l.rrect([cx - 150, h * 0.42, cx + 150, h], 60, fill=(20, 20, 26, 235))
        l.circle((cx, h * 0.3), 92, fill=(24, 24, 30, 240))
        l.rrect([cx - 78, h * 0.25, cx - 8, h * 0.33], 12, fill=(5, 5, 8, 255))
        l.rrect([cx + 8, h * 0.25, cx + 78, h * 0.33], 12, fill=(5, 5, 8, 255))
        l.line([(cx - 8, h * 0.28), (cx + 8, h * 0.28)], (5, 5, 8, 255), 5)
        l.rect([cx - 120, h * 0.06, cx + 120, h * 0.12], fill=(14, 14, 18, 255))
        l.rrect([cx - 70, -h * 0.05, cx + 70, h * 0.1], 14, fill=(14, 14, 18, 255))
        # cruz del titiritero
        l.line([(cx - 170, h * 0.5), (cx + 170, h * 0.5)], (150, 110, 60, 255), 12)
        l.line([(cx, h * 0.42), (cx, h * 0.62)], (150, 110, 60, 255), 12)
        return l.done()
    return cached(('pup', w), mk)


# ---------------- foro viejo + revista ----------------
def forum_screen(t, w=560, h=380):
    l = L(w, h)
    l.rrect([4, 4, w - 4, h - 4], 26, fill=(50, 52, 56, 255), outline=(150, 150, 150, 255), width=6)
    l.rrect([30, 30, w - 30, h - 70], 18, fill=(8, 22, 12, 255))
    l.rect([w / 2 - 40, h - 64, w / 2 + 40, h - 30], fill=(80, 80, 84, 255))
    im = l.done()
    d = ImageDraw.Draw(im)
    lines = ['FORO · 5 ENE 2021', '> Dead Internet Theory:', '> Most of the Internet', '> is Fake', '']
    shown = int(t * 30)
    y = 56; cnt = 0
    for k, ln in enumerate(lines):
        n = max(0, min(len(ln), shown - cnt))
        d.text((52, y), ln[:n], font=S.font(26 if k == 0 else 30), fill=(120, 255, 150) if k else (90, 200, 120))
        cnt += len(ln)
        y += 52
    if int(t * 3) % 2 == 0:
        d.rectangle([52, y - 8, 70, y + 18], fill=(120, 255, 150))
    # rayas de CRT
    for yy in range(34, h - 70, 6):
        d.line([(30, yy), (w - 30, yy)], fill=(0, 0, 0, 50))
    return im


def magazine(w=300):
    def mk():
        h = int(w * 1.3)
        l = L(w, h)
        l.rect([6, 6, w - 6, h - 6], fill=(246, 244, 238, 255), outline=(40, 40, 40, 255), width=4)
        l.text((w / 2, 52), 'THE ATLANTIC', int(w * 0.1), fill=(20, 20, 20), black=True)
        l.line([(24, 88), (w - 24, 88)], (20, 20, 20, 255), 3)
        l.rect([30, 110, w - 30, h - 120], fill=(30, 34, 44, 255))
        # circulito de "internet" apagado
        l.circle((w / 2, h * 0.45), w * 0.22, outline=(120, 220, 255, 255), width=6)
        l.line([(w * 0.28, h * 0.45), (w * 0.72, h * 0.45)], (120, 220, 255, 255), 4)
        l.line([(w / 2, h * 0.45 - w * 0.22), (w / 2, h * 0.45 + w * 0.22)], (120, 220, 255, 255), 4)
        l.text((w / 2, h - 80), 'INTERNET', int(w * 0.1), fill=(20, 20, 20), black=True)
        l.text((w / 2, h - 40), '"DIED"? · 2021', int(w * 0.075), fill=(180, 40, 40))
        return l.done()
    return cached(('mag', w), mk)


def like_icon(size=60):
    def mk():
        l = L(size, size)
        l.circle((size / 2, size / 2), size / 2 - 2, fill=(40, 120, 255, 255))
        s = size / 60
        l.rrect([18 * s, 28 * s, 42 * s, 46 * s], 4 * s, fill=(255, 255, 255, 255))
        l.rrect([26 * s, 12 * s, 36 * s, 30 * s], 4 * s, fill=(255, 255, 255, 255))
        return l.done()
    return cached(('like', size), mk)


# ---------------- medidor de tráfico ----------------
def gauge(val, w=560):
    """val en % de bots (0..100); aguja"""
    h = int(w * 0.68)
    l = L(w, h)
    cx, cy = w / 2, h * 0.78
    R = w * 0.42
    l.rrect([4, 4, w - 4, h - 4], 28, fill=(24, 28, 38, 235), outline=(120, 140, 180, 255), width=5)
    n = 60
    for k in range(n):
        a0 = math.pi * (1 - k / n); a1 = math.pi * (1 - (k + 1) / n)
        col = (70, 150, 240) if k < n * 0.49 else (230, 70, 70)
        pts = [(cx + R * math.cos(a0), cy - R * math.sin(a0)), (cx + R * math.cos(a1), cy - R * math.sin(a1)),
               (cx + R * 0.72 * math.cos(a1), cy - R * 0.72 * math.sin(a1)), (cx + R * 0.72 * math.cos(a0), cy - R * 0.72 * math.sin(a0))]
        l.poly(pts, fill=col + (255,))
    # marca de la mitad
    l.line([(cx, cy - R * 1.04), (cx, cy - R * 0.66)], (255, 255, 255, 255), 5)
    a = math.pi * (1 - val / 100)
    tip = (cx + R * 0.95 * math.cos(a), cy - R * 0.95 * math.sin(a))
    l.line([(cx, cy), tip], (255, 230, 90, 255), 11)
    l.circle((cx, cy), 22, fill=(255, 230, 90, 255), outline=(60, 40, 10, 255), width=4)
    l.text((cx - R * 0.62, cy + 34), 'PERSONAS', 26, fill=(150, 200, 255))
    l.text((cx + R * 0.62, cy + 34), 'BOTS', 26, fill=(255, 150, 150))
    return l.done()


# ---------------- artículos ----------------
def article(ai=0.0, w=150):
    def mk(kind):
        h = int(w * 1.25)
        l = L(w, h)
        bg = (240, 242, 248) if kind == 0 else (190, 215, 255)
        l.rrect([3, 3, w - 3, h - 3], 10, fill=bg + (255,), outline=(120, 130, 150, 255), width=3)
        for k in range(6):
            l.rect([16, 22 + k * 26, w - 16 - (30 if k % 3 == 2 else 0), 32 + k * 26], fill=(120, 130, 150, 255) if kind == 0 else (60, 110, 210, 255))
        if kind == 1:
            l.rrect([w - 58, h - 46, w - 12, h - 12], 8, fill=(40, 90, 220, 255))
            l.text((w - 35, h - 29), 'IA', 20, fill=(255, 255, 255))
        return l.done()
    a = cached(('art0', w), lambda: mk(0))
    if ai <= 0:
        return a
    b = cached(('art1', w), lambda: mk(1))
    if ai >= 1:
        return b
    return Image.blend(a, b, ai)


def sparkle(size=40):
    def mk():
        l = L(size, size)
        c = size / 2
        l.poly([(c, 0), (c + size * 0.12, c - size * 0.12), (size, c), (c + size * 0.12, c + size * 0.12), (c, size),
                (c - size * 0.12, c + size * 0.12), (0, c), (c - size * 0.12, c - size * 0.12)], fill=(200, 230, 255, 255))
        return l.done()
    return cached(('sp', size), mk)


# ---------------- cuadro de "Jesús de camarones" (caricatura propia) ----------------
def _shrimp(l, x, y, r, ang, col=(255, 140, 90)):
    for k in range(7):
        a = ang + k * 0.38
        rr = r * (1 - k * 0.09)
        px, py = x + r * 1.1 * math.cos(a), y + r * 1.1 * math.sin(a)
        l.circle((px, py), rr * 0.42, fill=col + (255,), outline=(200, 80, 50, 255), width=2)
    l.circle((x + r * 1.1 * math.cos(ang), y + r * 1.1 * math.sin(ang)), r * 0.14, fill=(30, 20, 20, 255))


def shrimp_painting(w=420):
    def mk():
        h = int(w * 1.2)
        l = L(w, h)
        l.rect([0, 0, w, h], fill=(150, 104, 40, 255))
        l.rect([18, 18, w - 18, h - 18], fill=(190, 140, 60, 255))
        l.rect([34, 34, w - 34, h - 34], fill=(120, 190, 230, 255))
        l.rect([34, h * 0.62, w - 34, h - 34], fill=(80, 150, 200, 255))
        cx = w / 2
        l.circle((cx, h * 0.3), w * 0.16, outline=(255, 230, 110, 255), width=10)   # halo
        r = random.Random(5)
        # cabeza
        for k in range(8):
            a = k * 2 * math.pi / 8
            _shrimp(l, cx + 30 * math.cos(a), h * 0.32 + 30 * math.sin(a), 18, a + 1.2)
        # cuerpo (túnica de camarones)
        for k in range(26):
            yy = h * 0.45 + r.uniform(0, h * 0.4)
            spread = (yy - h * 0.42) * 0.55 + 30
            _shrimp(l, cx + r.uniform(-spread, spread), yy, r.uniform(14, 20), r.uniform(0, 6.28))
        # brazos abiertos
        for s in (-1, 1):
            for k in range(4):
                _shrimp(l, cx + s * (70 + k * 32), h * 0.5 - k * 6, 15, 0.5 if s > 0 else 2.6)
        l.text((w - 70, h - 60), 'IA', 30, fill=(255, 255, 255), stroke=3, stroke_fill=(30, 30, 30), black=True)
        return l.done()
    return cached(('shrimp', w), mk)


def amen_bubble(face_kind='unk', size=1.0):
    key = ('amen', face_kind, round(size, 2))
    def mk():
        w, h = int(220 * size), int(70 * size)
        l = L(w, h)
        l.rrect([2, 2, w - 2, h - 2], int(30 * size), fill=(255, 255, 255, 245), outline=(180, 180, 190, 255), width=3)
        l.text((w * 0.62, h / 2), 'Amén 🙏'.replace(' 🙏', ''), int(30 * size), fill=(20, 20, 30))
        im = l.done()
        f = unknown_face(int(50 * size))
        im.alpha_composite(f, (int(12 * size), int(10 * size)))
        return im
    return cached(key, mk)


# ---------------- tuit ----------------
def tweet_card(w=600):
    def mk():
        h = 300
        l = L(w, h)
        l.rrect([3, 3, w - 3, h - 3], 26, fill=(255, 255, 255, 250), outline=(200, 205, 215, 255), width=3)
        l.circle((60, 62), 34, fill=(30, 30, 34, 255))
        l.circle((60, 62), 18, outline=(255, 255, 255, 255), width=4)
        l.text((112, 46), 'el jefe de ChatGPT', 28, fill=(20, 20, 26), anchor='lm', black=True)
        l.text((112, 80), 'en X · sep. 2025 (traducido)', 22, fill=(110, 115, 125), anchor='lm')
        l.text((w - 50, 56), 'X', 40, fill=(20, 20, 26), black=True)
        txt = ['"Nunca me tomé muy en serio la', 'teoría del internet muerto, pero', 'parece que hay muchísimas', 'cuentas manejadas por IA"']
        for k, ln in enumerate(txt):
            l.text((32, 132 + k * 40), ln, 27, fill=(20, 20, 26), anchor='lm')
        return l.done()
    return cached(('tweet', w), mk)


# ---------------- bot buscador ----------------
def spider_bot(t, size=300):
    l = L(size, size)
    cx, cy = size / 2, size * 0.48
    for s in (-1, 1):
        for k in range(3):
            ph = math.sin(t * 9 + k * 1.3 + (0 if s > 0 else 1.6)) * 0.25
            a = (0.5 + k * 0.45 + ph) * s
            kx = cx + s * 70 + math.sin(a) * 10
            l.line([(cx + s * 40, cy + 10 + k * 14), (cx + s * 100, cy - 30 + k * 24 + ph * 30), (cx + s * 130, cy + 80 + k * 18)], (150, 160, 175, 255), 9)
    l.circle((cx, cy), 72, fill=(90, 98, 115, 255), outline=(40, 44, 54, 255), width=6)
    l.rrect([cx - 48, cy - 30, cx + 48, cy + 20], 14, fill=(30, 34, 44, 255))
    l.circle((cx - 22, cy - 6), 12, fill=(80, 230, 255, 255))
    l.circle((cx + 22, cy - 6), 12, fill=(80, 230, 255, 255))
    l.line([(cx, cy - 72), (cx, cy - 102)], (200, 205, 215, 255), 6)
    l.circle((cx, cy - 106), 9, fill=(90, 230, 120, 255))
    return l.done()


def magnifier_icon(size=130):
    def mk():
        l = L(size, size)
        r = size * 0.32
        l.circle((size * 0.4, size * 0.4), r, fill=(200, 230, 255, 90), outline=(240, 200, 90, 255), width=10)
        l.line([(size * 0.62, size * 0.62), (size * 0.92, size * 0.92)], (140, 90, 40, 255), 18)
        return l.done()
    return cached(('mag_icon', size), mk)


def secret_folder(w=360):
    def mk():
        h = int(w * 0.75)
        l = L(w, h)
        l.rrect([4, 30, w - 4, h - 4], 16, fill=(210, 170, 90, 255), outline=(120, 90, 40, 255), width=5)
        l.rrect([4, 8, w * 0.4, 50], 12, fill=(210, 170, 90, 255), outline=(120, 90, 40, 255), width=5)
        l.text((w / 2, h * 0.48), 'PLAN SECRETO', int(w * 0.1), fill=(90, 50, 20), black=True)
        l.text((w / 2, h * 0.7), 'ULTRA CONFIDENCIAL', int(w * 0.055), fill=(150, 60, 40))
        return l.done()
    return cached(('folder', w), mk)


# ---------------- remate ----------------
def check_card(txt, ok, w=520):
    key = ('chk', txt, ok, w)
    def mk():
        h = 104
        l = L(w, h)
        col = (60, 200, 110) if ok is True else (230, 70, 70) if ok is False else (240, 190, 60)
        l.rrect([4, 4, w - 4, h - 4], 24, fill=(24, 28, 38, 240), outline=col + (255,), width=6)
        l.circle((60, h / 2), 32, fill=col + (255,))
        mark = '✓' if ok is True else '✗' if ok is False else '?'
        l.text((60, h / 2 + 2), mark, 40, fill=(255, 255, 255))
        l.text((112, h / 2), txt, 33, fill=(255, 255, 255), anchor='lm', black=True)
        return l.done()
    return cached(key, mk)


def comment_box(t, typed='', w=480):
    h = 300
    l = L(w, h)
    l.rrect([4, 4, w - 4, h - 4], 26, fill=(255, 255, 255, 250), outline=(200, 205, 215, 255), width=4)
    l.text((w / 2, 46), 'Añade un comentario...', 28, fill=(120, 124, 134))
    l.rrect([30, 84, w - 30, 176], 16, fill=(240, 242, 248, 255), outline=(170, 180, 200, 255), width=3)
    l.text((w / 2, 226), 'ESCRIBE ALGO QUE', 30, fill=(20, 20, 26), black=True)
    l.text((w / 2, 266), 'UN BOT NUNCA DIRÍA', 30, fill=(230, 50, 60), black=True)
    im = l.done()
    d = ImageDraw.Draw(im)
    if int(t * 2.5) % 2 == 0:
        d.rectangle([50, 106, 56, 154], fill=(40, 90, 230))
    im.alpha_composite(human_face(60), (w - 100, 100))
    return im
