# Dibujos del capítulo 14: la tarjeta madre (torre, placa, ciudad, sánduche de capas, reguladores,
# chipset agente de tránsito, pila CR2032, chip de la BIOS, pitido y reto).
import math
import numpy as np
from PIL import Image, ImageDraw
import scene as S
import diagrams as D
from diagrams import L

_cache = {}
def cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]

PCB = (24, 112, 64)
PCB_D = (14, 70, 40)
PCB_L = (40, 150, 90)
TRACE = (214, 170, 80)
SILK = (235, 240, 235)
CHIP = (32, 34, 40)
CHIP_L = (70, 74, 84)
GOLD = (242, 201, 76)
SLOT = (40, 44, 52)


def _chip(l, box, label=None, pins=True, size=18):
    x0, y0, x1, y1 = box
    if pins:
        n = max(3, int((x1 - x0) / 16))
        for k in range(n):
            px = x0 + 8 + k * (x1 - x0 - 16) / (n - 1)
            l.rect([px - 3, y0 - 8, px + 3, y0], fill=(200, 200, 205, 255))
            l.rect([px - 3, y1, px + 3, y1 + 8], fill=(200, 200, 205, 255))
    l.rrect(box, 6, fill=CHIP + (255,), outline=CHIP_L + (255,), width=3)
    if label:
        l.text(((x0 + x1) / 2, (y0 + y1) / 2), label, size, fill=(210, 214, 222))


def board(w=560, h=640, glow=0.0, parts=True):
    """tarjeta madre vista de frente (sin animación)"""
    key = ('board', w, h, round(glow, 2), parts)
    def mk():
        l = L(w, h)
        l.rrect([6, 6, w - 6, h - 6], 18, fill=PCB + (255,), outline=PCB_D + (255,), width=6)
        # huecos de tornillo
        for (x, y) in ((30, 30), (w - 30, 30), (30, h - 30), (w - 30, h - 30), (w / 2, h / 2 + 40)):
            l.circle((x, y), 10, fill=(190, 190, 195, 255)); l.circle((x, y), 5, fill=PCB_D + (255,))
        # pistas
        sx = w / 560; sy = h / 640
        tr = [
            [(150, 180), (150, 300), (260, 300)], [(170, 180), (170, 280), (260, 280)],
            [(330, 210), (420, 210), (420, 120)], [(330, 230), (440, 230), (440, 120)],
            [(330, 250), (460, 250), (460, 120)], [(260, 360), (260, 470), (330, 470)],
            [(240, 360), (240, 490), (330, 490)], [(380, 470), (470, 470), (470, 560)],
            [(110, 400), (200, 400), (200, 520)], [(90, 420), (180, 420), (180, 540)],
        ]
        for pts in tr:
            l.line([(x * sx, y * sy) for x, y in pts], TRACE + (230,), 4)
        if parts:
            # zócalo del procesador
            cx, cy = 260 * sx, 230 * sy
            l.rrect([cx - 80, cy - 80, cx + 80, cy + 80], 8, fill=(210, 210, 215, 255), outline=(150, 150, 155, 255), width=4)
            l.rrect([cx - 62, cy - 62, cx + 62, cy + 62], 8, fill=(185, 170, 120, 255))
            l.text((cx, cy), 'CPU', 30, fill=(70, 60, 30), black=True)
            # reguladores (bobinas + condensadores) alrededor
            for k in range(5):
                bx = cx - 90 + k * 40
                l.rrect([bx - 15, cy - 128, bx + 15, cy - 98], 4, fill=(70, 72, 80, 255), outline=(30, 30, 34, 255), width=2)
            for k in range(4):
                bx = cx - 70 + k * 46
                l.circle((bx, cy - 150), 12, fill=(60, 60, 200, 255), outline=(20, 20, 60, 255), width=2)
            # RAM
            for k in range(4):
                rx = 420 * sx + k * 26
                l.rect([rx - 7, 140 * sy, rx + 7, 400 * sy], fill=SLOT + (255,), outline=(90, 90, 100, 255), width=2)
            # chipset con disipador
            chx, chy = 330 * sx, 500 * sy
            l.rrect([chx - 46, chy - 46, chx + 46, chy + 46], 8, fill=(80, 84, 94, 255), outline=(40, 40, 46, 255), width=3)
            for k in range(5):
                l.line([(chx - 36, chy - 30 + k * 15), (chx + 36, chy - 30 + k * 15)], (120, 124, 134, 255), 4)
            # ranura PCIe
            l.rect([60 * sx, 600 * sy - 40, 420 * sx, 600 * sy - 26], fill=SLOT + (255,), outline=(90, 90, 100, 255), width=2)
            # pila
            l.circle((110 * sx, 470 * sy), 26, fill=(205, 208, 214, 255), outline=(130, 132, 140, 255), width=3)
            l.text((110 * sx, 470 * sy), '+', 22, fill=(90, 90, 100))
            # chip de la BIOS
            _chip(l, [440 * sx, 560 * sy - 40, 500 * sx, 560 * sy - 10], pins=True)
            # conectores traseros
            l.rect([10, 100 * sy, 40, 320 * sy], fill=(170, 172, 180, 255), outline=(100, 100, 110, 255), width=2)
            # condensadores sueltos
            for (x, y) in ((70, 250), (70, 290), (520, 470), (520, 430)):
                l.circle((x * sx, y * sy), 11, fill=(40, 40, 46, 255), outline=(140, 140, 150, 255), width=2)
        im = l.done()
        if glow > 0:
            g = Image.new('RGBA', im.size, (0, 0, 0, 0))
            S.glow_fast(g, w * 0.46, h * 0.36, 160, (120, 200, 255), glow)
            im.alpha_composite(g)
        return im
    return cached(key, mk)


