# Dibujos del capítulo 15: el celular contra el agua (tanque, celular, gotas, empaques, telita, tensión
# superficial, puerto sellado, IP68, papelito rojo, arroz y reto).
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

WATER = (60, 150, 230)
WATER_L = (140, 200, 255)
GLUE = (250, 210, 70)
RUBBER = (40, 40, 46)


def phone(w=300, screen=(30, 120, 210), holes=0.0, msg=None, t=0.0):
    """celular de frente; holes 0..1 resalta los huecos (parlante, micrófono, puerto)"""
    h = int(w * 2.0)
    l = L(w, h)
    l.rrect([6, 6, w - 6, h - 6], int(w * 0.14), fill=(26, 28, 34, 255), outline=(150, 156, 170, 255), width=6)
    l.rrect([w * 0.07, h * 0.06, w * 0.93, h * 0.92], int(w * 0.08), fill=screen + (255,))
    # brillo
    l.poly([(w * 0.1, h * 0.08), (w * 0.45, h * 0.08), (w * 0.1, h * 0.35)], fill=(255, 255, 255, 40))
    # auricular arriba
    l.rrect([w * 0.38, h * 0.025, w * 0.62, h * 0.04], 4, fill=(60, 64, 76, 255))
    # rejilla del parlante y puerto abajo
    for k in range(6):
        l.circle((w * 0.62 + k * w * 0.045, h * 0.958), w * 0.012, fill=(10, 10, 14, 255))
    l.circle((w * 0.3, h * 0.958), w * 0.012, fill=(10, 10, 14, 255))
    l.rrect([w * 0.4, h * 0.948, w * 0.56, h * 0.968], 6, fill=(10, 10, 14, 255))
    if msg:
        l.rrect([w * 0.12, h * 0.38, w * 0.88, h * 0.6], 18, fill=(250, 250, 252, 245))
        l.circle((w * 0.5, h * 0.44), w * 0.07, fill=WATER + (255,))
        l.text((w * 0.5, h * 0.52), msg[0], int(w * 0.07), fill=(20, 20, 26), black=True)
        l.text((w * 0.5, h * 0.565), msg[1], int(w * 0.055), fill=(80, 84, 96))
    im = l.done()
    if holes > 0:
        d = ImageDraw.Draw(im, 'RGBA')
        pul = 0.6 + 0.4 * math.sin(t * 9)
        for (x, y, r) in ((w * 0.73, h * 0.958, w * 0.15), (w * 0.3, h * 0.958, w * 0.06), (w * 0.48, h * 0.958, w * 0.09), (w * 0.5, h * 0.032, w * 0.14)):
            d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 80, 80, int(255 * holes * pul)), width=6)
    return im


def tank(w=420, h=360, level=0.62, t=0.0, splash=0.0):
    """tanque de vidrio con agua; splash 0..1 levanta olas"""
    l = L(w, h)
    wl = h * (1 - level)
    pts = [(14, h - 14)]
    for i in range(41):
        x = 14 + i * (w - 28) / 40
        y = wl + (6 + 30 * splash) * math.sin(i * 0.6 + t * 9) * (1 if i % 2 else 0.6)
        pts.append((x, y))
    pts.append((w - 14, h - 14))
    l.poly(pts, fill=WATER + (170,))
    l.rrect([6, 6, w - 6, h - 6], 18, outline=(200, 230, 255, 230), width=6)
    l.line([(30, 30), (30, h - 40)], (255, 255, 255, 90), 6)
    return l.done()


def drops(cv, t, src, n=10, seed=0, spread=1.0, alpha=1.0, up=True):
    """chorritos de gotas que salen de src"""
    rr = np.random.default_rng(seed)
    d = ImageDraw.Draw(cv, 'RGBA')
    for k in range(n):
        ph = (t * 1.6 + k / n) % 1.0
        vx = rr.uniform(-1, 1) * 260 * spread + 200
        vy = -rr.uniform(300, 520) if up else rr.uniform(50, 200)
        x = src[0] + vx * ph
        y = src[1] + vy * ph + 900 * ph * ph
        r = 11 + 7 * rr.uniform()
        a = int(230 * alpha * (1 - ph))
        d.ellipse([x - r, y - r * 1.2, x + r, y + r], fill=WATER_L + (a,), outline=(255, 255, 255, a), width=2)


