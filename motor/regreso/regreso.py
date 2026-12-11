#!/usr/bin/env python3
# Video especial: el regreso (por qué estuve ausente). Vertical 1080x1920, 30 fps.
# Gancho en el segundo 0: laboratorio a oscuras y lleno de telarañas; su cara de TV se prende con
# chispazos de estática. Saluda tímido, sacude el polvo y aplaude: la lámpara parpadea y se prende.
# Guion aprobado por Edwin el 11 dic 2026, tal cual.
import math
import random
import numpy as np
from PIL import Image, ImageDraw
import scene as S
import diagrams as D
import inductor as I
import lab as LB
import char3d as C
import dead as DD
from timeline import TL, PHRASES

W, H = S.W, S.H
FPS = S.FPS
CH = C.Character()
HOME_X = 230
INTRO_X = 300
LABEL_TXT = 'ESPECIAL · EL REGRESO'

P = lambda i: TL.s(i)
E = lambda i: TL.e(i)
KW = TL.kw

# ======================= tiempos clave =======================
T_ON = 0.45                          # la cara de TV se prende (chispazos)
T_CLAP = E(0) + 0.1                  # aplaude: la lámpara parpadea y se prende
T_BONK = T_CLAP                      # (la música usa este nombre)
T_TITLE = T_CLAP
T_TITLE_FLY = P(1) + 0.9
T_WALK_HOME = P(1) + 0.2
T_CAL_SLAP = P(1) - 0.15             # se rompe el calendario
T_W_SLAP = P(2) - 0.15               # se rompen los papeles del trabajo
T_G_SLAP = P(4) - 0.15               # se rompe la cuadrícula de videos
T_DIM = P(4)                         # se apaga un poco la luz (sin saber qué hacer)
T_BRIGHT = KW(5, 'ENSEÑAR') - 0.1    # vuelve la luz
T_VOLVI = KW(5, 'VOLVÍ')
T_TR_SLAP = P(6) - 0.15              # se rompe el transistor
T_ST_SLAP = P(7) - 0.15              # se rompe la escalera
T_HUMAN = T_VOLVI                    # la música se ilumina cuando dice "volví"
T_BYE = KW(8, 'capítulos') + 0.1
T_END_SNAP = E(8) + 0.6
T_OFF = T_END_SNAP + 0.9
T_END = TL.END

CORNER = []
def corner_k(t):
    return 0.0
# ======================= utilidades =======================
EVENTS = []
def ev(t, name, gain=1.0, pan=0.0, **kw):
    EVENTS.append((t, name, gain, pan, kw))

def panx(x):
    return max(-0.8, min(0.8, (x - W / 2) / (W / 2) * 0.8))

VOICE_ENV = None
def set_voice_env(env):
    global VOICE_ENV
    VOICE_ENV = env

def mouth_at(t):
    if VOICE_ENV is not None:
        i = int(t * 100)
        if 0 <= i < len(VOICE_ENV):
            return float(VOICE_ENV[i])
        return 0.0
    for i in range(len(PHRASES)):
        if P(i) <= t <= E(i):
            return 0.35 + 0.35 * abs(math.sin(t * 17)) * abs(math.sin(t * 5.3))
    return 0.0

def speaking(t):
    for i in range(len(PHRASES)):
        if P(i) - 0.05 <= t <= E(i) + 0.05:
            return i
    return None


def expr_at(t):
    e = 'normal'
    for tt, x in EXPR:
        if t >= tt:
            e = x
    return e

def blink_at(t):
    ph = (t + 0.7) % 3.3
    if ph < 0.12:
        return math.sin(ph / 0.12 * math.pi)
    return 0.0


JUMPS = []
SPINS = []
def spin_at(t):
    for t0, d in SPINS:
        if t0 <= t <= t0 + d:
            return 2 * math.pi * S.ease_io((t - t0) / d)
    return 0.0

def jump_at(t):
    for t0, d, h in JUMPS:
        if t0 <= t <= t0 + d:
            u = (t - t0) / d
            return 4 * h * u * (1 - u), u
    return 0.0, None


# ======================= gestos =======================
def aim(pose, side, shoulder, target, maxlen=2.6):
    dx = target[0] - shoulder[0]
    dyu = -(target[1] - shoulder[1])
    L = math.hypot(dx, dyu)
    if side == 'l':
        pz = math.atan2(dx, -dyu)
        pose.larm = (0.0, 0.0, pz); pose.lelbow = 0.0
        pose.larm_len = max(1.0, min(maxlen, L / (12 * S.SCALE)))
    else:
        pz = math.atan2(-dx, -dyu)
        pose.rarm = (0.0, 0.0, pz); pose.relbow = 0.0
        pose.rarm_len = max(1.0, min(maxlen, L / (12 * S.SCALE)))

def blend_arm(pose, side, target_pose, k):
    if side == 'l':
        pose.larm = tuple(a + (b - a) * k for a, b in zip(pose.larm, target_pose.larm))
        pose.lelbow += (target_pose.lelbow - pose.lelbow) * k
        pose.larm_len += (target_pose.larm_len - pose.larm_len) * k
    else:
        pose.rarm = tuple(a + (b - a) * k for a, b in zip(pose.rarm, target_pose.rarm))
        pose.relbow += (target_pose.relbow - pose.relbow) * k
        pose.rarm_len += (target_pose.rarm_len - pose.rarm_len) * k

def shoulder_screen(x, y_feet, side, sx=1.0, sy=1.0):
    sgn = -1 if side == 'r' else 1
    return (x + sgn * 6 * S.SCALE * sx, y_feet - 22 * S.SCALE * sy)

THROW_GESTURES = []
SLAPS = []
POINTS = []
REACT_ARMS = []
GEST = []

def arm_window(pose, t, x, yf):
    for t0, t1, side, target in POINTS:
        if t0 - 0.25 <= t <= t1 + 0.3:
            k = S.ease_out(S.seg(t, t0 - 0.25, t0)) * (1 - S.ease_io(S.seg(t, t1, t1 + 0.3)))
            if t0 <= 0.0:
                k = 1 - S.ease_io(S.seg(t, t1, t1 + 0.3))
            tp = pose.copy()
            tgt = target(t) if callable(target) else target
            aim(tp, side, shoulder_screen(x, yf, side, pose.sx, pose.sy), tgt, maxlen=2.6)
            if side == 'l':
                tp.larm = (tp.larm[0], tp.larm[1], tp.larm[2])
            blend_arm(pose, side, tp, k)
    for tr, side in THROW_GESTURES:
        if tr - 0.3 <= t <= tr + 0.3:
            if t < tr - 0.12:
                u = S.seg(t, tr - 0.3, tr - 0.12)
                tp = pose.copy(); a = (-0.9 * S.ease_out(u), 0, 0.3)
            elif t < tr + 0.05:
                u = S.seg(t, tr - 0.12, tr + 0.05)
                tp = pose.copy(); a = (-0.9 + 3.1 * S.ease_out(u), 0, 0.3 + 0.4 * u)
            else:
                u = S.seg(t, tr + 0.05, tr + 0.3)
                tp = pose.copy(); a = (2.2 * (1 - S.ease_io(u)), 0, 0.7 * (1 - u))
            if side == 'l':
                tp.larm = a; tp.lelbow = 0.2; tp.larm_len = 1.15
            else:
                tp.rarm = a; tp.relbow = 0.2; tp.rarm_len = 1.15
            k = S.seg(t, tr - 0.3, tr - 0.22) * (1 - S.seg(t, tr + 0.22, tr + 0.3))
            blend_arm(pose, side, tp, k)
            pose.lean += 0.12 * math.sin(S.seg(t, tr - 0.3, tr + 0.3) * math.pi)
    for ts, side in SLAPS:
        if ts - 0.25 <= t <= ts + 0.35:
            tp = pose.copy()
            if t < ts - 0.08:
                u = S.seg(t, ts - 0.25, ts - 0.08); a = (1.2 * u, 0, -0.3 * u)
            elif t < ts + 0.06:
                u = S.seg(t, ts - 0.08, ts + 0.06); a = (1.2 + 1.3 * u, 0, -0.3 + 2.2 * S.ease_out(u))
            else:
                u = S.seg(t, ts + 0.06, ts + 0.35); a = (2.5 * (1 - u), 0, 1.9 * (1 - S.ease_io(u)))
            if side == 'l':
                tp.larm = a; tp.lelbow = 0.1; tp.larm_len = 1.35
            else:
                tp.rarm = a; tp.relbow = 0.1; tp.rarm_len = 1.35
            k = S.seg(t, ts - 0.25, ts - 0.18) * (1 - S.seg(t, ts + 0.28, ts + 0.35))
            blend_arm(pose, side, tp, k)
            pose.yaw += 0.25 * math.sin(S.seg(t, ts - 0.25, ts + 0.35) * math.pi) * (1 if side == 'l' else -1)