def tower(t, on=0.0, w=380, h=620):
    """torre de PC con ventana lateral: la placa adentro; on 0..1 prende LEDs y ventiladores"""
    l = L(w, h)
    l.rrect([6, 6, w - 6, h - 6], 20, fill=(28, 30, 36, 255), outline=(80, 84, 96, 255), width=6)
    l.rrect([24, 24, w - 24, h - 110], 14, fill=(14, 16, 22, 255), outline=(110, 120, 140, 255), width=4)
    # botón de encendido arriba
    l.circle((w - 60, h - 60), 26, fill=(50, 52, 60, 255), outline=(140, 140, 150, 255), width=4)
    col = (60, 200, 255) if on > 0.5 else (70, 70, 80)
    l.circle((w - 60, h - 60), 12, outline=col + (255,), width=4)
    l.rect([w - 63, h - 78, w - 57, h - 60], fill=col + (255,))
    # rejilla
    for k in range(6):
        l.rrect([30, h - 92 + k * 12, w - 120, h - 86 + k * 12], 3, fill=(45, 48, 56, 255))
    im = l.done()
    # placa adentro
    b = board(int((w - 60) * 0.95), int((h - 150) * 0.95))
    a = np.array(b, np.float32); a[..., :3] *= 0.35 + 0.65 * on
    im.alpha_composite(Image.fromarray(a.astype(np.uint8)), (32, 32))
    d = ImageDraw.Draw(im, 'RGBA')
    # ventiladores
    for (fx, fy) in ((w * 0.27, h * 0.75), (w * 0.73, h * 0.75)):
        r = 46
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(20, 22, 28, 220), outline=(120, 220, 255, int(60 + 180 * on)), width=4)
        ang = t * 30 * on
        for k in range(5):
            a0 = ang + k * 2 * math.pi / 5
            p = [(fx, fy), (fx + r * 0.85 * math.cos(a0), fy + r * 0.85 * math.sin(a0)), (fx + r * 0.85 * math.cos(a0 + 0.7), fy + r * 0.85 * math.sin(a0 + 0.7))]
            d.polygon(p, fill=(90, 96, 110, 220))
    if on > 0:
        # luces RGB que recorren la placa
        for k in range(10):
            u = (t * 0.6 + k / 10) % 1.0
            hue = (u + t * 0.2) % 1.0
            c = tuple(int(255 * (0.5 + 0.5 * math.sin(2 * math.pi * (hue + o)))) for o in (0, 1 / 3, 2 / 3))
            x = 40 + u * (w - 80)
            d.ellipse([x - 6, 28, x + 6, 40], fill=c + (int(220 * on),))
            d.ellipse([x - 6, h - 126, x + 6, h - 114], fill=c + (int(220 * on),))
    return im


