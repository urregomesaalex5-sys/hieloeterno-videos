# Dibujos del capítulo 12: las luces de Navidad.
# Bombillitos incandescentes, LED, la serie, el bombillito por dentro (filamento + alambrito escondido),
# el bombillito intermitente (lámina bimetálica), la cajita del controlador, barras de energía y el reto.
# Cada rótulo sale de VERIFICACION.md (códigos N#).
import math
from PIL import Image
import scene as S
import diagrams as D

WIRE_G = (34, 92, 52)          # cable verde de las series
WIRE_G_HI = (70, 150, 92)
COLS = [(255, 70, 70), (70, 220, 110), (255, 200, 60), (80, 150, 255), (255, 120, 220)]
CURR = (255, 217, 61)
GLASS = (200, 225, 245)

_c = {}
def cached(key, fn):
    if key not in _c:
        _c[key] = fn()
    return _c[key]


def _mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


# ---------------- bombillito de serie (incandescente, mini) ----------------
def bulb(col, on=1.0, h=70, removed=False):
    """bombillito visto de frente, con la punta hacia arriba; ancla = centro de la imagen (socket abajo)"""
    on = round(max(0.0, min(1.0, on)), 2)
    key = ('bulb', col, on, h, removed)
    def mk():
        w = int(h * 0.62)
        l = D.L(w, h)
        sx0, sx1 = w * 0.22, w * 0.78
        sy0 = h * 0.66
        if not removed:
            gc = _mix(_mix(col, (40, 40, 48), 0.55), _mix(col, (255, 255, 255), 0.35), on)
            l.poly([(w / 2, 2), (w * 0.86, h * 0.36), (w * 0.8, sy0 + 2), (w * 0.2, sy0 + 2), (w * 0.14, h * 0.36)],
                   fill=gc + (245,), outline=_mix(gc, (0, 0, 0), 0.4) + (255,), width=2)
            l.circle((w / 2, h * 0.38), w * 0.33, fill=gc + (255,))
            l.line([(w * 0.38, h * 0.18), (w * 0.33, h * 0.42)], (255, 255, 255, int(90 + 140 * on)), max(2, int(h / 22)))
        l.rrect([sx0, sy0, sx1, h - 2], 4, fill=WIRE_G + (255,), outline=(14, 40, 22, 255), width=2)
        l.line([(sx0 + 3, sy0 + (h - sy0) * 0.45), (sx1 - 3, sy0 + (h - sy0) * 0.45)], WIRE_G_HI + (255,), 2)
        return l.done()
    return cached(key, mk)


def bulb_glow(cv, x, y, col, on, h=70):
    if on > 0.05:
        S.glow_fast(cv, x, y - h * 0.12, h * 0.85, _mix(col, (255, 255, 255), 0.25), 0.55 * on)


def draw_bulb(cv, x, y, col, on, h=70, angle=0.0, scale=1.0, removed=False):
    bulb_glow(cv, x, y, col, on * scale, h * scale)
    S.paste_center(cv, bulb(col, on, h, removed), x, y, angle=angle, scale=scale)


def catenary(x0, y0, x1, y1, sag, n=40):
    pts = []
    for k in range(n + 1):
        u = k / n
        pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + sag * 4 * u * (1 - u)))
    return pts


def wire(l, pts, w=6):
    l.line(pts, (14, 40, 22, 255), w + 3)
    l.line(pts, WIRE_G + (255,), w)


# ---------------- LED ----------------
def led(col, on=1.0, h=150, down=False):
    """LED de 5 mm: domo + 2 patas. down=True: el domo mira hacia abajo"""
    on = round(max(0.0, min(1.0, on)), 2)
    key = ('led', col, on, h, down)
    def mk():
        w = int(h * 0.5)
        l = D.L(w, h)
        gc = _mix(_mix(col, (40, 40, 48), 0.5), _mix(col, (255, 255, 255), 0.4), on)
        dome_b = h * 0.58
        l.rrect([w * 0.16, h * 0.05, w * 0.84, dome_b], w * 0.33, fill=gc + (235,), outline=_mix(gc, (0, 0, 0), 0.4) + (255,), width=3)
        l.rect([w * 0.1, dome_b - 8, w * 0.9, dome_b + 2], fill=_mix(gc, (0, 0, 0), 0.15) + (255,))
        l.line([(w * 0.36, h * 0.12), (w * 0.3, h * 0.38)], (255, 255, 255, int(100 + 130 * on)), max(2, int(h / 30)))
        # patas (la larga es el +)
        l.line([(w * 0.36, dome_b + 2), (w * 0.36, h - 2)], (205, 210, 218, 255), max(3, int(h / 40)))
        l.line([(w * 0.64, dome_b + 2), (w * 0.64, h * 0.9)], (205, 210, 218, 255), max(3, int(h / 40)))
        im = l.done()
        return im.rotate(180) if down else im
    return cached(key, mk)


