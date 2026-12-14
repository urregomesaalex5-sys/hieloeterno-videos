# Dibujos del capítulo 16: rescatar los datos de un celular dañado (celular estrellado, fotos, chip de memoria,
# chip-off, cifrado revuelto, llave en el procesador, candado sin llave, reparación, OTG, microSD, nube y reto).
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

PHOTO_COLS = [((255, 190, 90), (90, 170, 240)), ((240, 120, 150), (250, 230, 200)), ((120, 210, 140), (60, 120, 200)),
              ((250, 220, 90), (230, 110, 60)), ((170, 140, 240), (250, 250, 255))]


def photo(size=120, k=0):
    """foto chiquita: paisaje, persona, gato... (k elige)"""
    key = ('photo', size, k % 5)
    def mk():
        s = size
        a, b = PHOTO_COLS[k % 5]
        l = L(s, s)
        l.rrect([4, 4, s - 4, s - 4], 10, fill=(255, 255, 255, 255), outline=(60, 60, 70, 255), width=3)
        l.rect([12, 12, s - 12, s - 12], fill=b + (255,))
        kk = k % 5
        if kk == 0:   # sol y montaña
            l.circle((s * 0.7, s * 0.32), s * 0.1, fill=a + (255,))
            l.poly([(12, s - 12), (s * 0.42, s * 0.42), (s * 0.7, s - 12)], fill=(60, 140, 80, 255))
        elif kk == 1:  # persona
            l.circle((s * 0.5, s * 0.4), s * 0.14, fill=a + (255,))
            l.rrect([s * 0.28, s * 0.58, s * 0.72, s - 12], 14, fill=a + (255,))
        elif kk == 2:  # árbol
            l.rect([s * 0.46, s * 0.55, s * 0.54, s - 12], fill=(110, 70, 40, 255))
            l.circle((s * 0.5, s * 0.42), s * 0.2, fill=a + (255,))
        elif kk == 3:  # gato
            l.circle((s * 0.5, s * 0.55), s * 0.2, fill=a + (255,))
            l.poly([(s * 0.33, s * 0.45), (s * 0.38, s * 0.25), (s * 0.47, s * 0.4)], fill=a + (255,))
            l.poly([(s * 0.67, s * 0.45), (s * 0.62, s * 0.25), (s * 0.53, s * 0.4)], fill=a + (255,))
            l.circle((s * 0.43, s * 0.53), s * 0.03, fill=(30, 30, 30, 255)); l.circle((s * 0.57, s * 0.53), s * 0.03, fill=(30, 30, 30, 255))
        else:          # pastel
            l.rrect([s * 0.25, s * 0.5, s * 0.75, s - 14], 8, fill=a + (255,))
            l.rect([s * 0.47, s * 0.32, s * 0.53, s * 0.5], fill=(250, 250, 250, 255))
            l.circle((s * 0.5, s * 0.3), s * 0.04, fill=(255, 160, 40, 255))
        return l.done()
    return cached(key, mk)


def cracks(im, k, cx, cy, seed=2, col=(230, 240, 255)):
    if k <= 0:
        return
    d = ImageDraw.Draw(im, 'RGBA')
    rr = np.random.default_rng(seed)
    for j in range(11):
        a = j * 2 * math.pi / 11 + rr.uniform(-0.2, 0.2)
        L_ = (120 + rr.uniform(0, 160)) * k
        pts = [(cx, cy)]
        x, y = cx, cy
        for q in range(5):
            a2 = a + rr.uniform(-0.35, 0.35)
            x += math.cos(a2) * L_ / 5; y += math.sin(a2) * L_ / 5
            pts.append((x, y))
        d.line(pts, fill=col + (230,), width=4)
    for r in (40, 85):
        rk = r * k
        d.arc([cx - rk, cy - rk, cx + rk, cy + rk], 0, 360, fill=col + (150,), width=3)