def pos_x(t):
    x = INTRO_X
    for a, b, x0, x1 in WALKS:
        if t >= b:
            x = x1
        elif t >= a:
            u = S.ease_io((t - a) / (b - a))
            return x0 + (x1 - x0) * u, (a, b, x0, x1)
    return x, None


# ======================= estado del personaje =======================
def char_state(t):
    p = C.Pose()
    p.expr = expr_at(t)
    p.blink = blink_at(t) if p.expr in ('normal', 'curioso', 'hablando') else 0.0
    p.mouth = mouth_at(t)
    x, walking = pos_x(t)
    yf = S.FLOOR_Y
    br = math.sin(t * 2.2)
    p.sy *= 1 + 0.008 * br; p.sx *= 1 - 0.004 * br
    p.head = (0.04 * math.sin(t * 1.3), 0.08 * math.sin(t * 0.7), 0.03 * math.sin(t * 1.1))
    p.rarm = (0.05, 0, 0.08 + 0.03 * br); p.larm = (0.05, 0, 0.08 + 0.03 * br)
    p.relbow = 0.15; p.lelbow = 0.15
    if diagram_active(t):
        ph = (t * 0.45) % 1.0
        k = S.ease_io(S.clamp((ph / 0.08) if ph < 0.3 else (0.6 - ph) / 0.08 if ph < 0.6 else 0))
        p.head = (p.head[0] - 0.12 * k, p.head[1] + 0.45 * k, p.head[2])
        p.look = (1.0 * k, -0.6 * k)
        p.lean += 0.08 * k
    si = speaking(t)
    if si is not None and walking is None and t > T_WALK_HOME + 0.8:
        # en reposo los brazos casi no se mueven (pedido de Edwin)
        env = mouth_at(t)
        g1 = math.sin(t * 1.5 + si * 1.7); g2 = math.sin(t * 1.2 + si * 0.9 + 1.3)
        p.larm = (0.14 + 0.05 * g1 * env, 0, 0.13 + 0.03 * env); p.lelbow = 0.3 + 0.08 * g1
        p.rarm = (0.14 + 0.05 * g2 * env, 0, 0.13 + 0.03 * env); p.relbow = 0.3 + 0.08 * g2
        p.head = (p.head[0] + 0.1 * env * math.sin(t * 8), p.head[1] + 0.08 * g2, p.head[2] + 0.05 * g1)
        yf -= 2 * env
        p.sy *= 1 + 0.01 * env
        p.lean += 0.03 * g1
    if t < T_WALK_HOME:
        intro_pose(p, t, x, yf)
    if walking is not None:
        a, b, x0, x1 = walking
        dist = abs(x - x0)
        phase = dist / 210.0
        amt = S.clamp(min((t - a) / 0.15, (b - t) / 0.15))
        C.walk_pose(p, phase, amt)
        d = -1 if x1 < x0 else 1
        p.yaw = d * 0.85 * S.clamp(min((t - a) / 0.2, (b - t) / 0.2))
        p.look = (d * 1.0, 0)
    jy, ju = jump_at(t)
    if ju is not None:
        yf -= jy
        if ju < 0.12:
            p.sy *= 0.9; p.sx *= 1.06
        else:
            p.sy *= 1.06; p.sx *= 0.96
        p.rknee = 0.5 * math.sin(ju * math.pi); p.lknee = 0.5 * math.sin(ju * math.pi)
    p.yaw += spin_at(t)
    scene_gestures(p, t, x, yf)
    arm_window(p, t, x, yf)
    return p, x, yf, light_at(t), 0.0


def scene_gestures(p, t, x, yf):
    for t0, d, kind in REACT_ARMS:
        if t0 - 0.1 <= t <= t0 + d + 0.15:
            k = S.seg(t, t0 - 0.1, t0 + 0.05) * (1 - S.seg(t, t0 + d, t0 + d + 0.15))
            tp = p.copy()
            if kind in ('up', 'spin'):
                tp.larm = (0.2, 0, 2.6); tp.rarm = (0.2, 0, 2.6); tp.lelbow = 0.2; tp.relbow = 0.2
                tp.larm_len = 1.15; tp.rarm_len = 1.15
                blend_arm(p, 'l', tp, k); blend_arm(p, 'r', tp, k)
            elif kind == 'thumbs':
                tp.larm = (1.4, 0, 0.6); tp.lelbow = 1.6; tp.rarm = (1.4, 0, 0.6); tp.relbow = 1.6
                blend_arm(p, 'l', tp, k); blend_arm(p, 'r', tp, k)
    for t0, d, kind in GEST:
        if t0 - 0.2 <= t <= t0 + d + 0.25:
            k = S.ease_out(S.seg(t, t0 - 0.2, t0)) * (1 - S.ease_io(S.seg(t, t0 + d, t0 + d + 0.25)))
            tp = p.copy()
            if kind == 'present':
                tp.larm = (0.85, 0, 0.95); tp.lelbow = 0.35
                blend_arm(p, 'l', tp, k)
                p.head = (p.head[0], p.head[1] + 0.35 * k, p.head[2])
            elif kind == 'open':
                tp.larm = (0.6, 0, 0.85); tp.lelbow = 0.3; tp.rarm = (0.6, 0, 0.85); tp.relbow = 0.3
                blend_arm(p, 'l', tp, k); blend_arm(p, 'r', tp, k)
            elif kind == 'count':
                tp.rarm = (1.25, 0, 0.25); tp.relbow = 1.5
                blend_arm(p, 'r', tp, k)
            elif kind == 'chin':
                tp.rarm = (1.9, 0, -0.2); tp.relbow = 2.0
                blend_arm(p, 'r', tp, k)
                p.head = (p.head[0] - 0.08 * k, p.head[1] + 0.2 * k, p.head[2] + 0.1 * k)
            elif kind == 'stop':       # mano de "alto" hacia el diagrama
                tp.larm = (1.45, 0, 1.0); tp.lelbow = 0.9
                blend_arm(p, 'l', tp, k)
                p.lean -= 0.06 * k
            elif kind == 'shade':      # mano de visera (¡qué luz!)
                tp.rarm = (2.3, 0, -0.55); tp.relbow = 1.6
                blend_arm(p, 'r', tp, k)
                p.head = (p.head[0] + 0.12 * k, p.head[1], p.head[2])
            elif kind == 'ears':       # se tapa los oídos (¡CLIC!)
                tp.larm = (1.2, 0, 1.3); tp.lelbow = 2.2; tp.rarm = (1.2, 0, 1.3); tp.relbow = 2.2
                blend_arm(p, 'l', tp, k); blend_arm(p, 'r', tp, k)
                p.sy *= 1 - 0.04 * k
            elif kind == 'laugh':      # se agarra la barriga de la risa
                tp.larm = (0.9, 0, -0.5); tp.lelbow = 1.5; tp.rarm = (0.9, 0, -0.5); tp.relbow = 1.5
                blend_arm(p, 'l', tp, k); blend_arm(p, 'r', tp, k)
                p.lean += 0.05 * k * math.sin(t * 22)
                p.head = (p.head[0] - 0.15 * k, p.head[1], p.head[2] + 0.06 * k * math.sin(t * 18))
            elif kind == 'chest':      # manos al pecho (gracias)
                tp.larm = (1.6, 0, -0.35); tp.lelbow = 1.9; tp.rarm = (1.6, 0, -0.35); tp.relbow = 1.9
                blend_arm(p, 'l', tp, k); blend_arm(p, 'r', tp, k)
    # despedida
    a = T_BYE
    if a <= t < T_END_SNAP - 0.35:
        k = S.seg(t, a, a + 0.2)
        tp = p.copy(); tp.larm = (0.1, 0, 2.5 + 0.35 * math.sin((t - a) * 13)); tp.lelbow = 0.4; tp.larm_len = 1.2
        blend_arm(p, 'l', tp, k)
    if T_END_SNAP - 0.35 <= t < T_END_SNAP + 0.6:
        u = S.ease_out(S.seg(t, T_END_SNAP - 0.35, T_END_SNAP - 0.05)) * (1 - S.seg(t, T_END_SNAP + 0.3, T_END_SNAP + 0.6))
        tp = p.copy(); tp.rarm = (0.3, 0, 2.6); tp.relbow = 0.5
        blend_arm(p, 'r', tp, u)