def diode_symbol(w=220, col=(255, 255, 255), dirn=1):
    """símbolo ▶| ; dirn=1 deja pasar de izquierda a derecha"""
    key = ('dsym', w, col, dirn)
    def mk():
        h = int(w * 0.5)
        l = D.L(w, h)
        cy = h / 2
        l.line([(4, cy), (w - 4, cy)], col + (255,), 6)
        tx0, tx1 = w * 0.34, w * 0.62
        l.poly([(tx0, cy - h * 0.36), (tx0, cy + h * 0.36), (tx1, cy)], fill=col + (255,))
        l.line([(tx1 + 2, cy - h * 0.38), (tx1 + 2, cy + h * 0.38)], col + (255,), 8)
        im = l.done()
        return im if dirn > 0 else im.transpose(Image.FLIP_LEFT_RIGHT)
    return cached(key, mk)


# ---------------- el bombillito por dentro (N3) ----------------
BIG_W, BIG_H = 470, 600
def bulb_inside(burnt=0.0, shunt=0.0, glow=1.0, t=0.0, flow=0.0):
    """bombillito grande en corte: dos postes, filamento arriba, alambrito (shunt) enrollado abajo.
    burnt: 0 → filamento entero, 1 → roto. shunt: resalta el alambrito. flow: cuadritos de corriente."""
    l = D.L(BIG_W, BIG_H)
    cx = BIG_W / 2
    gy = 330
    # vidrio
    gin = _mix((18, 30, 46), (255, 210, 120), 0.35 * glow * (1 - burnt))
    l.circle((cx, gy - 40), 190, fill=gin + (200,), outline=(220, 238, 255, 240), width=7)
    l.poly([(cx - 158, gy + 58), (cx + 158, gy + 58), (cx + 95, gy + 172), (cx - 95, gy + 172)], fill=gin + (200,))
    l.line([(cx - 160, gy + 60), (cx - 95, gy + 172)], (220, 238, 255, 240), 7)
    l.line([(cx + 160, gy + 60), (cx + 95, gy + 172)], (220, 238, 255, 240), 7)
    l.line([(cx - 120, gy - 150), (cx - 150, gy - 60)], (255, 255, 255, 150), 8)
    # socket
    l.rrect([cx - 110, gy + 165, cx + 110, BIG_H - 10], 14, fill=WIRE_G + (255,), outline=(14, 40, 22, 255), width=4)
    for k in range(3):
        l.line([(cx - 100, gy + 205 + k * 30), (cx + 100, gy + 205 + k * 30)], WIRE_G_HI + (255,), 3)
    # postes
    px0, px1 = cx - 70, cx + 70
    top = gy - 110
    for px in (px0, px1):
        l.line([(px, gy + 190), (px, top)], (210, 214, 222, 255), 10)
    # filamento (resorte) entre la punta de los postes
    hot = (255, 220, 120) if glow > 0.3 and burnt < 0.5 else (120, 110, 100)
    n = 9
    pts = []
    for k in range(n * 6 + 1):
        u = k / (n * 6)
        x = px0 + (px1 - px0) * u
        y = top - 8 - 16 * math.sin(u * n * 2 * math.pi)
        pts.append((x, y))
    if burnt < 0.5:
        if glow > 0.3:
            l.line(pts, (255, 250, 200, 120), 16)
        l.line(pts, hot + (255,), 7)
    else:
        mid = len(pts) // 2
        l.line(pts[:mid - 4], (140, 130, 120, 255), 7)
        l.line(pts[mid + 4:], (140, 130, 120, 255), 7)
    # alambrito escondido: enrollado sobre los postes, abajo
    sc = _mix((150, 140, 120), (255, 230, 90), shunt)
    sy = gy + 40
    l.line([(px0, sy), (px1, sy)], sc + (255,), 6 if shunt < 0.5 else 9)
    for k in range(5):
        x = px0 + 6 + k * 28
        l.circle((x, sy), 7, outline=sc + (255,), width=3)
    if shunt > 0.4:
        l.line([(px0 - 14, sy - 14), (px1 + 14, sy - 14)], (255, 240, 150, int(120 * shunt)), 16)
    # corriente
    if flow > 0:
        if burnt < 0.5:
            path = [(px0, gy + 190), (px0, top), (px1, top), (px1, gy + 190)]
        else:
            path = [(px0, gy + 190), (px0, sy), (px1, sy), (px1, gy + 190)]
        for k in range(8):
            p = D.along(path, (t * 0.6 + k / 8) % 1.0)
            l.rect([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=CURR + (int(255 * flow),))
    return l.done()


def bulb_inside_pts(cx, cy):
    """posiciones (en pantalla) del filamento y del alambrito si el bombillito grande está centrado en (cx, cy)"""
    ox, oy = cx - BIG_W / 2, cy - BIG_H / 2
    return dict(fil=(ox + BIG_W / 2, oy + 330 - 118), shunt=(ox + BIG_W / 2, oy + 330 + 40))


# ---------------- bombillito intermitente: lámina bimetálica (N4) ----------------
def blinker_inside(heat=0.0, bend=0.0, on=1.0):
    """lámina que se dobla con el calor y separa el contacto. bend 0..1 (1 = abierto)"""
    l = D.L(BIG_W, BIG_H)
    cx = BIG_W / 2
    gy = 330
    gc = _mix((18, 30, 46), (255, 170, 110), 0.45 * on)
    l.circle((cx, gy - 40), 190, fill=gc + (200,), outline=(220, 238, 255, 240), width=7)
    l.poly([(cx - 158, gy + 58), (cx + 158, gy + 58), (cx + 95, gy + 172), (cx - 95, gy + 172)], fill=gc + (200,))
    l.line([(cx - 160, gy + 60), (cx - 95, gy + 172)], (220, 238, 255, 230), 6)
    l.line([(cx + 160, gy + 60), (cx + 95, gy + 172)], (220, 238, 255, 230), 6)
    l.rrect([cx - 110, gy + 165, cx + 110, BIG_H - 10], 14, fill=WIRE_G + (255,), outline=(14, 40, 22, 255), width=4)
    px0, px1 = cx - 70, cx + 70
    top = gy - 110
    l.line([(px0, gy + 190), (px0, top - 40)], (210, 214, 222, 255), 10)
    l.line([(px1, gy + 190), (px1, top + 20)], (210, 214, 222, 255), 10)
    # contacto en el poste derecho
    l.circle((px1, top + 20), 12, fill=(240, 200, 90, 255), outline=(120, 90, 20, 255), width=3)
    # lámina: sale del poste izquierdo y llega al contacto; con el calor se curva hacia arriba
    col = _mix((110, 170, 255), (255, 80, 60), heat)
    pts = []
    for k in range(21):
        u = k / 20
        x = px0 + (px1 - px0) * u
        y0 = (top - 40) + ((top + 8) - (top - 40)) * u
        y = y0 - bend * 70 * u * u
        pts.append((x, y))
    l.line(pts, (40, 40, 48, 255), 15)
    l.line(pts, col + (255,), 10)
    l.line([(p[0], p[1] + 3) for p in pts], _mix(col, (255, 255, 255), 0.35) + (255,), 3)
    if on > 0.5:
        l.circle((px1, top + 14), 22, fill=(255, 250, 200, 140))
    return l.done()


def blink_cycle(t, t0, period=1.6):
    """(heat, bend, on) del intermitente: se calienta, se dobla y corta; se enfría y conecta"""
    if t < t0:
        return 0.0, 0.0, 1.0
    ph = ((t - t0) / period) % 1.0
    if ph < 0.45:                      # prendido: se calienta y se va doblando
        u = ph / 0.45
        return u, 0.55 * u * u, 1.0
    if ph < 0.52:                      # salta y corta
        u = (ph - 0.45) / 0.07
        return 1.0, 0.55 + 0.45 * S.ease_out(u), 0.0
    u = (ph - 0.52) / 0.48             # apagado: se enfría y vuelve
    return 1 - u, 1.0 - 1.0 * S.ease_io(u), (1.0 if u > 0.97 else 0.0)


# ---------------- cajita del controlador (N5) ----------------
def control_box(w=230, lid=0.0, chip=0.0, q=False):
    """cajita negra de 8 funciones. lid 0..1 abre la tapa y muestra el chip; q pone un '?'"""
    key = ('box', w, round(lid, 2), round(chip, 2), q)
    def mk():
        h = int(w * 0.72)
        l = D.L(w, int(h * 1.6))
        y0 = int(h * 0.6)
        l.rrect([6, y0, w - 6, y0 + h - 6], 18, fill=(30, 32, 38, 255), outline=(10, 10, 12, 255), width=4)
        if lid < 0.5:
            l.rrect([24, y0 + 20, w - 24, y0 + h - 26], 12, fill=(44, 46, 54, 255))
            l.circle((w - 52, y0 + h - 54), 16, fill=(200, 40, 40, 255), outline=(90, 10, 10, 255), width=3)
            if q:
                l.text((w / 2 - 14, y0 + h / 2 - 6), '?', int(h * 0.55), fill=(255, 220, 120), black=True, stroke=3, stroke_fill=(60, 30, 0))
        else:
            l.rrect([20, y0 + 16, w - 20, y0 + h - 22], 10, fill=(36, 110, 62, 255), outline=(20, 60, 34, 255), width=3)
            for k in range(6):
                l.line([(30, y0 + 30 + k * 14), (w - 30, y0 + 30 + k * 14)], (200, 160, 70, 160), 2)
            cg = _mix((24, 24, 28), (60, 60, 70), chip)
            l.rrect([w / 2 - 44, y0 + h / 2 - 30, w / 2 + 44, y0 + h / 2 + 22], 6, fill=cg + (255,), outline=(255, 220, 120, int(255 * chip)), width=4)
            for k in range(5):
                for sgn in (-1, 1):
                    xx = w / 2 - 34 + k * 17
                    l.line([(xx, y0 + h / 2 - 4 + sgn * 30), (xx, y0 + h / 2 - 4 + sgn * 40)], (200, 204, 212, 255), 3)
            l.text((w / 2, y0 + h / 2 - 4), 'CHIP', 22, fill=(255, 230, 150))
            # tapa abierta hacia arriba
            l.rrect([10, y0 - int(h * 0.55), w - 10, y0 - 4], 14, fill=(40, 42, 50, 255), outline=(10, 10, 12, 255), width=4)
        return l.done()
    return cached(key, mk)


# ---------------- barras de energía (N6) ----------------
def energy_bars(k_inc=1.0, k_led=1.0, w=560, h=480):
    l = D.L(w, h)
    base = h - 70
    hmax = h - 140
    for x, frac, col, k, name in ((w * 0.28, 1.0, (255, 140, 60), k_inc, 'BOMBILLITO'), (w * 0.72, 0.3, (80, 230, 130), k_led, 'LED')):
        hh = hmax * frac * k
        l.rrect([x - 70, base - hmax, x + 70, base], 14, fill=(255, 255, 255, 25), outline=(255, 255, 255, 70), width=3)
        if hh > 4:
            l.rrect([x - 62, base - hh, x + 62, base - 6], 10, fill=col + (255,))
            if hh > 30:
                l.rect([x - 52, base - hh + 8, x - 36, base - 14], fill=(255, 255, 255, 90))
        l.text((x, base + 34), name, 30, fill=(255, 255, 255), stroke=3, stroke_fill=(0, 0, 0))
    l.text((w / 2, 30), 'ENERGÍA', 30, fill=(255, 230, 150), stroke=3, stroke_fill=(0, 0, 0))
    return l.done()


# ---------------- reto (N7) ----------------
def reto_card(w=420, t=0.0):
    h = int(w * 0.95)
    l = D.L(w, h)
    l.rrect([6, 6, w - 6, h - 6], 22, fill=(24, 28, 40, 240), outline=(255, 220, 120, 255), width=5)
    l.text((w / 2, 52), '100 BOMBILLITOS', 34, fill=(255, 255, 255), black=True, stroke=2, stroke_fill=(0, 0, 0))
    im = l.done()
    for row, on in ((0, 1.0), (1, 0.0)):
        y = 130 + row * 120
        pts = catenary(30, y - 20, w - 30, y - 20, 26, 20)
        ll = D.L(w, h)
        wire(ll, pts, 4)
        im.alpha_composite(ll.done())
        for k in range(7):
            x = 50 + k * (w - 100) / 6
            yy = D.along(pts, k / 6)[1] + 21
            col = COLS[(k + row) % len(COLS)]
            S.glow_fast(im, x, yy + 6, 40, col, 0.45 * on)
            S.paste_center(im, bulb(col, on, 46), x, yy, angle=math.pi)
    return im