# ---------------- la ciudad (frase 2 y 3) ----------------
def building(kind, size=200):
    key = ('bld', kind, size)
    def mk():
        s = size
        l = L(s, s + 40)
        if kind == 'cpu':
            # alcaldía con chip en el frente y corona
            l.rect([s * 0.15, s * 0.35, s * 0.85, s * 0.95], fill=(230, 222, 200, 255), outline=(90, 80, 60, 255), width=4)
            l.poly([(s * 0.08, s * 0.38), (s * 0.5, s * 0.12), (s * 0.92, s * 0.38)], fill=(200, 70, 60, 255), outline=(90, 30, 20, 255), width=4)
            for k in range(4):
                x = s * 0.24 + k * s * 0.17
                l.rect([x, s * 0.5, x + s * 0.08, s * 0.9], fill=(200, 192, 170, 255))
            _chip(l, [s * 0.35, s * 0.52, s * 0.65, s * 0.72], 'CPU', pins=False, size=int(s * 0.08))
            l.poly([(s * 0.38, s * 0.1), (s * 0.42, 0.0 + 4), (s * 0.5, s * 0.07), (s * 0.58, 4), (s * 0.62, s * 0.1)], fill=(250, 210, 60, 255), outline=(120, 90, 10, 255), width=3)
        elif kind == 'ram':
            # escritorio con papeles
            l.rect([s * 0.08, s * 0.55, s * 0.92, s * 0.64], fill=(170, 110, 60, 255), outline=(80, 50, 20, 255), width=4)
            l.rect([s * 0.14, s * 0.64, s * 0.22, s * 0.95], fill=(140, 90, 50, 255))
            l.rect([s * 0.78, s * 0.64, s * 0.86, s * 0.95], fill=(140, 90, 50, 255))
            for k, (x, y, a) in enumerate(((0.2, 0.36, -0.1), (0.42, 0.33, 0.06), (0.62, 0.38, -0.04))):
                l.rect([s * x, s * y, s * (x + 0.18), s * (y + 0.2)], fill=(250, 250, 250, 255), outline=(150, 150, 160, 255), width=2)
                for j in range(3):
                    l.line([(s * (x + 0.03), s * (y + 0.05 + j * 0.05)), (s * (x + 0.15), s * (y + 0.05 + j * 0.05))], (120, 130, 150, 255), 2)
            # módulo de RAM sobre el escritorio
            l.rect([s * 0.2, s * 0.2, s * 0.8, s * 0.3], fill=(30, 120, 70, 255), outline=(10, 60, 30, 255), width=3)
            for k in range(6):
                x = s * 0.24 + k * s * 0.09
                l.rect([x, s * 0.215, x + s * 0.06, s * 0.285], fill=CHIP + (255,))
        else:
            # bodega con cajas
            l.rect([s * 0.08, s * 0.38, s * 0.92, s * 0.95], fill=(150, 160, 175, 255), outline=(60, 66, 80, 255), width=4)
            l.poly([(s * 0.04, s * 0.42), (s * 0.5, s * 0.16), (s * 0.96, s * 0.42)], fill=(110, 120, 140, 255), outline=(50, 56, 70, 255), width=4)
            l.rect([s * 0.3, s * 0.55, s * 0.7, s * 0.95], fill=(70, 76, 90, 255))
            for (x, y) in ((0.33, 0.78), (0.5, 0.78), (0.42, 0.62)):
                l.rect([s * x, s * y, s * (x + 0.15), s * (y + 0.15)], fill=(200, 150, 90, 255), outline=(110, 70, 30, 255), width=2)
        return l.done()
    return cached(key, mk)


def road(cv, p0, p1, k, alpha=1.0):
    """calle que crece de p0 a p1 (k 0..1) con rayas amarillas"""
    if k <= 0:
        return
    x = p0[0] + (p1[0] - p0[0]) * k; y = p0[1] + (p1[1] - p0[1]) * k
    l = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    d.line([p0, (x, y)], fill=(70, 74, 82, int(255 * alpha)), width=34)
    L_ = math.hypot(x - p0[0], y - p0[1])
    n = int(L_ / 40)
    for j in range(n):
        u0 = (j * 40 + 8) / max(1, L_); u1 = (j * 40 + 26) / max(1, L_)
        d.line([(p0[0] + (x - p0[0]) * u0, p0[1] + (y - p0[1]) * u0), (p0[0] + (x - p0[0]) * u1, p0[1] + (y - p0[1]) * u1)], fill=(250, 210, 60, int(255 * alpha)), width=5)
    cv.alpha_composite(l)


# ---------------- el sánduche de capas (frase 4) ----------------
def sandwich(k, w=560):
    """corte de la placa: capas de fibra de vidrio (verde) y cobre que bajan y se apilan; k 0..1"""
    layers = [('cobre', (217, 142, 58)), ('fibra', (60, 150, 90)), ('cobre', (217, 142, 58)), ('fibra', (60, 150, 90)),
              ('cobre', (217, 142, 58)), ('fibra', (60, 150, 90)), ('cobre', (217, 142, 58))]
    h = 420
    l = L(w, h)
    n = len(layers)
    for i, (name, col) in enumerate(layers):
        kk = S.clamp(k * n - (n - 1 - i))
        th = 34 if name == 'fibra' else 16
        ybase = 330 - sum(34 if nm == 'fibra' else 16 for nm, _ in layers[i + 1:])
        y1 = ybase; y0 = y1 - th
        dy = -260 * (1 - S.ease_out(kk))
        if kk <= 0:
            continue
        a = int(255 * min(1, kk * 3))
        l.rrect([40, y0 + dy, w - 40, y1 + dy], 6, fill=col + (a,), outline=(20, 30, 20, a), width=2)
        if name == 'cobre':
            for j in range(9):
                x = 60 + j * 52
                l.rect([x, y0 + dy + 4, x + 26, y1 + dy - 4], fill=(255, 190, 110, a))
    im = l.done()
    return im