def sound_waves(cv, c, t, n=3, r0=40, step=34, col=(255, 255, 255), alpha=1.0, ang=(-40, 40), width=6):
    d = ImageDraw.Draw(cv, 'RGBA')
    for k in range(n):
        r = r0 + k * step + 16 * ((t * 3) % 1)
        d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], ang[0], ang[1], fill=col + (int(230 * alpha * (1 - k / (n + 0.5))),), width=width)


def drop_img(size=90, face=None):
    key = ('drop', size, face)
    def mk():
        s = size
        l = L(s, int(s * 1.25))
        h = s * 1.25
        l.circle((s / 2, h - s / 2 - 4), s / 2 - 6, fill=WATER + (255,), outline=(20, 70, 140, 255), width=4)
        l.poly([(s / 2, 4), (s * 0.14, h - s * 0.55), (s * 0.86, h - s * 0.55)], fill=WATER + (255,))
        l.circle((s * 0.38, h - s * 0.52), s * 0.09, fill=(255, 255, 255, 200))
        if face == 'feliz':
            l.circle((s * 0.4, h - s * 0.42), s * 0.04, fill=(10, 30, 60, 255)); l.circle((s * 0.6, h - s * 0.42), s * 0.04, fill=(10, 30, 60, 255))
            l.line([(s * 0.38, h - s * 0.3), (s * 0.5, h - s * 0.24), (s * 0.62, h - s * 0.3)], (10, 30, 60, 255), 4)
        elif face == 'triste':
            l.circle((s * 0.4, h - s * 0.42), s * 0.04, fill=(10, 30, 60, 255)); l.circle((s * 0.6, h - s * 0.42), s * 0.04, fill=(10, 30, 60, 255))
            l.line([(s * 0.38, h - s * 0.24), (s * 0.5, h - s * 0.3), (s * 0.62, h - s * 0.24)], (10, 30, 60, 255), 4)
        return l.done()
    return cached(key, mk)


def wall_pass(t, k_air=1.0, w=620, h=560):
    """'el truco': pared de telita; la gota rebota, el aire y el sonido pasan"""
    l = L(w, h)
    x = w / 2
    l.rrect([x - 16, 10, x + 16, h - 10], 12, fill=(150, 158, 178, 255), outline=(220, 225, 240, 255), width=4)
    for j in range(22):
        y = 26 + j * (h - 52) / 21
        l.circle((x, y), 5, fill=(20, 22, 30, 255))
    im = l.done()
    d = ImageDraw.Draw(im, 'RGBA')
    # gota que va y rebota contra la telita
    u = (t * 0.7) % 1.0
    tri = 1 - abs(1 - 2 * u)
    gx = 70 + (x - 70 - 75) * S.ease_out(tri)
    sq = 1 + 0.25 * max(0, tri - 0.85) / 0.15
    dr = drop_img(130, 'triste' if tri > 0.8 else None)
    dr = dr.resize((int(dr.width / sq), int(dr.height * min(1.15, sq))), Image.LANCZOS)
    im.alpha_composite(dr, (int(gx - dr.width / 2), int(h * 0.2 - dr.height / 2)))
    # aire: flechas que cruzan
    for k in range(3):
        ph = (t * 0.6 + k / 3) % 1.0
        ax = 40 + (w - 120) * ph
        a = int(255 * k_air * math.sin(ph * math.pi))
        y = h * 0.52 + (k - 1) * 26
        d.line([(ax, y), (ax + 70, y)], fill=(200, 235, 255, a), width=8)
        d.polygon([(ax + 70, y - 14), (ax + 92, y), (ax + 70, y + 14)], fill=(200, 235, 255, a))
    # sonido: ondas que siguen del otro lado
    for k in range(4):
        r = 40 + k * 44 + 40 * ((t * 2) % 1)
        a = int(240 * k_air * (1 - k / 4.5))
        d.arc([60 - r, h * 0.82 - r, 60 + r, h * 0.82 + r], -28, 28, fill=(255, 225, 110, a), width=9)
    for k in range(3):
        r = 40 + k * 44 + 40 * ((t * 2) % 1)
        a = int(200 * k_air * (1 - k / 3.5))
        d.arc([x + 10 - r, h * 0.82 - r, x + 10 + r, h * 0.82 + r], -28, 28, fill=(255, 225, 110, a), width=8)
    return im