def phone_broken(w, t, crack=1.0, trapped=1.0, screen_on=False, cursor=None, black=False):
    h = int(w * 2.0)
    l = L(w, h)
    l.rrect([6, 6, w - 6, h - 6], int(w * 0.14), fill=(30, 32, 38, 255), outline=(140, 146, 160, 255), width=6)
    scr = (20, 22, 28) if black else ((40, 120, 200) if screen_on else (24, 30, 44))
    l.rrect([w * 0.07, h * 0.06, w * 0.93, h * 0.92], int(w * 0.08), fill=scr + (255,))
    im = l.done()
    if trapped > 0 and not black:
        for k in range(5):
            ph = t * 0.9 + k * 1.3
            x = w * 0.5 + w * 0.28 * math.sin(ph * 1.7 + k)
            y = h * 0.5 + h * 0.3 * math.sin(ph * 1.1 + k * 2)
            p = photo(int(w * 0.32), k).rotate(15 * math.sin(ph * 2), expand=True, resample=Image.BICUBIC)
            p.putalpha(p.getchannel('A').point(lambda v: int(v * trapped)))
            im.alpha_composite(p, (int(x - p.width / 2), int(y - p.height / 2)))
    cracks(im, crack, w * 0.42, h * 0.36)
    if cursor is not None:
        d = ImageDraw.Draw(im, 'RGBA')
        cx_, cy_ = w * (0.25 + 0.5 * cursor[0]), h * (0.2 + 0.6 * cursor[1])
        d.polygon([(cx_, cy_), (cx_, cy_ + 46), (cx_ + 12, cy_ + 34), (cx_ + 22, cy_ + 54), (cx_ + 30, cy_ + 50), (cx_ + 20, cy_ + 30), (cx_ + 34, cy_ + 30)],
                  fill=(255, 255, 255, 255), outline=(10, 10, 10, 255))
    return im


def board_chip(t, w=520, glow=0.0, chip=True, lift=0.0):
    """placa con el chip de memoria soldado (bolitas de soldadura debajo)"""
    h = int(w * 0.62)
    l = L(w, h)
    l.rrect([4, 4, w - 4, h - 4], 22, fill=(30, 110, 70, 255), outline=(15, 60, 35, 255), width=6)
    for j in range(9):
        y = 30 + j * (h - 60) / 8
        l.line([(20, y), (w * 0.3, y), (w * 0.36, y + 10)], (200, 170, 80, 200), 3)
        l.line([(w * 0.64, y + 10), (w * 0.7, y), (w - 20, y)], (200, 170, 80, 200), 3)
    # bolitas de soldadura
    for i in range(7):
        for j in range(4):
            l.circle((w * 0.36 + i * w * 0.047, h * 0.38 + j * h * 0.09), 5, fill=(200, 200, 210, 255))
    im = l.done()
    if chip:
        cw, ch = int(w * 0.36), int(h * 0.42)
        c = L(cw, ch)
        c.rrect([2, 2, cw - 2, ch - 2], 10, fill=(26, 28, 34, 255), outline=(90, 94, 108, 255), width=4)
        c.text((cw / 2, ch * 0.42), 'MEMORIA', int(cw * 0.13), fill=(230, 230, 240), black=True)
        c.text((cw / 2, ch * 0.7), 'NAND', int(cw * 0.1), fill=(150, 156, 170))
        cim = c.done()
        if glow > 0:
            S.glow_fast(im, w / 2, h / 2, int(w * 0.4), (255, 230, 120), 0.5 * glow)
        im.alpha_composite(cim, (int(w / 2 - cw / 2), int(h * 0.3 - lift * h * 0.6)))
    return im


def bits_cloud(t, w=360, h=200):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, 'RGBA')
    rr = np.random.default_rng(5)
    for k in range(16):
        x = rr.uniform(20, w - 20) + 8 * math.sin(t * 3 + k)
        y = rr.uniform(20, h - 20) + 6 * math.cos(t * 2.4 + k)
        d.text((x, y), '1' if k % 3 else '0', font=S.font(42, True), fill=(255, 230, 120, 230), anchor='mm')
        if k % 2 == 0:
            d.ellipse([x + 18, y - 22, x + 32, y - 8], fill=(120, 200, 255, 230))
    return im