def traces_view(t, w=560, h=420):
    """placa de cerca: pistas con datos (cuadritos) que corren; un pelo al lado para comparar"""
    l = L(w, h)
    l.rrect([6, 6, w - 6, h - 6], 16, fill=PCB + (255,), outline=PCB_D + (255,), width=5)
    paths = [[(30, 80 + k * 34), (220, 80 + k * 34), (260, 120 + k * 34), (530, 120 + k * 34)] for k in range(6)]
    for pts in paths:
        l.line(pts, TRACE + (255,), 6)
    im = l.done()
    d = ImageDraw.Draw(im, 'RGBA')
    for j, pts in enumerate(paths):
        for k in range(2):
            p = D.along(pts, (t * 0.45 + k * 0.5 + j * 0.13) % 1.0)
            d.rectangle([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=D.CURR + (255,))
    return im


def hair_compare(w=520):
    key = ('hair', w)
    def mk():
        h = 150
        l = L(w, h)
        l.rrect([4, 4, w - 4, h - 4], 18, fill=(20, 24, 32, 235), outline=(200, 210, 230, 255), width=3)
        l.text((90, 48), 'PELO', 26, fill=(230, 200, 160), black=True)
        l.line([(160, 48), (w - 30, 52)], (120, 80, 40, 255), 18)
        l.text((90, 108), 'PISTA', 26, fill=(255, 210, 120), black=True)
        l.line([(160, 108), (w - 30, 108)], TRACE + (255,), 9)
        return l.done()
    return cached(key, mk)


# ---------------- 12 V → 1 V (frases 5 y 6) ----------------
def psu(w=230):
    key = ('psu', w)
    def mk():
        h = int(w * 0.75)
        l = L(w, h)
        l.rrect([6, 6, w - 6, h - 6], 12, fill=(40, 42, 50, 255), outline=(120, 124, 140, 255), width=5)
        l.circle((w * 0.5, h * 0.42), h * 0.28, fill=(25, 27, 32, 255), outline=(100, 104, 120, 255), width=3)
        for k in range(6):
            a = k * math.pi / 3
            l.line([(w * 0.5, h * 0.42), (w * 0.5 + h * 0.25 * math.cos(a), h * 0.42 + h * 0.25 * math.sin(a))], (90, 94, 110, 255), 3)
        l.text((w * 0.5, h * 0.86), 'FUENTE', 22, fill=(230, 230, 236), black=True)
        return l.done()
    return cached(key, mk)


def cpu_face(mood='feliz', size=200):
    """procesador con carita (pensando / asustado / feliz)"""
    key = ('cpu', mood, size)
    def mk():
        s = size
        l = L(s, s)
        for k in range(7):
            p = s * 0.18 + k * s * 0.107
            for (a, b) in (((p - 3, 4), (p + 3, s * 0.16)), ((p - 3, s * 0.84), (p + 3, s - 4))):
                l.rect([a[0], a[1], b[0], b[1]], fill=(210, 210, 215, 255))
            l.rect([4, p - 3, s * 0.16, p + 3], fill=(210, 210, 215, 255))
            l.rect([s * 0.84, p - 3, s - 4, p + 3], fill=(210, 210, 215, 255))
        l.rrect([s * 0.15, s * 0.15, s * 0.85, s * 0.85], 12, fill=(200, 186, 130, 255), outline=(110, 96, 50, 255), width=5)
        ey = s * 0.44
        if mood == 'asustado':
            l.circle((s * 0.38, ey), s * 0.07, fill=(255, 255, 255, 255), outline=(40, 30, 10, 255), width=3)
            l.circle((s * 0.62, ey), s * 0.07, fill=(255, 255, 255, 255), outline=(40, 30, 10, 255), width=3)
            l.circle((s * 0.38, ey), s * 0.025, fill=(40, 30, 10, 255)); l.circle((s * 0.62, ey), s * 0.025, fill=(40, 30, 10, 255))
            l.circle((s * 0.5, s * 0.66), s * 0.06, fill=(90, 40, 30, 255))
            l.poly([(s * 0.78, s * 0.24), (s * 0.82, s * 0.32), (s * 0.74, s * 0.32)], fill=(120, 200, 255, 255))
        else:
            l.circle((s * 0.38, ey), s * 0.04, fill=(40, 30, 10, 255)); l.circle((s * 0.62, ey), s * 0.04, fill=(40, 30, 10, 255))
            if mood == 'feliz':
                l.line([(s * 0.38, s * 0.6), (s * 0.5, s * 0.68), (s * 0.62, s * 0.6)], (40, 30, 10, 255), 5)
            else:
                l.line([(s * 0.4, s * 0.64), (s * 0.6, s * 0.62)], (40, 30, 10, 255), 5)
        return l.done()
    return cached(key, mk)


def volt_tag(txt, col, w=200):
    key = ('vtag', txt, col, w)
    def mk():
        l = L(w, 84)
        l.rrect([4, 4, w - 4, 80], 22, fill=(20, 22, 30, 240), outline=col + (255,), width=5)
        l.text((w / 2, 42), txt, 40, fill=col, black=True)
        return l.done()
    return cached(key, mk)


def bolt(size=90, col=(255, 220, 60)):
    key = ('bolt', size, col)
    def mk():
        s = size
        l = L(s, s)
        l.poly([(s * 0.55, 4), (s * 0.15, s * 0.55), (s * 0.45, s * 0.55), (s * 0.35, s - 4), (s * 0.85, s * 0.4), (s * 0.55, s * 0.4)], fill=col + (255,), outline=(120, 90, 10, 255), width=4)
        return l.done()
    return cached(key, mk)


def stairs(k, w=520, h=360):
    """escalera del voltaje 12 V → 1 V; k 0..1 avanza la bolita"""
    l = L(w, h)
    steps = 5
    for i in range(steps):
        x0 = 20 + i * (w - 40) / steps; x1 = x0 + (w - 40) / steps
        y = 40 + i * (h - 100) / (steps - 1)
        l.rect([x0, y, x1, h - 20], fill=(60, 64, 76, 255), outline=(140, 146, 160, 255), width=3)
    l.text((60, 20), '12 V', 26, fill=(255, 200, 80), black=True)
    l.text((w - 60, h - 70), '~1 V', 26, fill=(120, 230, 160), black=True)
    im = l.done()
    d = ImageDraw.Draw(im, 'RGBA')
    u = S.clamp(k) * (steps - 1)
    i = min(steps - 1, int(u)); f = u - i
    x = 20 + (i + 0.5) * (w - 40) / steps + f * (w - 40) / steps
    y0 = 40 + i * (h - 100) / (steps - 1)
    y1 = 40 + min(steps - 1, i + 1) * (h - 100) / (steps - 1)
    y = (y0 + (y1 - y0) * (f ** 2)) - 22 - 30 * math.sin(f * math.pi) * (i < steps - 1)
    d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=D.CURR + (255,), outline=(120, 90, 10, 255), width=3)
    return im