SHAKES = []
def shake_at(t):
    dx = dy = 0.0
    for t0, d, amp in SHAKES:
        if t0 <= t < t0 + d:
            u = (t - t0) / d
            a = amp * (1 - u)
            dx += a * math.sin(t * 91); dy += a * math.cos(t * 77)
    return int(dx), int(dy)


# ======================= lanzamientos y manotazos =======================
THROWS = []
def add_throw(t0, target, img_fn, side='l', dur=0.45, arc=180, spin=1.0, land_sfx='block', pitch=1.0):
    THROWS.append(dict(t0=t0, dur=dur, target=target, img_fn=img_fn, side=side, arc=arc, spin=spin))
    THROW_GESTURES.append((t0, side))
    ev(t0, 'whoosh', 0.35, panx(target[0]))
    if land_sfx == 'block':
        ev(t0 + dur, 'block', 0.55, panx(target[0]), pitch=pitch)
    elif land_sfx == 'pop':
        ev(t0 + dur, 'pop', 0.5, panx(target[0]))
    return THROWS[-1]

_hand_cache = {}
def hand_pos(t, side):
    key = (round(t, 3), side)
    if key in _hand_cache:
        return _hand_cache[key]
    p, x, yf, _, _ = char_state(t)
    CH.build(p, None)
    pt = CH.points[side + 'hand']
    res = (x + pt[0] * S.SCALE, yf - pt[1] * S.SCALE)
    _hand_cache[key] = res
    return res

def throw_state(th, t):
    if t < th['t0']:
        return None
    u = (t - th['t0']) / th['dur']
    if u < 1:
        st = hand_pos(th['t0'], th['side'])
        tg = th['target']
        k = S.ease_out(u) * 0.6 + u * 0.4
        x = st[0] + (tg[0] - st[0]) * k
        y = st[1] + (tg[1] - st[1]) * k - th['arc'] * math.sin(math.pi * u)
        ang = (1 - k) * th['spin'] * 2 * math.pi
        sc = 0.35 + 0.65 * S.ease_out(u)
        return ('fly', x, y, ang, sc)
    v = t - th['t0'] - th['dur']
    j = S.jelly(v, 3.0, 6.0)
    return ('land', 1 + 0.18 * j, 1 - 0.18 * j)

def draw_thrown(canvas, th, t, place_fn, img_now=None):
    st = throw_state(th, t)
    if st is None:
        return None
    if st[0] == 'fly':
        img = img_now if img_now is not None else th['img_fn'](t)
        S.paste_center(canvas, img, st[1], st[2], scale=st[4], angle=st[3])
        S.speed_lines(canvas, st[1] - 30, st[2] + 20, st[1] - 120, st[2] + 60, n=3, color=(255, 255, 255, 90), width=3, seed=int(th['t0'] * 10))
    else:
        place_fn(canvas, st[1], st[2])
    return st


def curr_squares(l, pts, t, n, speed, on, oy=0, col=None, size=8):
    col = col or D.CURR
    for k in range(n):
        p = D.along(pts, (t * speed + k / n) % 1.0)
        l.rect([p[0] - size, p[1] - oy - size, p[0] + size, p[1] - oy + size], fill=col + (int(255 * on),))


def capture(fn, t, y0, y1):
    tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fn(tmp, t, at=True)
    return tmp.crop((0, y0, W, y1))

_cap_cache = {}
def shattered(cv, fn, ts, t, seed, y0=230, y1=1030):
    key = (fn, ts)
    if key not in _cap_cache:
        _cap_cache[key] = capture(fn, ts - 0.01, y0, y1)
    D.shatter(cv, _cap_cache[key], 0, y0, t - ts, seed=seed, tile=64, push=(300, -100))

def add_slap(ts):
    SLAPS.append((ts, 'l'))
    ev(ts, 'whoosh', 0.5, 0.2); ev(ts + 0.05, 'crumble', 0.7, 0.2)

def pop_in(t, t0, d=0.3):
    return S.ease_back(S.seg(t, t0, t0 + d))

def wire(l, pts, col=I.WIRE, w=7):
    l.line(pts, col + (255,), w)


# ======================= título (en pantalla desde el cuadro 0) =======================
_tc = {}
_stc = {}
def stamp_img(txt, size=40, col=(230, 60, 60)):
    key = (txt, size, col)
    if key not in _stc:
        f = S.font(size)
        w, h, b = S.text_size(txt, f)
        l = D.L(w + 60, size + 50)
        l.rrect([8, 8, w + 52, size + 42], 10, fill=(255, 255, 255, 50), outline=col + (255,), width=6)
        l.text(((w + 60) / 2, (size + 50) / 2), txt, size, fill=col)
        _stc[key] = l.done()
    return _stc[key]


def burst(txt, size=70, col=(255, 230, 90)):
    """rótulo de cómic (¡CLIC!) con estrella detrás"""
    key = ('burst', txt, size, col)
    if key not in _stc:
        f = S.font(size, True)
        w, h, b = S.text_size(txt, f)
        R0 = max(w, size) * 0.75 + 30
        l = D.L(int(R0 * 2 + 10), int(R0 * 2 + 10))
        c = (l.w / 2, l.h / 2)
        pts = []
        for k in range(24):
            r = R0 if k % 2 == 0 else R0 * 0.72
            a = k * math.pi / 12
            pts.append((c[0] + r * math.cos(a), c[1] + r * 0.62 * math.sin(a)))
        l.poly(pts, fill=(255, 255, 255, 235), outline=(30, 30, 36, 255), width=6)
        l.text(c, txt, size, fill=(225, 40, 40), black=True, stroke=3, stroke_fill=(60, 10, 10))
        _stc[key] = l.done()
    return _stc[key]