def exploded(k_glue=0.0, k_gasket=0.0, k_btn=0.0, w=520):
    """celular desarmado: pantalla, marco con pegante (amarillo) y empaque (negro), tapa"""
    h = int(w * 1.2)
    l = L(w, h)
    # tapa (atrás)
    l.rrect([w * 0.3, h * 0.06, w * 0.95, h * 0.82], 40, fill=(70, 76, 90, 255), outline=(30, 32, 40, 255), width=5)
    # marco
    l.rrect([w * 0.17, h * 0.12, w * 0.82, h * 0.88], 40, fill=(150, 156, 170, 255), outline=(60, 64, 76, 255), width=5)
    l.rrect([w * 0.22, h * 0.16, w * 0.77, h * 0.84], 30, fill=(40, 120, 70, 255))
    # botones
    for j in range(2):
        by = h * 0.3 + j * h * 0.12
        l.rrect([w * 0.82, by, w * 0.86, by + h * 0.08], 6, fill=(120, 126, 140, 255))
        if k_btn > 0:
            l.rrect([w * 0.81, by - 4, w * 0.87, by + h * 0.08 + 4], 8, outline=RUBBER + (int(255 * k_btn),), width=5)
    # pantalla (adelante)
    l.rrect([w * 0.04, h * 0.2, w * 0.68, h * 0.96], 40, fill=(30, 120, 210, 230), outline=(20, 24, 30, 255), width=6)
    im = l.done()
    d = ImageDraw.Draw(im, 'RGBA')
    # pegante: puntos amarillos alrededor del marco, se dibujan con k
    n = 70
    box = [w * 0.19, h * 0.14, w * 0.8, h * 0.86]
    per = [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3]), (box[0], box[1])]
    for j in range(int(n * k_glue)):
        p = D.along(per, j / n)
        d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=GLUE + (255,))
    if k_gasket > 0:
        d.rounded_rectangle([w * 0.26, h * 0.04, w * 0.99, h * 0.84], 44, outline=RUBBER + (int(255 * k_gasket),), width=10)
    return im


def locked_box(size=230):
    key = ('lbox', size)
    def mk():
        s = size
        l = L(s, s)
        l.rrect([10, s * 0.3, s - 10, s - 10], 18, fill=(120, 90, 60, 255), outline=(60, 40, 20, 255), width=6)
        l.rect([10, s * 0.3, s - 10, s * 0.42], fill=(150, 112, 78, 255))
        l.d.arc(l.s([s * 0.36, s * 0.42, s * 0.64, s * 0.7]), 180, 360, fill=(200, 200, 210, 255), width=16 * D.SS)
        l.rrect([s * 0.32, s * 0.55, s * 0.68, s * 0.82], 10, fill=(240, 200, 60, 255), outline=(120, 90, 10, 255), width=4)
        l.circle((s * 0.5, s * 0.66), s * 0.04, fill=(60, 40, 10, 255))
        return l.done()
    return cached(key, mk)