def choke(size=110):
    key = ('choke', size)
    def mk():
        s = size
        l = L(s, s)
        l.rrect([8, 8, s - 8, s - 8], 10, fill=(70, 72, 80, 255), outline=(30, 30, 34, 255), width=4)
        l.circle((s / 2, s / 2), s * 0.22, outline=(217, 142, 58, 255), width=6)
        l.text((s / 2, s - 22), 'R22', 16, fill=(220, 220, 228))
        return l.done()
    return cached(key, mk)


def cap_can(size=110):
    key = ('capcan', size)
    def mk():
        s = size
        l = L(int(s * 0.7), s)
        w = s * 0.7
        l.rrect([6, 10, w - 6, s - 6], 10, fill=(40, 60, 170, 255), outline=(15, 20, 70, 255), width=4)
        l.circle((w / 2, 18), w / 2 - 8, fill=(180, 184, 196, 255), outline=(90, 94, 110, 255), width=3)
        l.line([(w / 2 - 12, 18), (w / 2 + 12, 18)], (90, 94, 110, 255), 3)
        l.line([(w / 2, 6), (w / 2, 30)], (90, 94, 110, 255), 3)
        l.rect([w - 18, 30, w - 10, s - 12], fill=(220, 220, 230, 255))
        return l.done()
    return cached(key, mk)


def ripple_graph(k, w=480, h=200):
    """voltaje con picos que se vuelve una línea pareja; k 0..1"""
    l = L(w, h)
    l.rrect([4, 4, w - 4, h - 4], 16, fill=(16, 22, 18, 240), outline=(90, 220, 130, 255), width=4)
    pts = []
    for i in range(120):
        x = 20 + i * (w - 40) / 119
        noise = math.sin(i * 0.9) * 40 + math.sin(i * 2.3) * 20
        y = h / 2 + noise * (1 - S.ease_io(k))
        pts.append((x, y))
    l.line(pts, (120, 255, 160, 255), 5)
    l.text((w - 70, 26), '~1 V', 22, fill=(150, 255, 190), black=True)
    return l.done()