CLIP = (0, 228, 1080, 1075)
def paste_clipped(cv, img, x, y, box=CLIP, **kw):
    """pega una imagen recortada a la ventana del laboratorio (para los planos cercanos)"""
    tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    S.paste_center(tmp, img, x, y, **kw)
    cv.alpha_composite(tmp.crop(box), (box[0], box[1]))


def lbl(cv, txt, x, y, a, col=(255, 255, 255), size=24):
    if a > 0.01:
        S.paste_center(cv, D.label(txt, size, fill=col), x, y, scale=a)




def fade_win(t, a, b, din=0.3, dout=0.3):
    """aparece en a (con rebote) y se va en b (se encoge)"""
    if t < a or t > b + dout:
        return 0.0
    return S.ease_back(S.seg(t, a, a + din)) * (1 - S.ease_in(S.seg(t, b, b + dout)))




# ======================= dibujos propios =======================
_dc = {}
def cached(key, fn):
    if key not in _dc:
        _dc[key] = fn()
    return _dc[key]

def calendar(page, w=300):
    """calendario de taco: la hoja de encima lleva un número de días"""
    def mk(n):
        h = int(w * 1.1)
        l = D.L(w, h)
        l.rrect([6, 26, w - 6, h - 6], 18, fill=(245, 245, 240, 255), outline=(60, 60, 70, 255), width=5)
        l.rrect([6, 26, w - 6, 110], 18, fill=(220, 60, 60, 255))
        l.rect([6, 80, w - 6, 110], fill=(220, 60, 60, 255))
        for x in (w * 0.3, w * 0.7):
            l.rrect([x - 9, 6, x + 9, 52], 8, fill=(90, 90, 100, 255))
        l.text((w / 2, 68), 'DÍAS SIN VIDEO', 26, fill=(255, 255, 255), black=True)
        l.text((w / 2, (110 + h) / 2 + 6), str(n), int(w * 0.36), fill=(40, 40, 50), black=True)
        return l.done()
    return cached(('cal', page, w), lambda: mk(page))

def wall_clock(t, spin, r=120):
    l = D.L(2 * r + 20, 2 * r + 20)
    c = (r + 10, r + 10)
    l.circle(c, r, fill=(250, 248, 240, 255), outline=(60, 60, 70, 255), width=8)
    for k in range(12):
        a = k * math.pi / 6
        l.line([(c[0] + (r - 14) * math.sin(a), c[1] - (r - 14) * math.cos(a)),
                (c[0] + (r - 30) * math.sin(a), c[1] - (r - 30) * math.cos(a))], (60, 60, 70, 255), 5)
    am = spin * 9.0; ah = spin * 0.75
    l.line([c, (c[0] + (r - 40) * math.sin(am), c[1] - (r - 40) * math.cos(am))], (40, 40, 50, 255), 7)
    l.line([c, (c[0] + (r - 70) * math.sin(ah), c[1] - (r - 70) * math.cos(ah))], (220, 60, 60, 255), 10)
    l.circle(c, 10, fill=(40, 40, 50, 255))
    return l.done()

def paper(w=180):
    def mk():
        h = int(w * 0.32)
        l = D.L(w + 8, h + 8)
        l.rrect([4, 4, w + 4, h + 4], 6, fill=(250, 250, 252, 255), outline=(120, 130, 150, 255), width=3)
        for k in range(2):
            l.rect([20, 16 + k * 18, w - 20 - 30 * k, 24 + k * 18], fill=(150, 160, 180, 255))
        return l.done()
    return cached(('paper', w), mk)

def video_card(kind='ia', w=200):
    """tarjeta de video: 'ia' (igualita a las demás) o 'nuevo' (la distinta)"""
    def mk():
        h = int(w * 1.45)
        l = D.L(w + 10, h + 10)
        if kind == 'nuevo':
            l.rrect([5, 5, w + 5, h + 5], 18, fill=(255, 214, 80, 255), outline=(150, 80, 10, 255), width=6)
            c = (w / 2 + 5, h / 2 - 10)
            pts = []
            for k in range(10):
                rr = w * 0.3 if k % 2 == 0 else w * 0.13
                a = -math.pi / 2 + k * math.pi / 5
                pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
            l.poly(pts, fill=(255, 255, 255, 255), outline=(150, 80, 10, 255), width=4)
            l.text((w / 2 + 5, h - 40), '¿DISTINTO?', int(w * 0.14), fill=(120, 50, 0), black=True)
        else:
            l.rrect([5, 5, w + 5, h + 5], 18, fill=(40, 44, 56, 255), outline=(150, 160, 190, 255), width=5)
            l.rrect([20, 20, w - 10, h * 0.62], 10, fill=(70, 80, 110, 255))
            c = (w / 2 + 5, h * 0.33 + 10)
            l.poly([(c[0] - 22, c[1] - 28), (c[0] - 22, c[1] + 28), (c[0] + 30, c[1])], fill=(255, 255, 255, 255))
            l.rect([22, h * 0.7, w - 20, h * 0.7 + 12], fill=(140, 150, 175, 255))
            l.rect([22, h * 0.7 + 26, w - 60, h * 0.7 + 38], fill=(140, 150, 175, 255))
            l.rrect([w - 70, h - 46, w - 6, h - 6], 10, fill=(40, 90, 220, 255))
            l.text((w - 38, h - 26), 'IA', int(w * 0.12), fill=(255, 255, 255), black=True)
        return l.done()
    return cached(('card', kind, w), mk)

def heart(size=90):
    def mk():
        l = D.L(size + 10, size + 10)
        r = size / 4
        cx, cy = (size + 10) / 2, (size + 10) / 2 - r * 0.3
        l.circle((cx - r, cy), r, fill=(230, 30, 60, 255))
        l.circle((cx + r, cy), r, fill=(230, 30, 60, 255))
        l.poly([(cx - 2 * r, cy + r * 0.3), (cx + 2 * r, cy + r * 0.3), (cx, cy + 2.2 * r)], fill=(230, 30, 60, 255))
        return l.done()
    return cached(('heart', size), mk)

def qmark(size=90, col=(255, 230, 120)):
    def mk():
        l = D.L(size + 20, size + 30)
        l.text(((size + 20) / 2, (size + 30) / 2), '?', size, fill=col, black=True, stroke=4, stroke_fill=(40, 30, 10))
        return l.done()
    return cached(('q', size, col), mk)

def cobweb(r=160, flip=False):
    def mk():
        l = D.L(r + 10, r + 10)
        col = (220, 220, 230, 150)
        for k in range(6):
            a = k * (math.pi / 2) / 5
            l.line([(0, 0), (r * math.cos(a), r * math.sin(a))], col, 2)
        for j in range(1, 5):
            rr = r * j / 5
            pts = [(rr * math.cos(k * (math.pi / 2) / 5) * (0.92 if k % 2 else 1), rr * math.sin(k * (math.pi / 2) / 5) * (0.92 if k % 2 else 1)) for k in range(6)]
            l.line(pts, col, 2)
        im = l.done()
        return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    return cached(('web', r, flip), mk)