def jacket(size=200):
    key = ('jacket', size)
    def mk():
        s = size
        l = L(s, s)
        l.poly([(s * 0.3, s * 0.1), (s * 0.7, s * 0.1), (s * 0.95, s * 0.35), (s * 0.85, s * 0.45), (s * 0.78, s * 0.38),
                (s * 0.78, s * 0.95), (s * 0.22, s * 0.95), (s * 0.22, s * 0.38), (s * 0.15, s * 0.45), (s * 0.05, s * 0.35)],
               fill=(230, 90, 50, 255), outline=(110, 40, 20, 255), width=5)
        l.line([(s * 0.5, s * 0.14), (s * 0.5, s * 0.95)], (110, 40, 20, 255), 4)
        l.poly([(s * 0.3, s * 0.1), (s * 0.5, s * 0.24), (s * 0.7, s * 0.1)], fill=(200, 70, 40, 255))
        for k in range(3):
            l.circle((s * 0.25 + k * s * 0.25, s * 0.02 + 10), 9, fill=WATER + (255,))
        return l.done()
    return cached(key, mk)


def mesh_zoom(t, size=400, drop=None, vib=0.0, sound=0.0, push=0.0):
    """lupa sobre la telita: poros diminutos; drop: 'arriba' = gota sentada sin pasar"""
    s = size
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    l = L(s, s)
    l.circle((s / 2, s / 2), s / 2 - 6, fill=(18, 22, 30, 245), outline=(255, 230, 140, 255), width=10)
    im = l.done()
    d = ImageDraw.Draw(im, 'RGBA')
    # la telita (banda horizontal ondulante si vibra)
    y0 = s * 0.56
    pts_top = []
    for i in range(60):
        x = 20 + i * (s - 40) / 59
        y = y0 + vib * 22 * math.sin(t * 28 + i * 0.25)
        pts_top.append((x, y))
    for (x, y) in pts_top[::2]:
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(170, 178, 196, 255))
    for (x, y) in pts_top[1::2]:
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(10, 10, 14, 255))
    # sonido que atraviesa (ondas de abajo hacia arriba)
    if sound > 0:
        for k in range(3):
            yy = s * 0.9 - ((t * 0.8 + k / 3) % 1.0) * s * 0.7
            d.arc([s * 0.2, yy - 30, s * 0.8, yy + 30], 200, 340, fill=(255, 230, 120, int(220 * sound)), width=6)
    if drop:
        # gota grande y redonda sentada encima de los poros (tensión superficial)
        r = s * 0.17
        cx = s * 0.5; cy = y0 - r * 0.85 - push * s * 0.35 + vib * 10 * math.sin(t * 28)
        d.ellipse([cx - r * 1.15, cy - r, cx + r * 1.15, cy + r * 0.95], fill=WATER + (235,), outline=(20, 70, 140, 255), width=4)
        d.ellipse([cx - r * 0.6, cy - r * 0.6, cx - r * 0.25, cy - r * 0.3], fill=(255, 255, 255, 160))
        # moléculas tomadas de la mano
        for k in range(6):
            a = k * math.pi / 3 + t * 0.6
            px, py = cx + r * 0.6 * math.cos(a), cy + r * 0.5 * math.sin(a)
            d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(255, 255, 255, 200))
    mask = Image.new('L', (s, s), 0)
    ImageDraw.Draw(mask).ellipse([10, 10, s - 10, s - 10], fill=255)
    out = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    ring = L(s, s); ring.circle((s / 2, s / 2), s / 2 - 6, outline=(255, 230, 140, 255), width=10)
    out.alpha_composite(ring.done())
    return out