# ---------------- el chipset agente de tránsito (frase 7) ----------------
def cop_chip(t, size=220, whistle=0.0):
    s = size
    l = L(s, s + 60)
    # disipador
    l.rrect([s * 0.18, s * 0.36, s * 0.82, s * 0.96], 10, fill=(90, 96, 110, 255), outline=(40, 42, 50, 255), width=4)
    for k in range(5):
        y = s * 0.44 + k * s * 0.1
        l.line([(s * 0.24, y), (s * 0.76, y)], (140, 146, 160, 255), 5)
    # gorra de policía
    l.poly([(s * 0.14, s * 0.36), (s * 0.86, s * 0.36), (s * 0.78, s * 0.14), (s * 0.22, s * 0.14)], fill=(30, 50, 120, 255), outline=(10, 20, 60, 255), width=4)
    l.rect([s * 0.1, s * 0.33, s * 0.9, s * 0.4], fill=(20, 20, 30, 255))
    l.circle((s * 0.5, s * 0.24), s * 0.06, fill=(250, 210, 60, 255))
    # ojos
    l.circle((s * 0.4, s * 0.55), s * 0.04, fill=(255, 255, 255, 255)); l.circle((s * 0.6, s * 0.55), s * 0.04, fill=(255, 255, 255, 255))
    # pito
    wy = s * 0.72
    l.rrect([s * 0.44, wy - 10, s * 0.66, wy + 10], 8, fill=(230, 230, 236, 255), outline=(90, 90, 100, 255), width=3)
    im = l.done()
    if whistle > 0:
        d = ImageDraw.Draw(im, 'RGBA')
        for k in range(3):
            r = 20 + k * 16 + 10 * ((t * 6) % 1)
            d.arc([s * 0.66 - r, wy - r, s * 0.66 + r, wy + r], -40, 40, fill=(255, 255, 255, int(200 * whistle)), width=4)
    return im


def icon(kind, size=110):
    key = ('icon', kind, size)
    def mk():
        s = size
        l = L(s, s)
        l.rrect([4, 4, s - 4, s - 4], 22, fill=(26, 30, 40, 240), outline=(190, 200, 220, 255), width=4)
        c = s / 2
        if kind == 'usb':
            l.line([(c, s * 0.25), (c, s * 0.75)], (255, 255, 255, 255), 6)
            l.poly([(c, s * 0.18), (c - 12, s * 0.32), (c + 12, s * 0.32)], fill=(255, 255, 255, 255))
            l.line([(c, s * 0.6), (c - 20, s * 0.48), (c - 20, s * 0.38)], (255, 255, 255, 255), 5)
            l.line([(c, s * 0.52), (c + 20, s * 0.42), (c + 20, s * 0.34)], (255, 255, 255, 255), 5)
            l.circle((c - 20, s * 0.36), 6, fill=(255, 255, 255, 255)); l.rect([c + 14, s * 0.28, c + 26, s * 0.36], fill=(255, 255, 255, 255))
            l.circle((c, s * 0.78), 9, fill=(255, 255, 255, 255))
        elif kind == 'disco':
            l.rrect([s * 0.2, s * 0.22, s * 0.8, s * 0.78], 8, fill=(190, 196, 210, 255))
            l.circle((c, c - 4), s * 0.2, fill=(120, 126, 140, 255)); l.circle((c, c - 4), s * 0.05, fill=(220, 220, 230, 255))
        elif kind == 'sonido':
            l.poly([(s * 0.22, s * 0.4), (s * 0.36, s * 0.4), (s * 0.52, s * 0.24), (s * 0.52, s * 0.76), (s * 0.36, s * 0.6), (s * 0.22, s * 0.6)], fill=(255, 255, 255, 255))
            l.d.arc(l.s([s * 0.5, s * 0.32, s * 0.7, s * 0.68]), -50, 50, fill=(255, 255, 255, 255), width=10)
            l.d.arc(l.s([s * 0.5, s * 0.2, s * 0.84, s * 0.8]), -50, 50, fill=(255, 255, 255, 255), width=10)
        elif kind == 'cpu':
            _chip(l, [s * 0.24, s * 0.3, s * 0.76, s * 0.7], 'CPU', size=int(s * 0.14))
        elif kind == 'pantalla':
            l.rrect([s * 0.16, s * 0.22, s * 0.84, s * 0.66], 6, fill=(80, 160, 230, 255), outline=(255, 255, 255, 255), width=4)
            l.rect([s * 0.44, s * 0.66, s * 0.56, s * 0.78], fill=(255, 255, 255, 255))
            l.rect([s * 0.32, s * 0.76, s * 0.68, s * 0.82], fill=(255, 255, 255, 255))
        elif kind == 'ram':
            l.rect([s * 0.12, s * 0.38, s * 0.88, s * 0.6], fill=(30, 120, 70, 255), outline=(255, 255, 255, 255), width=3)
            for k in range(5):
                x = s * 0.17 + k * s * 0.14
                l.rect([x, s * 0.42, x + s * 0.1, s * 0.56], fill=CHIP + (255,))
        elif kind == 'sistema':
            l.rrect([s * 0.16, s * 0.2, s * 0.84, s * 0.8], 8, fill=(240, 240, 246, 255))
            l.rect([s * 0.16, s * 0.2, s * 0.84, s * 0.32], fill=(70, 120, 230, 255))
            for k in range(3):
                l.rect([s * 0.24 + k * s * 0.2, s * 0.42, s * 0.36 + k * s * 0.2, s * 0.54], fill=(100, 160, 240, 255))
        return l.done()
    return cached(key, mk)