# ======================= expresiones =======================
EXPR = [
    (0.0, 'apagado'), (T_ON, 'normal'), (T_ON + 0.08, 'apagado'), (T_ON + 0.18, 'normal'), (T_ON + 0.25, 'apagado'),
    (T_ON + 0.4, 'curioso'),
    (KW(0, 'Hola'), 'feliz'), (KW(0, 'Sé'), 'pensando'), (KW(0, 'tiempo'), 'sorpresa'), (KW(0, 'aparecer'), 'pensando'),
    (T_CLAP, 'feliz'),
    (P(1), 'curioso'), (KW(1, 'TRABAJO'), 'sorpresa'), (KW(1, 'ocupado'), 'mareado'),
    (P(2), 'guino'), (KW(2, 'videos'), 'curioso'), (KW(2, 'GUSTA'), 'corazon'), (KW(2, 'pero'), 'pensando'),
    (KW(2, 'RARO'), 'curioso'),
    (P(3), 'sorpresa'), (KW(3, 'quería'), 'pensando'), (KW(3, 'DISTINTO'), 'feliz'),
    (P(4), 'pensando'),
    (P(5), 'curioso'), (KW(5, 'ENSEÑAR'), 'corazon'), (KW(5, 'Así'), 'feliz'),
    (P(6), 'pensando'), (KW(6, 'mentir'), 'guino'), (KW(6, 'Pero'), 'feliz'),
    (P(7), 'feliz'), (KW(7, 'qué'), 'curioso'), (KW(7, 'DIFERENTE'), 'sorpresa'), (KW(7, 'Los'), 'feliz'),
    (P(8), 'guino'), (KW(8, 'VOLVIERON'), 'feliz'), (T_BYE, 'corazon'),
    (T_END_SNAP + 0.3, 'feliz'), (T_OFF - 0.05, 'apagado'),
]
def expr_at(t):
    e = 'normal'
    for tt, x in EXPR:
        if t >= tt:
            e = x
    return e


# ======================= caminatas =======================
WALKS = []
def setup_walks():
    plan = [
        (T_WALK_HOME, HOME_X, 0.5),
        (P(4) + 0.2, 380, 0.9), (KW(4, 'saber'), 300, 0.7),
        (P(7) + 0.1, HOME_X, 0.45),
    ]
    x = INTRO_X
    for t0, x1, d in plan:
        WALKS.append((t0, t0 + d, x, x1))
        n = max(2, int(abs(x1 - x) / 60))
        for k in range(n):
            ev(t0 + 0.1 + k * (d - 0.2) / max(1, n - 1), 'step', 0.4, panx(x + (x1 - x) * k / max(1, n - 1)), heavy=0.75)
        x = x1


def intro_pose(p, t, x, yf):
    if t < P(0):
        # recién encendido: se despereza un poco
        p.head = (p.head[0] - 0.1 * S.seg(t, T_ON, T_ON + 0.6), p.head[1], p.head[2])
        p.sy *= 1 - 0.03 * (1 - S.seg(t, T_ON, T_ON + 0.5))
    elif t < KW(0, 'Sé'):
        # saludo tímido con la mano
        a = KW(0, 'Hola')
        k = S.seg(t, a - 0.1, a + 0.15) * (1 - S.seg(t, KW(0, 'Sé') - 0.3, KW(0, 'Sé')))
        tp = p.copy(); tp.larm = (0.1, 0, 2.1 + 0.25 * math.sin((t - a) * 9)); tp.lelbow = 0.6; tp.larm_len = 1.1
        blend_arm(p, 'l', tp, k)
        p.head = (p.head[0] - 0.08 * k, p.head[1], p.head[2] + 0.08 * k)
    elif t < T_CLAP + 0.4:
        # se rasca la cabeza (pena) y luego aplaude
        k = S.seg(t, KW(0, 'Sé') - 0.1, KW(0, 'Sé') + 0.2) * (1 - S.seg(t, T_CLAP - 0.4, T_CLAP - 0.25))
        tp = p.copy(); tp.rarm = (2.6, 0, -0.5 + 0.12 * math.sin(t * 18)); tp.relbow = 2.1
        blend_arm(p, 'r', tp, k)
        if t >= T_CLAP - 0.3:
            u = S.seg(t, T_CLAP - 0.3, T_CLAP) * (1 - S.seg(t, T_CLAP + 0.1, T_CLAP + 0.4))
            tp = p.copy(); tp.larm = (1.5, 0, 0.55); tp.rarm = (1.5, 0, 0.55); tp.lelbow = 0.4; tp.relbow = 0.4
            blend_arm(p, 'l', tp, u); blend_arm(p, 'r', tp, u)
    if t >= T_CLAP:
        j = S.jelly(t - T_CLAP, 3.0, 4.0)
        p.sx *= 1 + 0.04 * j; p.sy *= 1 - 0.04 * j


def diagram_active(t):
    return (P(3) + 0.3 <= t < P(4) - 0.3) or (P(7) + 0.5 <= t < P(8) - 0.2)


def light_at(t):
    if t > T_END_SNAP + 0.05:
        return 1.0 + 0.6 * math.exp(-(t - T_END_SNAP) * 6)
    if t < T_CLAP:
        return 0.13
    if t < T_CLAP + 0.45:
        u = t - T_CLAP
        return 0.13 + 0.87 * (1.0 if int(u * 22) % 3 != 1 else 0.25)
    if T_DIM <= t < T_BRIGHT + 0.3:
        return 1.0 - 0.38 * S.ease_io(S.seg(t, T_DIM, T_DIM + 0.6)) * (1 - S.ease_out(S.seg(t, T_BRIGHT, T_BRIGHT + 0.3)))
    return 1.0


# ======================= título =======================
_tc = {}
def title_imgs():
    if not _tc:
        _tc['a'] = S.fancy_text('¡VOLVÍ!', 150, top=(255, 230, 120), bot=(255, 120, 30), outline=(70, 25, 5))
    return _tc

def setup_title():
    ev(T_CLAP + 0.15, 'block', 0.5, 0.0, pitch=1.1)
    ev(T_TITLE_FLY, 'whoosh', 0.4, 0.0)

def draw_title(cv, t):
    if t < T_CLAP + 0.1 or t > T_TITLE_FLY + 0.5:
        return
    TI = title_imgs()
    fly = S.ease_in(S.seg(t, T_TITLE_FLY, T_TITLE_FLY + 0.45))
    pop = S.ease_back(S.seg(t, T_CLAP + 0.1, T_CLAP + 0.45))
    y = 470 + (S.ROOM_T + 46 - 470) * fly
    S.paste_center(cv, TI['a'], 560, y, scale=pop * (1 - 0.75 * fly), alpha=1 - fly * 0.9)


# ======================= escena 0: polvo, telarañas y el calendario =======================
Z = {}
CAL_C = (720, 640)
DUST = [(random.Random(k).uniform(80, 1000), random.Random(k + 99).uniform(260, 1300), random.Random(k + 7).uniform(0.3, 1)) for k in range(40)]
def setup_0():
    ev(T_ON, 'zap', 0.5, panx(INTRO_X)); ev(T_ON + 0.18, 'click', 0.3, panx(INTRO_X))
    Z['cal'] = KW(0, 'tiempo') - 0.25
    ev(Z['cal'], 'whoosh', 0.35, panx(CAL_C[0])); ev(Z['cal'] + 0.3, 'block', 0.45, panx(CAL_C[0]))
    for k in range(10):
        ev(Z['cal'] + 0.45 + k * 0.1, 'tink', 0.12, panx(CAL_C[0]), f=2600 + 120 * k)
    ev(T_CLAP - 0.05, 'snap', 0.9, panx(HOME_X))
    ev(T_CLAP + 0.02, 'switch', 0.6, 0.0)
    for k in range(3):
        ev(T_CLAP + 0.05 + k * 0.13, 'hum', 0.15, 0.0, dur=0.08, f=110)
    add_slap(T_CAL_SLAP)

def cal_page(t):
    u = S.seg(t, Z['cal'] + 0.45, Z['cal'] + 1.45)
    return [1, 3, 6, 9, 13, 17, 20, 24, 27, 30, 33][int(u * 10)]