def port_section(t, water=1.0, w=560, h=330):
    """corte del puerto de carga: el agua entra, choca con el sello y la placa queda seca"""
    l = L(w, h)
    l.rrect([4, 4, w - 4, h - 4], 20, fill=(22, 26, 34, 240), outline=(160, 170, 190, 255), width=4)
    # cuerpo
    l.rect([40, 70, w - 40, h - 70], fill=(70, 76, 90, 255))
    # boca del puerto
    l.rect([40, 120, 300, h - 120], fill=(14, 14, 18, 255))
    for k in range(5):
        l.rect([90 + k * 40, 150, 110 + k * 40, h - 150], fill=(230, 190, 80, 255))
    # sello
    l.rect([300, 100, 330, h - 100], fill=(220, 60, 60, 255))
    # placa
    l.rect([350, 110, w - 60, h - 110], fill=(40, 120, 70, 255))
    for k in range(4):
        l.rect([370 + k * 32, 125, 386 + k * 32, h - 125], fill=(30, 34, 42, 255))
    im = l.done()
    d = ImageDraw.Draw(im, 'RGBA')
    if water > 0:
        xw = 40 + 255 * S.clamp(water)
        d.rectangle([40, 122, xw, h - 122], fill=WATER + (150,))
        for k in range(4):
            ph = (t * 1.2 + k / 4) % 1.0
            x = 10 + ph * min(xw, 290); y = 145 + (k % 2) * 30
            d.ellipse([x - 8, y - 9, x + 8, y + 9], fill=WATER_L + (200,))
    return im


def notif(size=420):
    key = ('notif', size)
    def mk():
        w = size; h = int(size * 0.42)
        l = L(w, h)
        l.rrect([4, 4, w - 4, h - 4], 24, fill=(250, 250, 252, 248), outline=(200, 205, 215, 255), width=4)
        l.circle((70, h / 2), 40, fill=WATER + (255,))
        l.text((70, h / 2 + 2), '!', 40, fill=(255, 255, 255), black=True)
        l.text((128, h * 0.36), 'HUMEDAD EN EL PUERTO', 26, fill=(20, 20, 26), anchor='lm', black=True)
        l.text((128, h * 0.66), 'No cargues hasta que se seque', 22, fill=(80, 84, 96), anchor='lm')
        return l.done()
    return cached(key, mk)


def ip_badge(size=300, split=0.0):
    s = size
    l = L(int(s * 1.8), s)
    w = s * 1.8
    if split <= 0.01:
        l.rrect([6, 6, w - 6, s - 6], 40, fill=(20, 26, 40, 245), outline=WATER_L + (255,), width=8)
        l.text((w / 2, s / 2), 'IP68', int(s * 0.46), fill=(255, 255, 255), black=True)
    return l.done()


def dust_card(t, w=300):
    h = 330
    l = L(w, h)
    l.rrect([4, 4, w - 4, h - 4], 26, fill=(24, 28, 38, 245), outline=(240, 190, 90, 255), width=6)
    l.text((w / 2, 60), '6', 80, fill=(240, 190, 90), black=True)
    l.text((w / 2, h - 40), 'NO ENTRA POLVO', 24, fill=(255, 255, 255), black=True)
    l.rrect([w * 0.3, 120, w * 0.7, 250], 16, fill=(40, 44, 56, 255), outline=(180, 186, 200, 255), width=5)
    im = l.done()
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(14):
        ph = (t * 0.7 + k / 14) % 1.0
        x = 20 + ph * (w * 0.3 - 30); y = 130 + (k * 37) % 110
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(200, 170, 120, int(220 * (1 - ph * 0.3))))
    d.line([(w * 0.3 - 4, 120), (w * 0.3 - 4, 250)], fill=(255, 80, 80, 255), width=6)
    return im