def age_card(old=True, size=260):
    key = ('age', old, size)
    def mk():
        s = size
        l = L(s, int(s * 1.25))
        h = s * 1.25
        col = (250, 190, 90) if old else (120, 210, 255)
        l.rrect([4, 4, s - 4, h - 4], 26, fill=(24, 28, 38, 245), outline=col + (255,), width=6)
        # teléfono
        if old:
            l.rrect([s * 0.32, h * 0.12, s * 0.68, h * 0.66], 16, fill=(70, 74, 86, 255))
            l.rect([s * 0.38, h * 0.18, s * 0.62, h * 0.36], fill=(150, 200, 150, 255))
            for j in range(3):
                for i in range(3):
                    l.rrect([s * 0.38 + i * s * 0.085, h * 0.4 + j * h * 0.075, s * 0.44 + i * s * 0.085, h * 0.45 + j * h * 0.075], 4, fill=(200, 200, 210, 255))
        else:
            l.rrect([s * 0.3, h * 0.1, s * 0.7, h * 0.68], 22, fill=(30, 32, 38, 255), outline=(150, 156, 170, 255), width=4)
            l.rrect([s * 0.34, h * 0.14, s * 0.66, h * 0.64], 16, fill=(40, 120, 200, 255))
            l.rrect([s * 0.42, h * 0.34, s * 0.58, h * 0.5], 6, fill=(250, 200, 60, 255))
            l.d.arc(l.s([s * 0.44, h * 0.26, s * 0.56, h * 0.4]), 180, 360, fill=(250, 200, 60, 255), width=6 * D.SS)
        l.text((s / 2, h * 0.84), 'VIEJO' if old else 'DE HOY', int(s * 0.14), fill=col, black=True)
        return l.done()
    return cached(key, mk)


def hot_air(t, size=240, on=1.0):
    s = size
    l = L(s, s)
    l.rrect([s * 0.38, 0, s * 0.62, s * 0.5], 12, fill=(120, 124, 136, 255), outline=(60, 62, 70, 255), width=4)
    l.poly([(s * 0.38, s * 0.5), (s * 0.62, s * 0.5), (s * 0.56, s * 0.62), (s * 0.44, s * 0.62)], fill=(90, 94, 106, 255))
    im = l.done()
    if on > 0:
        d = ImageDraw.Draw(im, 'RGBA')
        for k in range(3):
            ph = (t * 2 + k / 3) % 1.0
            y = s * 0.65 + ph * s * 0.3
            pts = [(s * 0.5 + 18 * math.sin(y * 0.08 + t * 10) + (k - 1) * 18, y + q * 6) for q in range(6)]
            d.line(pts, fill=(255, 140, 60, int(230 * on * (1 - ph))), width=6)
    return im


def tweezers(size=220, k=0.0):
    s = size
    l = L(s, s)
    a = 0.12 * (1 - k)
    l.line([(s * 0.2, 0), (s * 0.5 - s * a, s * 0.9)], (200, 204, 214, 255), 10)
    l.line([(s * 0.8, 0), (s * 0.5 + s * a, s * 0.9)], (200, 204, 214, 255), 10)
    return l.done()


def reader(size=260, label='LECTOR'):
    key = ('reader', size, label)
    def mk():
        s = size
        l = L(s, int(s * 0.7))
        h = s * 0.7
        l.rrect([6, h * 0.2, s - 6, h - 6], 22, fill=(60, 64, 76, 255), outline=(30, 32, 40, 255), width=5)
        l.rrect([s * 0.3, h * 0.12, s * 0.7, h * 0.3], 6, fill=(20, 22, 28, 255))
        l.circle((s * 0.85, h * 0.4), 8, fill=(90, 230, 120, 255))
        l.text((s / 2, h * 0.68), label, int(s * 0.11), fill=(230, 230, 240), black=True)
        return l.done()
    return cached(key, mk)