def draw_0(cv, t, at=None):
    # telarañas y polvo mientras está oscuro (se las lleva la luz)
    if t < T_CLAP + 0.6:
        a = 1 - S.seg(t, T_CLAP, T_CLAP + 0.6)
        S.paste_center(cv, cobweb(200), 100, S.ROOM_T + 100, alpha=a)
        S.paste_center(cv, cobweb(200, True), W - 100, S.ROOM_T + 100, alpha=a)
        d = ImageDraw.Draw(cv, 'RGBA')
        for x0, y0, s in DUST:
            x = x0 + 30 * math.sin(t * 0.6 * s + x0); y = y0 - (t * 18 * s) % 300
            d.ellipse([x - 2 * s - 1, y - 2 * s - 1, x + 2 * s + 1, y + 2 * s + 1], fill=(230, 230, 210, int(120 * a * s)))
    if t < Z['cal'] or t > T_CAL_SLAP + 1.0:
        return
    if t >= T_CAL_SLAP and at is None:
        shattered(cv, draw_0, T_CAL_SLAP, t, 3)
        return
    k = S.bounce_out(S.seg(t, Z['cal'], Z['cal'] + 0.35))
    S.paste_center(cv, calendar(cal_page(t)), CAL_C[0], CAL_C[1] - 700 * (1 - k))


# ======================= escena 1: el trabajo (reloj y papeles) =======================
W1 = {}
CLK_C = (800, 470)
PILE_X = 640
def setup_1():
    W1['clk'] = KW(1, 'verdad') - 0.1
    W1['pap'] = KW(1, 'TRABAJO') - 0.1
    W1['n'] = 9
    add_throw(W1['clk'], CLK_C, lambda t: wall_clock(t, 0), side='l', dur=0.4)
    for k in range(W1['n']):
        tk = W1['pap'] + k * 0.17
        ev(tk, 'roll', 0.18, panx(PILE_X), dur=0.2)
        ev(tk + 0.12, 'thud', 0.25, panx(PILE_X))
    REACT_ARMS.append((KW(1, 'ocupado') - 0.05, 0.6, 'up'))
    add_slap(T_W_SLAP)

def spin_of(t):
    a = W1['clk'] + 0.4
    if t < a:
        return 0.0
    u = t - a
    return u * 1.2 + max(0, t - W1['pap']) ** 2 * 3.0

def draw_1(cv, t, at=None):
    if t < W1['clk'] or t > T_W_SLAP + 1.0:
        return
    if t >= T_W_SLAP and at is None:
        shattered(cv, draw_1, T_W_SLAP, t, 5, y0=230, y1=1200)
        return
    th = THROWS_1[0]
    def place(c, sx, sy):
        S.paste_center(c, wall_clock(t, spin_of(t)), CLK_C[0], CLK_C[1], sx=sx, sy=sy)
    draw_thrown(cv, th, t, place, img_now=wall_clock(t, 0))
    # torre de papeles que crece y se tambalea
    for k in range(W1['n']):
        tk = W1['pap'] + k * 0.17
        if t < tk:
            break
        u = S.seg(t, tk, tk + 0.15)
        y = 1110 - k * 64
        sway = 0.04 * k * math.sin(t * 5) * S.seg(t, W1['pap'] + 1.0, W1['pap'] + 1.4)
        x = PILE_X + 30 * math.sin(k * 1.7) + y * 0 + sway * (1110 - y) * 0.6
        S.paste_center(cv, paper(220), x, y - 400 * (1 - S.ease_out(u)), angle=(k % 3 - 1) * 0.05 + sway * 0.5)