def depth_card(t, w=300):
    h = 330
    l = L(w, h)
    l.rrect([4, 4, w - 4, h - 4], 26, fill=(24, 28, 38, 245), outline=WATER_L + (255,), width=6)
    l.text((w / 2, 60), '8', 80, fill=WATER_L, black=True)
    l.rect([30, 110, w - 30, 270], fill=WATER + (160,))
    # regla de profundidad
    for k in range(6):
        y = 115 + k * 30
        l.line([(w - 60, y), (w - 40, y)], (255, 255, 255, 255), 4)
    l.text((w - 90, 255), '>1 m', 22, fill=(255, 255, 255), black=True)
    l.text((w / 2, h - 40), 'SUMERGIDO', 26, fill=(255, 255, 255), black=True)
    im = l.done()
    ph = phone(60)
    im.alpha_composite(ph.rotate(10 * math.sin(t * 2), expand=True, resample=Image.BICUBIC), (60, 140))
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(4):
        ph_ = (t * 0.8 + k / 4) % 1.0
        y = 250 - ph_ * 130
        d.ellipse([110 + k * 12 - 5, y - 5, 110 + k * 12 + 5, y + 5], outline=(255, 255, 255, 200), width=2)
    return im


def hazard(kind, size=130, x_mark=False):
    key = ('haz', kind, size, x_mark)
    def mk():
        s = size
        l = L(s, s)
        l.rrect([4, 4, s - 4, s - 4], 24, fill=(26, 30, 40, 240), outline=(200, 210, 230, 255), width=4)
        if kind == 'mar':
            l.circle((s * 0.72, s * 0.3), s * 0.12, fill=(250, 200, 60, 255))
            for j in range(3):
                pts = [(s * 0.12 + i * s * 0.08, s * 0.55 + j * s * 0.12 + 6 * math.sin(i)) for i in range(10)]
                l.line(pts, WATER_L + (255,), 6)
        elif kind == 'piscina':
            l.rect([s * 0.12, s * 0.5, s * 0.88, s * 0.85], fill=(80, 200, 230, 255))
            l.line([(s * 0.3, s * 0.15), (s * 0.3, s * 0.55)], (220, 220, 230, 255), 6)
            l.line([(s * 0.45, s * 0.15), (s * 0.45, s * 0.55)], (220, 220, 230, 255), 6)
            for j in range(3):
                l.line([(s * 0.3, s * 0.22 + j * s * 0.1), (s * 0.45, s * 0.22 + j * s * 0.1)], (220, 220, 230, 255), 5)
        elif kind == 'jabon':
            l.rrect([s * 0.2, s * 0.45, s * 0.8, s * 0.78], 16, fill=(250, 180, 210, 255))
            for (x, y, r) in ((0.3, 0.3, 0.1), (0.55, 0.22, 0.08), (0.7, 0.35, 0.06)):
                l.circle((s * x, s * y), s * r, outline=(220, 240, 255, 255), width=4)
        elif kind == 'anios':
            l.rrect([s * 0.18, s * 0.2, s * 0.82, s * 0.82], 10, fill=(250, 250, 252, 255))
            l.rect([s * 0.18, s * 0.2, s * 0.82, s * 0.36], fill=(220, 60, 60, 255))
            l.text((s * 0.5, s * 0.6), 'AÑOS', int(s * 0.14), fill=(30, 30, 36), black=True)
        elif kind == 'golpe':
            l.poly([(s * 0.5, s * 0.12), (s * 0.6, s * 0.38), (s * 0.88, s * 0.4), (s * 0.66, s * 0.58), (s * 0.76, s * 0.86),
                    (s * 0.5, s * 0.7), (s * 0.24, s * 0.86), (s * 0.34, s * 0.58), (s * 0.12, s * 0.4), (s * 0.4, s * 0.38)], fill=(250, 200, 60, 255))
        elif kind == 'calor':
            l.poly([(s * 0.5, s * 0.12), (s * 0.78, s * 0.55), (s * 0.68, s * 0.86), (s * 0.32, s * 0.86), (s * 0.22, s * 0.55)], fill=(250, 120, 40, 255))
            l.poly([(s * 0.5, s * 0.4), (s * 0.62, s * 0.66), (s * 0.56, s * 0.84), (s * 0.44, s * 0.84), (s * 0.38, s * 0.66)], fill=(255, 220, 80, 255))
        if x_mark:
            l.line([(s * 0.15, s * 0.15), (s * 0.85, s * 0.85)], (230, 50, 50, 255), 10)
            l.line([(s * 0.85, s * 0.15), (s * 0.15, s * 0.85)], (230, 50, 50, 255), 10)
        return l.done()
    return cached(key, mk)