def laptop(size=300, t=0.0, prog=0.0, photos=0):
    s = size
    l = L(s, int(s * 0.8))
    h = s * 0.8
    l.rrect([s * 0.1, 6, s * 0.9, h * 0.72], 14, fill=(40, 44, 54, 255), outline=(150, 156, 170, 255), width=5)
    l.rrect([s * 0.14, h * 0.06, s * 0.86, h * 0.66], 8, fill=(220, 236, 250, 255))
    l.poly([(0, h - 6), (s, h - 6), (s * 0.9, h * 0.74), (s * 0.1, h * 0.74)], fill=(160, 166, 180, 255))
    im = l.done()
    for k in range(min(6, photos)):
        p = photo(int(s * 0.17), k)
        im.alpha_composite(p, (int(s * 0.17 + (k % 3) * s * 0.22), int(h * 0.1 + (k // 3) * s * 0.2)))
    if prog > 0:
        d = ImageDraw.Draw(im, 'RGBA')
        d.rounded_rectangle([s * 0.18, h * 0.56, s * 0.82, h * 0.62], 6, fill=(180, 190, 205, 255))
        d.rounded_rectangle([s * 0.18, h * 0.56, s * 0.18 + s * 0.64 * prog, h * 0.62], 6, fill=(60, 200, 110, 255))
    return im


def scramble(k, t, size=300, seed=1):
    """foto partida en 4x4 cuadritos; k=0 ordenada, k=1 revuelta"""
    s = size
    base = photo(s, 3).resize((s, s))
    n = 4; q = s // n
    out = Image.new('RGBA', (int(s * 1.4), int(s * 1.4)), (0, 0, 0, 0))
    rr = np.random.default_rng(seed)
    perm = rr.permutation(n * n)
    rots = rr.integers(0, 4, n * n)
    off = (out.width - s) // 2
    for idx in range(n * n):
        i, j = idx % n, idx // n
        tile = base.crop((i * q, j * q, i * q + q, j * q + q))
        di, dj = perm[idx] % n, perm[idx] // n
        x = i * q + (di * q - i * q) * k + 30 * k * math.sin(t * 3 + idx)
        y = j * q + (dj * q - j * q) * k + 30 * k * math.cos(t * 2.6 + idx)
        tl = tile.rotate(90 * rots[idx] * k, expand=True, resample=Image.BICUBIC)
        out.alpha_composite(tl, (int(off + x), int(off + y)))
        if k > 0.3:
            d = ImageDraw.Draw(out, 'RGBA')
            d.rectangle([off + x, off + y, off + x + q, off + y + q], outline=(255, 255, 255, int(160 * k)), width=2)
    return out


def key_img(size=200, col=(250, 200, 60)):
    key = ('key', size, col)
    def mk():
        s = size
        l = L(s, int(s * 0.5))
        h = s * 0.5
        l.circle((s * 0.22, h / 2), h * 0.38, fill=col + (255,), outline=(120, 90, 10, 255), width=4)
        l.circle((s * 0.22, h / 2), h * 0.14, fill=(0, 0, 0, 0))
        l.rect([s * 0.36, h * 0.42, s * 0.95, h * 0.58], fill=col + (255,))
        l.rect([s * 0.75, h * 0.58, s * 0.82, h * 0.82], fill=col + (255,))
        l.rect([s * 0.86, h * 0.58, s * 0.92, h * 0.76], fill=col + (255,))
        im = l.done()
        d = ImageDraw.Draw(im)
        d.ellipse([s * 0.22 - h * 0.14, h / 2 - h * 0.14, s * 0.22 + h * 0.14, h / 2 + h * 0.14], fill=(0, 0, 0, 0))
        return im
    return cached(key, mk)


def padlock(size=220, open_=0.0, col=(250, 200, 60)):
    s = size
    l = L(s, int(s * 1.2))
    h = s * 1.2
    lift = h * 0.12 * open_
    l.d.arc(l.s([s * 0.24, h * 0.06 - lift, s * 0.76, h * 0.58 - lift]), 180, 360, fill=(190, 194, 206, 255), width=int(s * 0.09) * D.SS)
    l.line([(s * 0.28, h * 0.32 - lift), (s * 0.28, h * 0.46 - lift)], (190, 194, 206, 255), s * 0.09)
    if open_ < 0.5:
        l.line([(s * 0.72, h * 0.32), (s * 0.72, h * 0.46)], (190, 194, 206, 255), s * 0.09)
    l.rrect([s * 0.12, h * 0.42, s * 0.88, h * 0.95], 20, fill=col + (255,), outline=(120, 90, 10, 255), width=5)
    l.circle((s * 0.5, h * 0.62), s * 0.07, fill=(60, 40, 10, 255))
    l.rect([s * 0.47, h * 0.62, s * 0.53, h * 0.78], fill=(60, 40, 10, 255))
    return l.done()


def cpu_vault(t, size=360, key_in=1.0, pin=0.0):
    """procesador con una caja fuerte adentro; la llave vive ahí, amarrada al PIN"""
    s = size
    l = L(s, s)
    for j in range(8):
        y = s * 0.16 + j * s * 0.095
        l.rect([0, y, s * 0.1, y + s * 0.04], fill=(200, 200, 210, 255)); l.rect([s * 0.9, y, s, y + s * 0.04], fill=(200, 200, 210, 255))
        l.rect([y, 0, y + s * 0.04, s * 0.1], fill=(200, 200, 210, 255)); l.rect([y, s * 0.9, y + s * 0.04, s], fill=(200, 200, 210, 255))
    l.rrect([s * 0.08, s * 0.08, s * 0.92, s * 0.92], 20, fill=(50, 54, 66, 255), outline=(150, 156, 170, 255), width=6)
    l.text((s / 2, s * 0.2), 'PROCESADOR', int(s * 0.075), fill=(220, 224, 236), black=True)
    l.rrect([s * 0.26, s * 0.3, s * 0.74, s * 0.82], 16, fill=(30, 32, 40, 255), outline=(250, 200, 60, 255), width=5)
    l.circle((s * 0.5, s * 0.56), s * 0.12, outline=(250, 200, 60, 255), width=6)
    im = l.done()
    if key_in > 0:
        k = key_img(int(s * 0.36))
        im.alpha_composite(k, (int(s * 0.5 - k.width / 2), int(s * 0.56 - k.height / 2 - (1 - key_in) * s * 0.5)))
    if pin > 0:
        d = ImageDraw.Draw(im, 'RGBA')
        d.rounded_rectangle([s * 0.3, s * 0.72, s * 0.7, s * 0.8], 8, fill=(250, 250, 252, int(240 * pin)))
        d.text((s * 0.5, s * 0.76), '• • • •', font=S.font(int(s * 0.06), True), fill=(20, 20, 26, int(255 * pin)), anchor='mm')
    return im


def chain(cv, p0, p1, k, t, col=(200, 204, 214)):
    d = ImageDraw.Draw(cv, 'RGBA')
    n = 9
    for i in range(int(n * k)):
        u = (i + 0.5) / n
        x = p0[0] + (p1[0] - p0[0]) * u
        y = p0[1] + (p1[1] - p0[1]) * u + 18 * math.sin(u * math.pi)
        if i % 2:
            d.ellipse([x - 16, y - 9, x + 16, y + 9], outline=col + (255,), width=6)
        else:
            d.ellipse([x - 9, y - 16, x + 9, y + 16], outline=col + (255,), width=6)


def noise_screen(t, w=360, h=260):
    f = int(t * 20)
    rr = np.random.default_rng(f)
    a = (rr.random((h // 4, w // 4)) * 255).astype(np.uint8)
    im = Image.fromarray(a, 'L').resize((w, h), Image.NEAREST).convert('RGBA')
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 20, fill=255)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    ImageDraw.Draw(out).rounded_rectangle([0, 0, w - 1, h - 1], 20, outline=(200, 204, 214, 255), width=6)
    return out


def tools_row(kind, size=140):
    key = ('tool', kind, size)
    def mk():
        s = size
        l = L(s, s)
        l.rrect([4, 4, s - 4, s - 4], 24, fill=(26, 30, 40, 240), outline=(200, 210, 230, 255), width=4)
        if kind == 'conector':
            l.rrect([s * 0.25, s * 0.35, s * 0.75, s * 0.65], 8, fill=(200, 204, 214, 255))
            for i in range(5):
                l.rect([s * 0.3 + i * s * 0.09, s * 0.42, s * 0.35 + i * s * 0.09, s * 0.58], fill=(220, 180, 60, 255))
        elif kind == 'corto':
            l.poly([(s * 0.55, s * 0.15), (s * 0.3, s * 0.55), (s * 0.48, s * 0.55), (s * 0.4, s * 0.85), (s * 0.72, s * 0.42), (s * 0.54, s * 0.42)], fill=(250, 210, 60, 255))
        elif kind == 'bateria':
            l.rrect([s * 0.3, s * 0.2, s * 0.7, s * 0.85], 10, fill=(80, 200, 110, 255), outline=(20, 70, 30, 255), width=4)
            l.rect([s * 0.42, s * 0.12, s * 0.58, s * 0.2], fill=(20, 70, 30, 255))
            l.text((s * 0.5, s * 0.52), '+', int(s * 0.3), fill=(255, 255, 255), black=True)
        elif kind == 'calor':
            l.poly([(s * 0.5, s * 0.12), (s * 0.78, s * 0.55), (s * 0.68, s * 0.86), (s * 0.32, s * 0.86), (s * 0.22, s * 0.55)], fill=(250, 120, 40, 255))
            l.poly([(s * 0.5, s * 0.4), (s * 0.62, s * 0.66), (s * 0.56, s * 0.84), (s * 0.44, s * 0.84), (s * 0.38, s * 0.66)], fill=(255, 220, 80, 255))
        elif kind == 'congelador':
            for a in range(3):
                ang = a * math.pi / 3
                dx, dy = math.cos(ang) * s * 0.33, math.sin(ang) * s * 0.33
                l.line([(s / 2 - dx, s / 2 - dy), (s / 2 + dx, s / 2 + dy)], (170, 220, 255, 255), 8)
        elif kind == 'reset':
            l.d.arc(l.s([s * 0.2, s * 0.2, s * 0.8, s * 0.8]), 40, 320, fill=(255, 255, 255, 255), width=10 * D.SS)
            l.poly([(s * 0.74, s * 0.2), (s * 0.86, s * 0.4), (s * 0.64, s * 0.4)], fill=(255, 255, 255, 255))
        return l.done()
    return cached(key, mk)


def x_over(cv, x, y, r, a):
    d = ImageDraw.Draw(cv, 'RGBA')
    d.line([(x - r, y - r), (x + r, y + r)], fill=(230, 50, 50, int(255 * a)), width=14)
    d.line([(x + r, y - r), (x - r, y + r)], fill=(230, 50, 50, int(255 * a)), width=14)


def soldering(size=260, t=0.0):
    s = size
    l = L(s, int(s * 0.4))
    h = s * 0.4
    l.rrect([s * 0.45, h * 0.25, s, h * 0.75], 14, fill=(40, 120, 200, 255))
    l.rect([s * 0.15, h * 0.42, s * 0.45, h * 0.58], fill=(200, 204, 214, 255))
    l.poly([(0, h / 2), (s * 0.15, h * 0.4), (s * 0.15, h * 0.6)], fill=(200, 204, 214, 255))
    im = l.done()
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(3):
        ph = (t * 1.5 + k / 3) % 1.0
        d.ellipse([10 - 8 + 10 * math.sin(t * 7 + k), h / 2 - 30 * ph - 8, 10 + 8 + 10 * math.sin(t * 7 + k), h / 2 - 30 * ph + 8],
                  fill=(220, 220, 230, int(150 * (1 - ph))))
    return im


def otg(size=200):
    key = ('otg', size)
    def mk():
        s = size
        l = L(s, int(s * 0.5))
        h = s * 0.5
        l.rrect([0, h * 0.35, s * 0.25, h * 0.65], 6, fill=(200, 204, 214, 255))
        l.rrect([s * 0.22, h * 0.25, s * 0.6, h * 0.75], 10, fill=(40, 44, 54, 255))
        l.line([(s * 0.6, h / 2), (s * 0.72, h / 2)], (40, 44, 54, 255), 10)
        l.rrect([s * 0.72, h * 0.15, s, h * 0.85], 10, fill=(40, 44, 54, 255))
        l.rect([s * 0.78, h * 0.35, s * 0.96, h * 0.65], fill=(20, 22, 28, 255))
        l.text((s * 0.41, h * 0.5), 'OTG', int(s * 0.1), fill=(255, 255, 255), black=True)
        return l.done()
    return cached(key, mk)


def mouse(size=150, click=0.0):
    s = size
    l = L(s, int(s * 1.3))
    h = s * 1.3
    l.rrect([s * 0.15, h * 0.15, s * 0.85, h * 0.95], int(s * 0.32), fill=(230, 232, 240, 255), outline=(80, 84, 96, 255), width=5)
    l.line([(s * 0.5, h * 0.15), (s * 0.5, h * 0.45)], (80, 84, 96, 255), 4)
    if click > 0:
        l.rrect([s * 0.17, h * 0.17, s * 0.49, h * 0.44], 16, fill=(120, 200, 255, int(255 * click)))
    l.line([(s * 0.5, h * 0.15), (s * 0.5, 0)], (80, 84, 96, 255), 5)
    return l.done()


def microsd(size=130):
    key = ('sd', size)
    def mk():
        s = size
        l = L(s, int(s * 1.3))
        h = s * 1.3
        l.poly([(6, 6), (s * 0.6, 6), (s * 0.6, h * 0.16), (s - 6, h * 0.3), (s - 6, h - 6), (6, h - 6)], fill=(40, 44, 54, 255), outline=(150, 156, 170, 255), width=4)
        for i in range(7):
            l.rect([s * 0.12 + i * s * 0.1, 12, s * 0.17 + i * s * 0.1, h * 0.14], fill=(230, 190, 80, 255))
        l.text((s * 0.5, h * 0.6), 'micro', int(s * 0.16), fill=(255, 255, 255), black=True)
        l.text((s * 0.5, h * 0.78), 'SD', int(s * 0.22), fill=(250, 200, 60), black=True)
        return l.done()
    return cached(key, mk)


def cloud(size=360, check=0.0):
    s = size
    l = L(s, int(s * 0.62))
    h = s * 0.62
    col = (240, 248, 255, 255)
    for (x, y, r) in ((0.3, 0.6, 0.2), (0.5, 0.42, 0.27), (0.72, 0.58, 0.21), (0.5, 0.68, 0.22)):
        l.circle((s * x, h * y), s * r, fill=col)
    l.rect([s * 0.12, h * 0.62, s * 0.88, h * 0.88], fill=col)
    im = l.done()
    if check > 0:
        d = ImageDraw.Draw(im, 'RGBA')
        d.line([(s * 0.38, h * 0.6), (s * 0.48, h * 0.72), (s * 0.66, h * 0.44)], fill=(60, 200, 110, int(255 * check)), width=18)
    return im


def reto_card(t, w=460):
    h = 440
    l = L(w, h)
    l.rrect([4, 4, w - 4, h - 4], 26, fill=(255, 255, 255, 250), outline=(250, 180, 60, 255), width=6)
    l.text((w / 2, 52), 'RETO', 40, fill=(230, 120, 20), black=True)
    l.text((w / 2, 300), '¿BORRADO DE FÁBRICA', 30, fill=(20, 20, 26), black=True)
    l.text((w / 2, 345), '+ CHIP-OFF =', 30, fill=(20, 20, 26), black=True)
    l.text((w / 2, 392), '¿FOTOS?', 34, fill=(30, 110, 220), black=True)
    im = l.done()
    tl = tools_row('reset', 120)
    im.alpha_composite(tl, (int(w * 0.28 - 60), 110))
    sd = board_chip(t, 170, 0, True, 0.0)
    im.alpha_composite(sd, (int(w * 0.7 - 85), 130))
    d = ImageDraw.Draw(im, 'RGBA')
    q = 1 + 0.08 * math.sin(t * 6)
    d.text((w / 2, 165), '+', font=S.font(int(46 * q), True), fill=(250, 180, 60), anchor='mm')
    return im