# ======================= escena 2-3: videos con IA =======================
V2 = {}
CARD_C = (690, 600)
GRID_C = [(470 + 210 * (k % 3), 400 + 300 * (k // 3)) for k in range(6)]
def setup_2():
    V2['card'] = KW(2, 'confieso') - 0.1
    V2['heart'] = KW(2, 'GUSTA')
    V2['raro'] = KW(2, 'RARO')
    add_throw(V2['card'], CARD_C, lambda t: video_card('ia', 260), side='l', dur=0.45)
    ev(V2['heart'], 'pop', 0.5, panx(CARD_C[0]), f0=700, f1=1500)
    ev(V2['raro'], 'boing', 0.35, panx(CARD_C[0]), f0=420, f1=200)
    GEST.append((V2['heart'] - 0.1, 0.7, 'chest'))
    GEST.append((V2['raro'] - 0.1, 0.9, 'chin'))
    # la tarjeta se multiplica
    V2['mult'] = KW(3, 'MUCHÍSIMO') - 0.1
    for k in range(6):
        ev(V2['mult'] + k * 0.12, 'pop', 0.3, panx(GRID_C[k][0]), f0=500 + 40 * k, f1=1100 + 60 * k)
    V2['dist'] = KW(3, 'DISTINTO') - 0.15
    ev(V2['dist'], 'chime', 0.4, panx(GRID_C[4][0]))
    POINTS.append((V2['dist'], V2['dist'] + 0.9, 'l', (GRID_C[4][0] - 90, GRID_C[4][1])))
    JUMPS.append((KW(3, 'MUCHÍSIMO') + 0.05, 0.4, 40))
    add_slap(T_G_SLAP)

def draw_2(cv, t, at=None):
    if t < V2['card'] or t > T_G_SLAP + 1.0:
        return
    if t >= T_G_SLAP and at is None:
        shattered(cv, draw_2, T_G_SLAP, t, 11, y0=230, y1=1100)
        return
    out = S.ease_in(S.seg(t, V2['mult'] - 0.2, V2['mult'] + 0.1))
    if out < 1:
        th = THROWS_2[0]
        def place(c, sx, sy):
            S.paste_center(c, video_card('ia', 260), CARD_C[0], CARD_C[1], sx=sx * (1 - out), sy=sy * (1 - out))
        draw_thrown(cv, th, t, place)
        if t >= V2['heart'] and out < 1:
            u = t - V2['heart']
            S.paste_center(cv, heart(110), CARD_C[0] + 120, CARD_C[1] - 220 - 40 * u, scale=S.ease_back(S.seg(u, 0, 0.3)) * (1 - S.seg(t, V2['raro'] - 0.2, V2['raro'])))
        if t >= V2['raro'] and out < 1:
            S.paste_center(cv, qmark(130), CARD_C[0] + 130, CARD_C[1] - 230, scale=S.ease_back(S.seg(t, V2['raro'], V2['raro'] + 0.3)) * (1 - out), angle=0.12 * math.sin(t * 4))
    for k in range(6):
        tk = V2['mult'] + k * 0.12
        if t < tk:
            continue
        s = S.ease_back(S.seg(t, tk, tk + 0.3))
        kind = 'ia'
        if k == 4 and t >= V2['dist']:
            kind = 'nuevo'
            flip = S.seg(t, V2['dist'], V2['dist'] + 0.25)
            sx = abs(math.cos(math.pi * flip))
            kind = 'ia' if flip < 0.5 else 'nuevo'
            gx, gy = GRID_C[k]
            if flip >= 0.5:
                S.glow_fast(cv, gx, gy, 150, (255, 220, 120), 0.6)
                for j in range(4):
                    a = t * 2 + j * math.pi / 2
                    S.paste_center(cv, DD.sparkle(36), gx + 120 * math.cos(a), gy + 160 * math.sin(a), scale=0.7 + 0.3 * math.sin(t * 7 + j))
            S.paste_center(cv, video_card(kind, 180), gx, gy, sx=s * max(0.05, sx), sy=s * (1 + 0.1 * S.jelly(t - V2['dist'] - 0.25, 3, 5) if flip >= 1 else s))
            continue
        bob = 6 * math.sin(t * 3 + k)
        S.paste_center(cv, video_card(kind, 180), GRID_C[k][0], GRID_C[k][1] + bob, scale=s)


# ======================= escena 4: sin saber qué hacer =======================
Q4 = {}
def setup_4():
    Q4['t'] = [P(4) + 0.2 + 0.35 * k for k in range(5)]
    for k, tk in enumerate(Q4['t']):
        ev(tk, 'pop', 0.25, panx(300 + 140 * (k % 3 - 1)), f0=300 + 60 * k, f1=700)
    GEST.append((KW(4, 'saber') + 0.3, 1.2, 'chin'))

def draw_4(cv, t):
    if t < P(4) or t > P(5) + 0.4:
        return
    out = S.seg(t, P(5) - 0.1, P(5) + 0.3)
    x, _ = pos_x(t)
    for k, tk in enumerate(Q4['t']):
        if t < tk:
            continue
        u = t - tk
        qx = x + (-230, 210, -150, 260, 30)[k] + 18 * math.sin(u * 2 + k)
        qy = S.FLOOR_Y - 640 - 50 * u - (0, 90, 220, 260, 120)[k]
        S.paste_center(cv, qmark(70 + 14 * (k % 3), (200, 210, 230)), qx, qy, scale=S.ease_back(S.seg(u, 0, 0.3)) * (1 - S.ease_in(out)), angle=0.15 * math.sin(t * 3 + k))


# ======================= escena 5: extrañaba enseñar → volví =======================
F5 = {}
TR_C = (700, 560)
def setup_5():
    F5['tr'] = KW(5, 'ENSEÑAR') - 0.4
    add_throw(F5['tr'], TR_C, lambda t: DD.transistor(150), side='l', dur=0.4)
    ev(T_BRIGHT, 'chime', 0.45, panx(TR_C[0]))
    JUMPS.append((T_VOLVI - 0.05, 0.55, 85))
    REACT_ARMS.append((T_VOLVI - 0.05, 0.55, 'up'))
    ev(T_VOLVI + 0.5, 'step', 0.5, 0.0, heavy=1.0)
    ev(T_VOLVI, 'pop', 0.5, 0.3, f0=500, f1=1600)
    add_slap(T_TR_SLAP)

def draw_5(cv, t, at=None):
    if t < F5['tr'] or t > T_TR_SLAP + 1.0:
        return
    if t >= T_TR_SLAP and at is None:
        shattered(cv, draw_5, T_TR_SLAP, t, 13)
        return
    th = THROWS_5[0]
    def place(c, sx, sy):
        if t >= T_BRIGHT:
            S.glow_fast(c, TR_C[0], TR_C[1], 190, (255, 230, 140), 0.7 * S.seg(t, T_BRIGHT, T_BRIGHT + 0.3))
        S.paste_center(c, DD.transistor(150), TR_C[0], TR_C[1] + 8 * math.sin(t * 3), sx=sx * 1.6, sy=sy * 1.6)
    draw_thrown(cv, th, t, place)
    if t >= T_VOLVI:
        S.paste_center(cv, burst('¡VOLVÍ!', 80), 720, 330, scale=S.ease_back(S.seg(t, T_VOLVI, T_VOLVI + 0.3)), angle=0.08 * math.sin(t * 5))


# ======================= escena 6: poco a poco (escalera de bloques) =======================
ST = {}
STEP_W = 120
STEPS = [(560 + STEP_W * c, h) for c, h in enumerate((1, 2, 3, 4))]
def setup_6():
    keys = [KW(6, 'Todavía'), KW(6, 'cómodo'), KW(6, 'POCO') - 0.05, KW(6, 'POCO', occ=1) - 0.05]
    ST['t'] = keys
    ST['cubes'] = []
    for c, (sx, h) in enumerate(STEPS):
        for r in range(h):
            tk = keys[c] + r * 0.12
            ST['cubes'].append((tk, sx, S.FLOOR_Y - 58 - r * STEP_W))
            ev(tk, 'whoosh', 0.2, panx(sx))
            ev(tk + 0.3, 'block', 0.45, panx(sx), pitch=0.9 + 0.08 * c)
        THROW_GESTURES.append((keys[c], 'l'))
    ST['guy'] = KW(6, 'Pero') + 0.2
    for c in range(4):
        ev(ST['guy'] + 0.45 * c + 0.3, 'tink', 0.25, panx(STEPS[c][0]), f=1800 + 300 * c)
    ST['flag'] = KW(6, 'quieto') - 0.1
    ev(ST['flag'], 'chime', 0.35, panx(STEPS[3][0]))
    add_slap(T_ST_SLAP)

def draw_6(cv, t, at=None):
    if t < ST['t'][0] or t > T_ST_SLAP + 1.0:
        return
    if t >= T_ST_SLAP and at is None:
        shattered(cv, draw_6, T_ST_SLAP, t, 17, y0=700, y1=1400)
        return
    for tk, sx, sy in ST['cubes']:
        if t < tk:
            continue
        u = S.seg(t, tk, tk + 0.3)
        y = sy - 600 * (1 - S.bounce_out(u))
        j = S.jelly(t - tk - 0.3, 3, 6) if t > tk + 0.3 else 0
        S.paste_center(cv, D.stone_cube(110), sx, y, sx=1 + 0.08 * j, sy=1 - 0.08 * j)
    if t >= ST['guy']:
        u = (t - ST['guy']) / 0.45
        c = min(3, int(u)); f = min(1.0, u - c) if u < 4 else 1.0
        if u >= 4:
            c, f = 3, 1.0
        x0 = STEPS[c - 1][0] if c > 0 else STEPS[0][0] - 130
        y0 = (S.FLOOR_Y - STEPS[c - 1][1] * STEP_W) if c > 0 else S.FLOOR_Y
        x1, y1 = STEPS[c][0], S.FLOOR_Y - STEPS[c][1] * STEP_W
        x = x0 + (x1 - x0) * f; y = y0 + (y1 - y0) * f - 70 * math.sin(math.pi * f)
        S.paste_center(cv, D.mini_guy(70), x, y - 38)
    if t >= ST['flag']:
        S.paste_center(cv, D.label('POCO A POCO', 30, fill=(255, 220, 120)), STEPS[3][0] - 60, S.FLOOR_Y - 4 * STEP_W - 140,
                       scale=S.ease_back(S.seg(t, ST['flag'], ST['flag'] + 0.3)))


# ======================= escena 7: ustedes (comentarios) =======================
CM = {}
BUBBLES = [('¿Qué te gustaría ver?', 380), ('¿Cómo lo hacemos distinto?', 600), ('Tu idea va aquí...', 820)]
def setup_7():
    CM['t'] = [KW(7, 'qué') - 0.1, KW(7, 'Cómo') - 0.1, KW(7, 'comentarios') - 0.2]
    for k, tk in enumerate(CM['t']):
        ev(tk, 'pop', 0.45, 0.3, f0=600 + 100 * k, f1=1300)
    CM['heart'] = KW(7, 'comentarios') + 0.3
    ev(CM['heart'], 'pop', 0.4, 0.4, f0=800, f1=1700)
    REACT_ARMS.append((KW(7, 'USTEDES') - 0.1, 0.5, 'thumbs'))
    JUMPS.append((KW(7, 'USTEDES') - 0.1, 0.45, 50))
    GEST.append((KW(7, 'DIFERENTE') - 0.1, 0.8, 'open'))
    POINTS.append((KW(7, 'Los'), KW(7, 'comentarios') + 0.5, 'l', (620, 820)))

def draw_7(cv, t):
    if t < CM['t'][0] or t > P(8) + 0.6:
        return
    out = S.ease_in(S.seg(t, P(8) - 0.1, P(8) + 0.35))
    for k, (txt, y) in enumerate(BUBBLES):
        tk = CM['t'][k]
        if t < tk:
            continue
        s = S.ease_back(S.seg(t, tk, tk + 0.3)) * 0.85
        hrt = S.seg(t, CM['heart'], CM['heart'] + 0.3) if k == 2 else 0.0
        im = D.comment_bubble(txt, user='@tú', width=560, heart=hrt, t=t)
        S.paste_center(cv, im, 650 + 400 * out, y - 500 * out + 5 * math.sin(t * 2 + k), scale=s)


# ======================= escena 8: ya volvieron los capítulos =======================
FN = {}
def setup_8():
    FN['b'] = KW(8, 'VOLVIERON') - 0.05
    ev(FN['b'], 'chime', 0.5, 0.3)
    JUMPS.append((FN['b'], 0.55, 75))
    REACT_ARMS.append((FN['b'], 0.55, 'up'))
    ev(FN['b'] + 0.55, 'step', 0.5, 0.0, heavy=1.0)
    ev(T_END_SNAP, 'snap', 0.9, -0.2)
    ev(T_END_SNAP + 0.02, 'flash', 0.5, 0.0)
    ev(T_OFF, 'tvoff', 0.8, 0.0)

def draw_8(cv, t):
    if t < FN['b'] or t > T_END_SNAP + 0.4:
        return
    out = S.ease_in(S.seg(t, T_END_SNAP, T_END_SNAP + 0.3))
    s = S.ease_back(S.seg(t, FN['b'], FN['b'] + 0.35)) * (1 - out)
    S.paste_center(cv, burst('¡NUEVOS CAPÍTULOS!', 40), 640, 540, scale=s, angle=0.06 * math.sin(t * 4))
    S.paste_center(cv, D.label('CAP. 12  ·  CAP. 13', 36, fill=(255, 220, 120)), 660, 780,
                   scale=S.ease_back(S.seg(t, FN['b'] + 0.25, FN['b'] + 0.55)) * (1 - out))


THROWS_1 = []; THROWS_2 = []; THROWS_5 = []

def setup_all():
    setup_walks()
    setup_title()
    setup_0()
    setup_1(); THROWS_1.append(THROWS[-1])
    setup_2(); THROWS_2.append(THROWS[-1])
    setup_4()
    setup_5(); THROWS_5.append(THROWS[-1])
    setup_6()
    setup_7()
    setup_8()


def bg_at(t, light):
    L = LB.layers()
    base, arr = L['full'], L['full_np']
    light = min(1.0, light)
    if light >= 0.999:
        return base.copy()
    if light <= 0.001:
        return Image.new('RGBA', (W, H), (0, 0, 0, 255))
    return Image.fromarray((arr * light).astype(np.uint8), 'RGB').convert('RGBA')


setup_all()


def tv_static(cv, t, x, yf):
    """chispazos de estática sobre la cara mientras se prende"""
    if not (T_ON - 0.05 <= t < T_ON + 0.4):
        return
    rr = np.random.default_rng(int(t * 60))
    cx, cy = x, yf - 29 * S.SCALE
    w, h = int(6 * S.SCALE), int(4 * S.SCALE)
    nz = (rr.random((h // 4, w // 4)) * 255).astype(np.uint8)
    im = Image.fromarray(nz, 'L').resize((w, h), Image.NEAREST).convert('RGBA')
    im.putalpha(170)
    cv.alpha_composite(im, (int(cx - w / 2), int(cy - h / 2)))


def render_frame(t):
    pose, x, yf, light, glow = char_state(t)
    cv = bg_at(t, light)
    LB.draw_anim(cv, t, min(1.0, light))
    sw = 0.0
    if t >= T_END_SNAP:
        sw = 0.04 * math.sin((t - T_END_SNAP) * 5) * math.exp(-(t - T_END_SNAP))
    if T_CLAP <= t < T_CLAP + 1.6:
        sw += 0.05 * math.sin((t - T_CLAP) * 6) * math.exp(-(t - T_CLAP) * 2.0)
    S.draw_lamp(cv, on=1.0 if light > 0.5 else 0.0, swing=sw)
    if light > 0.5:
        S.glow_fast(cv, S.LAMP_X + math.sin(sw) * S.LAMP_Y, math.cos(sw) * S.LAMP_Y + 22, 90, (255, 230, 150), 0.6 * min(1.0, light))
    if t >= T_TITLE_FLY + 0.4 and t < T_END_SNAP + 0.1:
        S.draw_label(cv, LABEL_TXT, alpha=S.seg(t, T_TITLE_FLY + 0.4, T_TITLE_FLY + 0.6) * min(1.0, light))
    draw_0(cv, t)
    draw_1(cv, t)
    draw_2(cv, t)
    draw_4(cv, t)
    draw_5(cv, t)
    draw_6(cv, t)
    draw_7(cv, t)
    draw_8(cv, t)
    draw_title(cv, t)
    if light > 0.05:
        h = S.FLOOR_Y - yf
        sh_w = 150 * max(0.4, 1 - h / 600)
        d = ImageDraw.Draw(cv, 'RGBA')
        d.ellipse([x - sh_w, S.FLOOR_Y - 14, x + sh_w, S.FLOOR_Y + 12], fill=(0, 0, 0, int(110 * min(1.0, light) * max(0.3, 1 - h / 500))))
    if t < T_CLAP:
        char_light = 0.45
    else:
        char_light = 0.32 + 0.68 * min(1.0, light)
    CH.render(cv, pose, dict(scale=S.SCALE, ox=x, oy=yf, view_yaw=0.12 * math.sin(t * 0.2)), light=char_light, t=t)
    tv_static(cv, t, x, yf)
    sub, si = TL.subtitle_at(t)
    if sub and t < T_END_SNAP + 0.2:
        S.draw_subtitle(cv, sub)
    # destello del chasquido final
    if T_END_SNAP <= t < T_OFF:
        k = math.exp(-(t - T_END_SNAP) * 7) * 0.55
        if k > 0.01:
            wl = Image.new('RGBA', (W, H), (255, 250, 230, int(255 * k)))
            cv.alpha_composite(wl)
    dx, dy = shake_at(t)
    if dx or dy:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        sh.paste(cv, (dx, dy))
        cv = sh
    if t >= T_OFF:
        u = t - T_OFF
        out = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        if u < 0.25:
            k = 1 - S.ease_in(u / 0.25)
            hgt = max(4, int(H * k))
            sq = cv.resize((W, hgt))
            arr = np.array(sq, np.float32); arr[..., :3] = arr[..., :3] * k + 255 * (1 - k); sq = Image.fromarray(arr.astype(np.uint8))
            out.paste(sq, (0, (H - hgt) // 2))
        elif u < 0.5:
            k = 1 - S.ease_in((u - 0.25) / 0.25)
            wd = max(6, int(W * k))
            d = ImageDraw.Draw(out)
            d.rectangle([(W - wd) // 2, H // 2 - 3, (W + wd) // 2, H // 2 + 3], fill=(255, 255, 255))
        elif u < 0.8:
            d = ImageDraw.Draw(out)
            r = 8 * (1 - (u - 0.5) / 0.3)
            d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], fill=(255, 255, 255))
        cv = out
    return cv.convert('RGB')


if __name__ == '__main__':
    print('duración', round(T_END, 2))
    for i in range(len(PHRASES)):
        print(i, round(P(i), 2), round(E(i), 2), PHRASES[i][1][:50])