def glue_crack(k, w=480, h=140):
    """cordón de pegante que se agrieta (k 0..1)"""
    l = L(w, h)
    l.rrect([4, 4, w - 4, h - 4], 20, fill=(24, 28, 38, 240), outline=(200, 210, 230, 255), width=4)
    l.rrect([30, h / 2 - 16, w - 30, h / 2 + 16], 14, fill=GLUE + (255,))
    im = l.done()
    if k > 0:
        d = ImageDraw.Draw(im, 'RGBA')
        rr = np.random.default_rng(4)
        for j in range(int(9 * k)):
            x = 50 + j * (w - 100) / 8
            pts = [(x, h / 2 - 18)]
            for q in range(4):
                pts.append((x + rr.uniform(-12, 12), h / 2 - 18 + (q + 1) * 9))
            d.line(pts, fill=(80, 50, 10, 255), width=4)
    return im


def warranty(size=300):
    key = ('warr', size)
    def mk():
        s = size
        l = L(int(s * 0.8), s)
        w = s * 0.8
        l.rect([10, 10, w - 10, s - 10], fill=(250, 248, 236, 255), outline=(150, 140, 110, 255), width=4)
        l.text((w / 2, 50), 'GARANTÍA', int(s * 0.09), fill=(60, 60, 70), black=True)
        for j in range(6):
            l.line([(30, 100 + j * 28), (w - 30, 100 + j * 28)], (180, 180, 170, 255), 4)
        return l.done()
    return cached(key, mk)


def lci(red=0.0, size=220):
    """papelito indicador de humedad: blanco con rayitas; se pone rojo"""
    s = size
    l = L(s, int(s * 0.6))
    h = s * 0.6
    col = tuple(int(a + (b - a) * red) for a, b in zip((250, 250, 250), (225, 40, 50)))
    l.rrect([6, 6, s - 6, h - 6], 12, fill=col + (255,), outline=(120, 124, 136, 255), width=4)
    if red < 0.5:
        for j in range(8):
            l.line([(20 + j * 26, 14), (20 + j * 26, h - 14)], (200, 60, 60, int(180 * (1 - red * 2))), 3)
    return l.done()


def tech_lupa(size=200):
    key = ('tlupa', size)
    def mk():
        s = size
        l = L(s, s)
        l.circle((s * 0.42, s * 0.42), s * 0.3, fill=(200, 230, 255, 90), outline=(80, 84, 96, 255), width=10)
        l.line([(s * 0.64, s * 0.64), (s * 0.92, s * 0.92)], (80, 84, 96, 255), 18)
        return l.done()
    return cached(key, mk)