# ---------------- la pila y el reloj (frase 8) ----------------
def coin_cell(size=220, spin=0.0):
    """pila CR2032 vista de frente; spin 0..1 la hace girar (se aplasta en x)"""
    s = size
    l = L(s, s)
    l.circle((s / 2, s / 2), s / 2 - 6, fill=(205, 208, 216, 255), outline=(120, 124, 134, 255), width=6)
    l.circle((s / 2, s / 2), s / 2 - 24, outline=(170, 174, 184, 255), width=3)
    l.text((s / 2, s * 0.38), '+', int(s * 0.18), fill=(100, 104, 116), black=True)
    l.text((s / 2, s * 0.6), 'CR2032', int(s * 0.12), fill=(70, 74, 86), black=True)
    l.text((s / 2, s * 0.74), '3 V', int(s * 0.09), fill=(90, 94, 106))
    im = l.done()
    if spin:
        sx = abs(math.cos(spin * math.pi * 2)) * 0.9 + 0.1
        im = im.resize((max(4, int(s * sx)), s))
    return im


def clock(t, size=200, run=1.0):
    s = size
    l = L(s, s)
    l.circle((s / 2, s / 2), s / 2 - 6, fill=(250, 250, 246, 255), outline=(60, 64, 76, 255), width=8)
    for k in range(12):
        a = k * math.pi / 6
        r0, r1 = s / 2 - 22, s / 2 - 12
        l.line([(s / 2 + r0 * math.sin(a), s / 2 - r0 * math.cos(a)), (s / 2 + r1 * math.sin(a), s / 2 - r1 * math.cos(a))], (60, 64, 76, 255), 4)
    am = t * 2.0 * run; ah = am / 12 + 1.2
    l.line([(s / 2, s / 2), (s / 2 + s * 0.22 * math.sin(ah), s / 2 - s * 0.22 * math.cos(ah))], (30, 30, 36, 255), 8)
    l.line([(s / 2, s / 2), (s / 2 + s * 0.34 * math.sin(am), s / 2 - s * 0.34 * math.cos(am))], (220, 60, 60, 255), 5)
    l.circle((s / 2, s / 2), 8, fill=(30, 30, 36, 255))
    return l.done()


def plug_off(size=170):
    key = ('plugoff', size)
    def mk():
        s = size
        l = L(s, s)
        l.rrect([s * 0.1, s * 0.3, s * 0.45, s * 0.7], 10, fill=(230, 230, 236, 255), outline=(90, 90, 100, 255), width=4)
        l.rect([s * 0.45, s * 0.38, s * 0.58, s * 0.44], fill=(180, 180, 190, 255))
        l.rect([s * 0.45, s * 0.56, s * 0.58, s * 0.62], fill=(180, 180, 190, 255))
        l.line([(s * 0.1, s * 0.5), (s * 0.0, s * 0.5)], (60, 60, 66, 255), 8)
        l.rrect([s * 0.72, s * 0.25, s * 0.95, s * 0.75], 10, fill=(240, 240, 240, 255), outline=(90, 90, 100, 255), width=4)
        l.line([(s * 0.12, s * 0.12), (s * 0.9, s * 0.88)], (230, 50, 50, 255), 10)
        return l.done()
    return cached(key, mk)