def rice_bowl(size=260, x_mark=0.0, q=0.0):
    s = size
    l = L(s, s)
    l.poly([(s * 0.08, s * 0.45), (s * 0.92, s * 0.45), (s * 0.78, s * 0.86), (s * 0.22, s * 0.86)], fill=(230, 80, 70, 255), outline=(110, 30, 20, 255), width=5)
    for j in range(40):
        a = j * 2.4
        x = s * 0.5 + (j % 9 - 4) * s * 0.085 + 6 * math.sin(a)
        y = s * 0.43 - abs(j % 9 - 4) * -3 - (j // 9) * s * 0.035
        l.d.ellipse(l.s([x - 9, y - 5, x + 9, y + 5]), fill=(250, 250, 245, 255), outline=(200, 200, 190, 255), width=2 * D.SS)
    im = l.done()
    d = ImageDraw.Draw(im, 'RGBA')
    if q > 0:
        d.text((s * 0.86, s * 0.18), '?', font=S.font(int(s * 0.3), True), fill=(255, 220, 80, int(255 * q)), anchor='mm')
    if x_mark > 0:
        d.line([(s * 0.1, s * 0.1), (s * 0.9, s * 0.9)], fill=(230, 50, 50, int(255 * x_mark)), width=16)
        d.line([(s * 0.9, s * 0.1), (s * 0.1, s * 0.9)], fill=(230, 50, 50, int(255 * x_mark)), width=16)
    return im


def step_card(n, txt, w=420):
    key = ('step', n, txt, w)
    def mk():
        h = 90
        l = L(w, h)
        l.rrect([4, 4, w - 4, h - 4], 22, fill=(24, 28, 38, 240), outline=(120, 220, 160, 255), width=5)
        l.circle((50, h / 2), 28, fill=(120, 220, 160, 255))
        l.text((50, h / 2 + 2), str(n), 32, fill=(20, 40, 30), black=True)
        l.text((96, h / 2), txt, 30, fill=(255, 255, 255), anchor='lm', black=True)
        return l.done()
    return cached(key, mk)


def reto_card(t, w=440):
    h = 420
    l = L(w, h)
    l.rrect([4, 4, w - 4, h - 4], 26, fill=(255, 255, 255, 250), outline=(250, 180, 60, 255), width=6)
    l.text((w / 2, 52), 'RETO', 40, fill=(230, 120, 20), black=True)
    l.rrect([30, 100, w / 2 - 10, 200], 20, fill=(20, 26, 40, 255), outline=WATER_L + (255,), width=5)
    l.text((w / 4 + 10, 150), 'IP67', 44, fill=(255, 255, 255), black=True)
    l.rrect([w / 2 + 10, 100, w - 30, 200], 20, fill=(20, 26, 40, 255), outline=WATER_L + (255,), width=5)
    l.text((3 * w / 4 - 10, 150), 'IP68', 44, fill=(255, 255, 255), black=True)
    l.text((w / 2, 280), '¿CUÁL AGUANTA', 34, fill=(20, 20, 26), black=True)
    l.text((w / 2, 330), 'MÁS HONDO?', 34, fill=(30, 110, 220), black=True)
    im = l.done()
    d = ImageDraw.Draw(im, 'RGBA')
    q = 1 + 0.08 * math.sin(t * 6)
    d.text((w / 2, 150), '?', font=S.font(int(46 * q), True), fill=(250, 180, 60), anchor='mm')
    return im


def bubble2(lines, user, width=640, heart=0.0, t=0.0):
    """comentario de YouTube en varias líneas (texto tal cual lo escribió la persona)"""
    lh = 46
    h = 90 + lh * len(lines)
    l = L(width + 40, h + 50)
    l.rrect([10, 10, width + 10, h + 10], 30, fill=(250, 250, 250, 250), outline=(200, 200, 200, 255), width=3)
    l.poly([(80, h + 8), (120, h + 8), (70, h + 40)], fill=(250, 250, 250, 250))
    im = l.done()
    im.alpha_composite(D.avatar(78), (36, 32))
    d = ImageDraw.Draw(im)
    d.text((132, 52), user, font=S.font(30), fill=(70, 70, 80), anchor='lm')
    for j, ln in enumerate(lines):
        d.text((132, 102 + j * lh), ln, font=S.font(36), fill=(15, 15, 20), anchor='lm')
    if heart > 0:
        pul = 1 + 0.12 * math.sin(t * 10)
        hs = int(64 * heart * pul)
        hl = L(hs + 10, hs + 10)
        r = hs / 4
        cx, cy = (hs + 10) / 2, (hs + 10) / 2 - r * 0.3
        hl.circle((cx - r, cy), r, fill=(230, 30, 60, 255))
        hl.circle((cx + r, cy), r, fill=(230, 30, 60, 255))
        hl.poly([(cx - 2 * r, cy + r * 0.3), (cx + 2 * r, cy + r * 0.3), (cx, cy + 2.2 * r)], fill=(230, 30, 60, 255))
        im.alpha_composite(hl.done(), (width - hs - 10, 20))
    return im