def gear(t, size=120, col=(160, 170, 190)):
    s = size
    l = L(s, s)
    c = s / 2
    pts = []
    for k in range(32):
        a = k * math.pi / 16 + t * 1.5
        r = s * 0.46 if (k // 2) % 2 == 0 else s * 0.36
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    l.poly(pts, fill=col + (255,), outline=(60, 64, 76, 255), width=3)
    l.circle((c, c), s * 0.14, fill=(30, 34, 42, 255))
    return l.done()


# ---------------- el chip de la BIOS (frases 1, 9 y 10) ----------------
def bios_chip(eye=1.0, size=260, look=0.0):
    """chip de la BIOS con un ojo que se abre (eye 0..1)"""
    s = size
    l = L(s, int(s * 0.72))
    h = s * 0.72
    _chip(l, [s * 0.08, h * 0.2, s * 0.92, h * 0.8], pins=True)
    l.text((s * 0.5, h * 0.7), 'BIOS', int(s * 0.09), fill=(210, 214, 222), black=True)
    # ojo
    cx, cy = s * 0.5, h * 0.42
    ew, eh = s * 0.17, s * 0.11 * max(0.05, eye)
    l.d.ellipse(l.s([cx - ew, cy - eh, cx + ew, cy + eh]), fill=(255, 255, 255, 255), outline=(20, 20, 26, 255), width=int(4 * 2))
    if eye > 0.3:
        px = cx + look * ew * 0.5
        r = s * 0.055 * min(1, eye)
        l.circle((px, cy), r, fill=(60, 140, 240, 255)); l.circle((px, cy), r * 0.5, fill=(10, 10, 16, 255))
        l.circle((px + r * 0.35, cy - r * 0.35), r * 0.22, fill=(255, 255, 255, 255))
    else:
        l.line([(cx - ew, cy), (cx + ew, cy)], (20, 20, 26, 255), 4)
    return l.done()


def check_row(txt, ok=True, w=440):
    key = ('chkrow', txt, ok, w)
    def mk():
        h = 86
        l = L(w, h)
        col = (60, 200, 110) if ok else (230, 70, 70)
        l.rrect([4, 4, w - 4, h - 4], 20, fill=(24, 28, 38, 240), outline=col + (255,), width=5)
        l.circle((48, h / 2), 26, fill=col + (255,))
        l.text((48, h / 2 + 2), '✓' if ok else '✗', 32, fill=(255, 255, 255))
        l.text((92, h / 2), txt, 30, fill=(255, 255, 255), anchor='lm', black=True)
        return l.done()
    return cached(key, mk)


def baton(size=140):
    key = ('baton', size)
    def mk():
        s = size
        l = L(s, s)
        l.line([(s * 0.15, s * 0.85), (s * 0.85, s * 0.15)], (240, 200, 60, 255), 16)
        l.line([(s * 0.15, s * 0.85), (s * 0.3, s * 0.7)], (200, 60, 60, 255), 16)
        return l.done()
    return cached(key, mk)


def speaker_beep(t, n=1, size=240, active=1.0):
    """parlantito de la placa con ondas y 'BIP' n veces"""
    s = size
    l = L(s, s)
    l.circle((s * 0.3, s * 0.5), s * 0.22, fill=(30, 32, 40, 255), outline=(150, 154, 166, 255), width=6)
    for k in range(3):
        l.circle((s * 0.3, s * 0.5), s * (0.06 + k * 0.05), outline=(90, 94, 106, 255), width=3)
    im = l.done()
    if active > 0:
        d = ImageDraw.Draw(im, 'RGBA')
        for k in range(3):
            r = s * (0.28 + k * 0.1) + 8 * math.sin(t * 20)
            d.arc([s * 0.3 - r, s * 0.5 - r, s * 0.3 + r, s * 0.5 + r], -45, 45, fill=(255, 230, 120, int(220 * active)), width=7)
    return im


# ---------------- tarjetas de remate y reto ----------------
def reto_card(t, w=440):
    h = 420
    l = L(w, h)
    l.rrect([4, 4, w - 4, h - 4], 26, fill=(255, 255, 255, 250), outline=(250, 180, 60, 255), width=6)
    l.text((w / 2, 52), 'RETO', 40, fill=(230, 120, 20), black=True)
    im = l.done()
    cc = coin_cell(140)
    im.alpha_composite(cc, (40, 100))
    pl = plug_off(140)
    im.alpha_composite(pl, (w - 180, 100))
    d = ImageDraw.Draw(im, 'RGBA')
    d.line([(46, 106), (174, 234)], fill=(230, 50, 50, 255), width=10)
    f = S.font(34, True)
    d.text((w / 2, 300), '¿QUÉ OLVIDA', font=f, fill=(20, 20, 26), anchor='mm')
    d.text((w / 2, 350), 'PRIMERO?', font=f, fill=(230, 50, 60), anchor='mm')
    q = 1 + 0.08 * math.sin(t * 6)
    d.text((w - 50, 330), '?', font=S.font(int(60 * q), True), fill=(250, 180, 60), anchor='mm')
    return im
