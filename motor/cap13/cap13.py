#!/usr/bin/env python3
# Capítulo 13: ¿Está MUERTO el internet? (la teoría del internet muerto). Vertical 1080x1920, 30 fps.
# Gancho en el segundo 0: laboratorio a oscuras con el título arriba; solo brillan su cara de TV y un
# celular gigante lleno de comentarios iguales ("¡Qué buen video!"). Toca uno: la carita se voltea y es un
# robot; luego se voltean todos en ola. Glitch del susto y manotazo al celular: el golpe prende la luz.
# Regla: cada rótulo sale de VERIFICACION.md (códigos V#).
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
INTRO_X = 270
LABEL_TXT = 'CAP. 13 · INTERNET MUERTO'

P = lambda i: TL.s(i)
E = lambda i: TL.e(i)
KW = TL.kw

# ======================= tiempos clave =======================
T_TAP = 0.5                          # toca un comentario: la carita se voltea a robot
T_WAVE = KW(0, 'HUMANO') - 0.05      # se voltean todos en ola
T_GLITCH = T_WAVE + 0.45             # su cara y la pantalla hacen "glitch"
T_H_SLAP = KW(0, 'Está') - 0.1       # manotazo al celular: se prende la luz
T_BONK = T_H_SLAP                    # (la música usa este nombre)
T_TITLE = T_H_SLAP
T_TITLE_FLY = P(1) + 0.15
T_WALK_HOME = P(1) + 0.2
T_A_SLAP = P(2) - 0.15               # se rompe la balanza
T_B_SLAP = P(3) - 0.12               # se rompe el mapa del internet
T_C_SLAP = P(4) - 0.12               # se rompe la lápida
T_D_SLAP = P(5) - 0.12               # se rompe el foro
T_E_SLAP = P(6) - 0.12               # se rompe el medidor
T_T_SLAP = P(9) - 0.15               # se rompe el tuit
T_HUMAN = KW(10, 'HUMANO')           # la música cambia su última nota (el humano)
T_END_SNAP = E(11) + 0.6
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
    a = KW(11, 'Nos') + 0.15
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


# ======================= expresiones =======================
EXPR = [
    (0.0, 'curioso'), (T_TAP + 0.1, 'sorpresa'), (T_TAP + 0.6, 'pensando'), (T_WAVE, 'sorpresa'), (T_GLITCH, 'asustado'),
    (T_H_SLAP + 0.1, 'feliz'), (KW(0, 'MUERTO'), 'curioso'),
    (P(1), 'guino'), (KW(1, 'TEORÍA'), 'feliz'), (KW(1, 'CUENTO'), 'guino'),
    (P(2), 'curioso'), (KW(2, 'BOTS'), 'sorpresa'), (KW(2, 'personas'), 'pensando'),
    (P(3), 'guino'), (KW(3, 'PROPÓSITO'), 'sorpresa'), (KW(3, 'controlarnos'), 'mareado'),
    (P(4), 'curioso'), (KW(4, 'FAMOSA'), 'feliz'),
    (P(5), 'pensando'), (KW(5, 'SÍ'), 'sorpresa'), (KW(5, '51'), 'sorpresa'), (KW(5, 'TRÁFICO'), 'curioso'),
    (P(6), 'curioso'), (KW(6, 'MITAD'), 'sorpresa'),
    (P(7), 'feliz'), (KW(7, 'nadie'), 'pensando'),
    (P(8), 'sorpresa'), (KW(8, 'pero'), 'curioso'),
    (P(9), 'guino'), (KW(9, 'buscadores'), 'feliz'), (KW(9, 'DEMOSTRADO'), 'curioso'),
    (P(10), 'feliz'), (KW(10, 'NO'), 'guino'), (KW(10, 'Pero'), 'pensando'), (KW(10, 'confieso'), 'guino'),
    (P(11), 'feliz'), (KW(11, 'HUMANO'), 'curioso'), (KW(11, 'Nos'), 'corazon'),
    (T_END_SNAP + 0.3, 'feliz'), (T_END_SNAP + 0.75, 'apagado'),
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
        (P(4) + 0.15, 300, 0.45), (P(6) + 0.1, HOME_X, 0.45),
        (P(9) + 0.25, 300, 0.45), (P(10) + 0.25, HOME_X, 0.45),
    ]
    x = INTRO_X
    for t0, x1, d in plan:
        WALKS.append((t0, t0 + d, x, x1))
        n = max(2, int(abs(x1 - x) / 60))
        for k in range(n):
            ev(t0 + 0.1 + k * (d - 0.2) / max(1, n - 1), 'step', 0.4, panx(x + (x1 - x) * k / max(1, n - 1)), heavy=0.75)
        x = x1


def intro_pose(p, t, x, yf):
    # mira el celular (a su izquierda en pantalla, a la derecha de él)
    if t < T_WAVE:
        p.head = (p.head[0] - 0.1, p.head[1] + 0.45, p.head[2])
        p.look = (1.0, 0.2)
        p.lean += 0.06
    elif t < T_H_SLAP:
        u = t - T_WAVE
        p.lean += -0.18 * min(1, u * 5)
        p.head = (p.head[0] + 0.1, p.head[1] + 0.3, p.head[2] + 0.05 * math.sin(t * 40) * (1 if T_GLITCH <= t < T_GLITCH + 0.35 else 0))
        p.look = (0.8, 0.0)
    else:
        u = t - T_H_SLAP
        j = S.jelly(u, 3.0, 4.0)
        p.sx *= 1 + 0.05 * j; p.sy *= 1 - 0.05 * j


def diagram_active(t):
    return (P(2) + 0.4 <= t < P(3) - 0.2) or (P(5) + 0.4 <= t < P(7) - 0.2) or (P(9) + 0.6 <= t < P(10) - 0.2)


def light_at(t):
    if t > T_END_SNAP + 0.05:
        return 0.0
    if t < T_H_SLAP:
        return 0.13
    return 0.13 + 0.87 * S.ease_out(S.seg(t, T_H_SLAP, T_H_SLAP + 0.18))


# ======================= título (desde el cuadro 0) =======================
_tc = {}
def title_imgs():
    if not _tc:
        _tc['a'] = S.fancy_text('¿ESTÁ MUERTO', 92, top=(255, 120, 120), bot=(190, 30, 50), outline=(60, 5, 10))
        _tc['b'] = S.fancy_text('EL INTERNET?', 92, top=(170, 230, 255), bot=(40, 120, 230), outline=(8, 24, 70))
    return _tc

def setup_title():
    ev(KW(0, 'MUERTO') - 0.05, 'block', 0.5, 0.0, pitch=1.1)
    ev(T_TITLE_FLY, 'whoosh', 0.4, 0.0)

def draw_title(cv, t):
    TI = title_imgs()
    if t < T_TITLE_FLY + 0.5:
        fly = S.ease_in(S.seg(t, T_TITLE_FLY, T_TITLE_FLY + 0.45))
        k0 = KW(0, 'MUERTO')
        bump = 1 + 0.12 * S.jelly(t - k0, 3, 5) if t >= k0 else 1.0
        jit = 0
        if T_GLITCH <= t < T_GLITCH + 0.35:
            jit = random.Random(int(t * 60)).randint(-14, 14)
        ya = 268 + (S.ROOM_T + 46 - 268) * fly; yb = 372 + (S.ROOM_T + 46 - 372) * fly
        sc = 1 - 0.75 * fly
        S.paste_center(cv, TI['a'], 540 + jit, ya, scale=sc * bump, alpha=1 - fly * 0.9)
        S.paste_center(cv, TI['b'], 540 - jit, yb, scale=sc, alpha=1 - fly * 0.9)


# ======================= escena H: el celular (frase 0) =======================
Hh = {}
PH_C = (735, 800)
PH_SC = 0.9
def scroll_at(t):
    return 0.9 * t + (0.0 if t < T_WAVE else 0.0)

def row_screen_y(i, t):
    s = scroll_at(t)
    return PH_C[1] + PH_SC * (-DD.PH_H / 2 + 70 + 64 + (i - s) * DD.ROW_H + DD.ROW_H / 2)

I0 = int(scroll_at(T_TAP)) + 2
def flip_of(i, t):
    if i == I0:
        return S.ease_io(S.seg(t, T_TAP + 0.05, T_TAP + 0.3))
    t0 = T_WAVE + 0.07 * ((i * 7) % 9)
    return S.ease_io(S.seg(t, t0, t0 + 0.25))

def setup_H():
    tgt = (PH_C[0] + PH_SC * (-DD.PH_W / 2 + 70), row_screen_y(I0, T_TAP))
    POINTS.append((0.0, T_TAP + 0.2, 'l', tgt))
    ev(T_TAP, 'click', 0.5, panx(tgt[0]))
    ev(T_TAP + 0.12, 'pop', 0.4, panx(tgt[0]), f0=900, f1=500)
    for k in range(9):
        ev(T_WAVE + 0.07 * k + 0.1, 'tink', 0.18, panx(PH_C[0]), f=2400 + 180 * k)
    ev(T_GLITCH, 'buzz', 0.45, 0.0)
    ev(T_GLITCH + 0.12, 'zap', 0.3, 0.0)
    SHAKES.append((T_GLITCH, 0.3, 7))
    JUMPS.append((T_WAVE + 0.02, 0.4, 45))
    ev(T_WAVE + 0.42, 'step', 0.45, 0.0, heavy=0.9)
    add_slap(T_H_SLAP)
    ev(T_H_SLAP + 0.03, 'switch', 0.5, 0.0)
    SHAKES.append((T_H_SLAP + 0.02, 0.2, 5))

def draw_H(cv, t, at=None):
    if t > T_H_SLAP + 1.0:
        return
    if t >= T_H_SLAP and at is None:
        shattered(cv, draw_H, T_H_SLAP, t, 5, y0=360, y1=1160)
        return
    cnt = 1204 + int(t * 137)
    ph = DD.phone_feed(scroll_at(t), lambda i: flip_of(i, t), cnt)
    if light_at(t) < 0.5:
        S.glow_fast(cv, PH_C[0], PH_C[1], 470, (150, 180, 255), 0.35)
    S.paste_center(cv, ph, PH_C[0], PH_C[1], scale=PH_SC)
    if T_TAP <= t < T_TAP + 0.5:
        a = S.ease_back(S.seg(t, T_TAP, T_TAP + 0.12)) * (1 - S.seg(t, T_TAP + 0.35, T_TAP + 0.5))
        S.paste_center(cv, burst('¿BOT?', 34), PH_C[0] + 140, row_screen_y(I0, T_TAP) - 90, scale=a, angle=0.1)


# ======================= escena A: la balanza (frase 1) =======================
Aa = {}
DC = (650, 600)
def setup_A():
    Aa['tr_in'] = P(1) - 0.1
    Aa['toss'] = KW(1, 'componente') + 0.05
    Aa['teo'] = KW(1, 'TEORÍA') - 0.05
    Aa['bal'] = KW(1, 'Veamos') - 0.45
    Aa['real'] = KW(1, 'REAL') - 0.05
    Aa['cuento'] = KW(1, 'CUENTO') - 0.05
    THROW_GESTURES.append((Aa['toss'], 'r'))
    ev(Aa['toss'], 'whoosh', 0.4, -0.6)
    ev(Aa['toss'] + 0.55, 'block', 0.35, -0.9, pitch=1.3)
    ev(Aa['teo'], 'pop', 0.4, 0.2)
    add_throw(Aa['bal'], (DC[0], DC[1] + 30), lambda t: DD.balance(0.0), side='l', dur=0.45)
    ev(Aa['real'], 'tink', 0.35, -0.2, f=1800); ev(Aa['cuento'], 'tink', 0.35, 0.3, f=1400)
    GEST.append((Aa['real'] - 0.1, 0.5, 'count'))
    add_slap(T_A_SLAP)

def bal_tilt(t):
    v = 0.0
    if t >= Aa['real']:
        v = 1.0 - 0.15 * S.jelly(t - Aa['real'], 3, 4)
    if t >= Aa['cuento']:
        v = -1.0 + 0.15 * S.jelly(t - Aa['cuento'], 3, 4)
    return v

def draw_A(cv, t, at=None):
    if t < P(1) - 0.2 or t > T_A_SLAP + 1.0:
        return
    if t >= T_A_SLAP and at is None:
        shattered(cv, draw_A, T_A_SLAP, t, 7)
        return
    # el transistor: cae en su mano y lo tira por detrás
    if at is None and Aa['tr_in'] <= t < Aa['toss'] + 0.9:
        if t < Aa['toss']:
            hx, hy = hand_pos(t, 'r')
            k = S.bounce_out(S.seg(t, Aa['tr_in'], Aa['tr_in'] + 0.35))
            S.paste_center(cv, DD.transistor(), hx, hy - 60 - 500 * (1 - k))
        else:
            u = t - Aa['toss']
            hx, hy = hand_pos(Aa['toss'], 'r')
            x = hx - 700 * u; y = hy - 60 - 900 * u + 1600 * u * u
            S.paste_center(cv, DD.transistor(), x, y, angle=u * 14)
    if t >= Aa['teo']:
        S.paste_center(cv, D.label('UNA TEORÍA (NO UN COMPONENTE)', 30, fill=(255, 220, 120)), 640, 330, scale=pop_in(t, Aa['teo']))
    th = THROWS_A[0] if THROWS_A else None
    if th:
        def place(c, sx, sy):
            S.paste_center(c, DD.balance(bal_tilt(t)), DC[0], DC[1] + 30, sx=sx, sy=sy)
        draw_thrown(cv, th, t, place)


# ======================= escena B: el mapa del internet (frase 2) =======================
Bb = {}
GRID = (5, 4); TILE = 88; GAP = 14
HUMANS = (3, 11, 17)
def tile_pos(k):
    c, r = k % GRID[0], k // GRID[0]
    w = GRID[0] * TILE + (GRID[0] - 1) * GAP
    x0 = DC[0] - w / 2 + TILE / 2
    return (x0 + c * (TILE + GAP), 470 + r * (TILE + GAP))

def setup_B():
    Bb['in'] = P(2) - 0.05
    Bb['lbl'] = KW(2, 'INTERNET') - 0.1
    Bb['bots'] = KW(2, 'BOTS') - 0.1
    Bb['pers'] = KW(2, 'personas') - 0.15
    ev(Bb['in'], 'whoosh', 0.4, 0.3); ev(Bb['in'] + 0.3, 'block', 0.5, 0.3)
    for k in range(20):
        ev(Bb['in'] + 0.3 + k * 0.03, 'pop', 0.12, panx(tile_pos(k)[0]), f0=700 + 20 * k, f1=1300)
    ev(Bb['lbl'], 'pop', 0.4, 0.0)
    rr = random.Random(9)
    order = [k for k in range(20) if k not in HUMANS]
    rr.shuffle(order)
    Bb['flip'] = {k: Bb['bots'] + 0.06 * j for j, k in enumerate(order)}
    for j in range(0, len(order), 3):
        ev(Bb['bots'] + 0.06 * j, 'tink', 0.15, 0.2, f=1500 + 60 * j)
    ev(Bb['pers'], 'chime', 0.3, 0.0)
    add_slap(T_B_SLAP)

def draw_B(cv, t, at=None):
    if t < Bb['in'] or t > T_B_SLAP + 1.0:
        return
    if t >= T_B_SLAP and at is None:
        shattered(cv, draw_B, T_B_SLAP, t, 11)
        return
    a = S.ease_back(S.seg(t, Bb['in'], Bb['in'] + 0.35))
    S.paste_center(cv, DD.web_window(600, 520), DC[0], 620, scale=a)
    if a < 0.98:
        return
    for k in range(20):
        x, y = tile_pos(k)
        s = S.ease_back(S.seg(t, Bb['in'] + 0.3 + k * 0.03, Bb['in'] + 0.55 + k * 0.03))
        if s <= 0:
            continue
        if k in HUMANS:
            f = S.seg(t, Bb['pers'], Bb['pers'] + 0.25)
            if f < 0.5:
                im = DD.web_tile(DD.ICONS[k % 4], TILE); kx = abs(math.cos(math.pi * f))
            else:
                im = DD.human_face(TILE - 6); kx = abs(math.cos(math.pi * f))
                S.glow_fast(cv, x, y, 80, (255, 230, 140), 0.5 * (0.6 + 0.4 * math.sin(t * 6)))
        else:
            tf = Bb['flip'][k]
            f = S.seg(t, tf, tf + 0.22)
            im = DD.web_tile(DD.ICONS[k % 4], TILE) if f < 0.5 else DD.robot_face(TILE - 6)
            kx = abs(math.cos(math.pi * f))
        S.paste_center(cv, im, x, y, scale=s, sx=max(0.04, kx))
    if t >= Bb['lbl']:
        S.paste_center(cv, D.label('TEORÍA DEL INTERNET MUERTO', 32, fill=(255, 150, 150)), DC[0], 310, scale=pop_in(t, Bb['lbl']))
    if t >= Bb['pers'] + 0.3:
        S.paste_center(cv, D.label('POCAS PERSONAS DE VERDAD', 26, fill=(255, 230, 140)), DC[0], 920, scale=pop_in(t, Bb['pers'] + 0.3))


# ======================= escena C: la lápida y el titiritero (frase 3) =======================
Cc = {}
TOMB_C = (650, 660)
def setup_C():
    Cc['tomb'] = KW(3, 'murió') - 0.45
    Cc['pup'] = KW(3, 'PROPÓSITO') - 0.3
    Cc['stamp'] = KW(3, 'controlarnos') - 0.1
    Cc['lbl'] = KW(3, 'LOCA') - 0.1
    add_throw(Cc['tomb'], TOMB_C, lambda t: DD.tombstone(300), side='l', dur=0.45, land_sfx=None)
    ev(Cc['tomb'] + 0.45, 'thud', 0.7, panx(TOMB_C[0])); SHAKES.append((Cc['tomb'] + 0.45, 0.15, 5))
    ev(Cc['pup'], 'whoosh', 0.3, 0.2); ev(Cc['pup'], 'hum', 0.08, 0.2, dur=1.2, f=55)
    ev(Cc['stamp'], 'thud', 0.5, 0.2); ev(Cc['stamp'] + 0.02, 'pop', 0.3, 0.2, f0=300, f1=200)
    ev(Cc['lbl'], 'pop', 0.35, 0.0)
    GEST.append((KW(3, 'PROPÓSITO') - 0.2, 0.9, 'ears'))
    add_slap(T_C_SLAP)

def draw_C(cv, t, at=None):
    if t < Cc['tomb'] or t > T_C_SLAP + 1.0:
        return
    if t >= T_C_SLAP and at is None:
        shattered(cv, draw_C, T_C_SLAP, t, 13)
        return
    if t >= Cc['pup']:
        u = S.ease_out(S.seg(t, Cc['pup'], Cc['pup'] + 0.6))
        pup = DD.puppeteer(400)
        py = 450 + 300 * (1 - u)
        sway = 0.04 * math.sin(t * 2.4)
        S.paste_center(cv, pup, TOMB_C[0], py, angle=sway, alpha=u)
        # hilos de la cruz a la lápida
        l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
        cy = py - 400 * 0.9 / 2 + 400 * 0.9 * 0.5
        for k, dx in enumerate((-160, -60, 60, 160)):
            x0 = TOMB_C[0] + dx * math.cos(sway) ; y0 = cy + dx * math.sin(sway)
            x1 = TOMB_C[0] + dx * 0.6; y1 = TOMB_C[1] - 120 + abs(dx) * 0.4 + 6 * math.sin(t * 3 + k)
            d.line([(x0, y0), (x1, y1)], fill=(230, 230, 230, int(200 * u)), width=3)
        cv.alpha_composite(l)
    th = THROWS_C[0] if THROWS_C else None
    if th:
        def place(c, sx, sy):
            bob = 4 * math.sin(t * 3) if t >= Cc['pup'] + 0.6 else 0
            S.paste_center(c, DD.tombstone(300), TOMB_C[0], TOMB_C[1] + bob, sx=sx, sy=sy)
        draw_thrown(cv, th, t, place)
    if t >= Cc['stamp']:
        k = S.seg(t, Cc['stamp'], Cc['stamp'] + 0.18)
        sc = 2.2 - 1.2 * S.ease_out(k)
        S.paste_center(cv, stamp_img('VERSIÓN CONSPIRATIVA', 40, (255, 200, 60)), DC[0], 880, scale=sc, angle=-0.12, alpha=min(1, k * 3))
    if t >= Cc['lbl']:
        S.paste_center(cv, D.label('LA VERSIÓN MÁS LOCA', 30, fill=(255, 220, 120)), DC[0], 290, scale=pop_in(t, Cc['lbl']))


# ======================= escena D: el foro y la revista (frase 4) =======================
Dd = {}
FORUM_C = (650, 470)
MAG_C = (760, 820)
def setup_D():
    Dd['forum'] = P(4) - 0.4
    Dd['mag'] = KW(4, 'The') - 0.35
    Dd['fame'] = KW(4, 'FAMOSA') - 0.1
    add_throw(Dd['forum'], FORUM_C, lambda t: DD.forum_screen(0.0), side='l', dur=0.4)
    ev(Dd['forum'] + 0.5, 'beep', 0.2, 0.2)
    for k in range(10):
        ev(Dd['forum'] + 0.5 + k * 0.12, 'click', 0.08, 0.2)
    ev(Dd['mag'], 'whoosh', 0.35, panx(MAG_C[0])); ev(Dd['mag'] + 0.35, 'thud', 0.45, panx(MAG_C[0]), f=110)
    for k in range(6):
        ev(Dd['fame'] + k * 0.08, 'pop', 0.25, panx(MAG_C[0]), f0=800 + 100 * k, f1=1600)
    GEST.append((KW(4, 'FORO'), 0.7, 'present'))
    add_slap(T_D_SLAP)

def draw_D(cv, t, at=None):
    if t < Dd['forum'] or t > T_D_SLAP + 1.0:
        return
    if t >= T_D_SLAP and at is None:
        shattered(cv, draw_D, T_D_SLAP, t, 17)
        return
    th = THROWS_D[0] if THROWS_D else None
    if th:
        def place(c, sx, sy):
            S.paste_center(c, DD.forum_screen(max(0.0, t - Dd['forum'] - 0.45)), FORUM_C[0], FORUM_C[1], sx=sx, sy=sy)
        draw_thrown(cv, th, t, place)
    if t >= Dd['mag']:
        u = S.seg(t, Dd['mag'], Dd['mag'] + 0.35)
        y = MAG_C[1] - 700 * (1 - S.bounce_out(u))
        S.paste_center(cv, DD.magazine(260), MAG_C[0], y, angle=0.12 * (1 - u) + 0.06)
    if t >= Dd['fame']:
        rr = random.Random(21)
        for k in range(6):
            t0 = Dd['fame'] + k * 0.08
            if t < t0:
                continue
            u = t - t0
            x = MAG_C[0] + rr.uniform(-190, 190)
            y = MAG_C[1] - 120 - 260 * min(1, u * 1.3) + rr.uniform(-60, 60)
            S.paste_center(cv, DD.like_icon(56), x, y, scale=S.ease_back(S.seg(u, 0, 0.25)), alpha=max(0, 1 - max(0, u - 0.9) * 2))


# ======================= escena E: el medidor de tráfico (frase 5) =======================
Ee = {}
GAUGE_C = (650, 680)
def setup_E():
    Ee['si'] = KW(5, 'SÍ') - 0.1
    Ee['g'] = KW(5, '2024') - 0.45
    Ee['51'] = KW(5, '51') - 0.1
    Ee['src'] = KW(5, 'TRÁFICO')
    ev(Ee['si'], 'thud', 0.5, 0.0); ev(Ee['si'] + 0.02, 'pop', 0.3, 0.0, f0=300, f1=200)
    add_throw(Ee['g'], GAUGE_C, lambda t: DD.gauge(30), side='l', dur=0.45)
    ev(Ee['51'], 'squeak', 0.4, 0.2); ev(Ee['51'] + 0.3, 'tink', 0.4, 0.2, f=2600)
    ev(Ee['src'], 'pop', 0.3, 0.0)

def gauge_val(t):
    if t < Ee['51']:
        return 30 + 6 * math.sin(t * 3)
    u = t - Ee['51']
    return 30 + 21 * S.ease_out(S.seg(u, 0, 0.45)) + 3 * math.exp(-u * 3) * math.sin(u * 14) * (u > 0.45)

def draw_E(cv, t, at=None):
    if t < Ee['si'] or t > T_E_SLAP + 1.0:
        return
    if t >= T_E_SLAP and at is None:
        shattered(cv, draw_E, T_E_SLAP, t, 19)
        return
    k = S.seg(t, Ee['si'], Ee['si'] + 0.18)
    S.paste_center(cv, stamp_img('SÍ TIENE BASE', 46, (80, 220, 120)), DC[0], 320, scale=2.2 - 1.2 * S.ease_out(k), angle=-0.08, alpha=min(1, k * 3))
    th = THROWS_E[0] if THROWS_E else None
    if th:
        def place(c, sx, sy):
            S.paste_center(c, DD.gauge(gauge_val(t)), GAUGE_C[0], GAUGE_C[1], sx=sx, sy=sy)
        draw_thrown(cv, th, t, place)
        if t >= Ee['g'] + 0.45:
            S.paste_center(cv, D.label('TRÁFICO DE INTERNET · 2024', 26, fill=(200, 220, 255)), GAUGE_C[0], 472, scale=pop_in(t, Ee['g'] + 0.45))
    if t >= Ee['51']:
        a = S.ease_back(S.seg(t, Ee['51'] + 0.2, Ee['51'] + 0.5))
        S.paste_center(cv, S.fancy_text('51 % BOTS', 70, top=(255, 150, 150), bot=(210, 40, 50), outline=(60, 5, 10)), GAUGE_C[0], 930, scale=a)
    if t >= Ee['src']:
        lbl(cv, 'Fuente: informe de Imperva (2025)', GAUGE_C[0], 1000, pop_in(t, Ee['src']), (200, 200, 210), 22)


# ======================= escena F: artículos (frase 6) =======================
Ff = {}
def art_pos(k):
    c, r = k % 5, k // 5
    return (650 - 2 * 124 + c * 124, 560 + r * 175)
AI_ARTS = (0, 2, 3, 6, 9)
def setup_F():
    Ff['in'] = P(6) - 0.05
    Ff['mitad'] = KW(6, 'MITAD') - 0.1
    Ff['ia'] = KW(6, 'IA') - 0.1
    Ff['out'] = P(7) - 0.25
    for k in range(10):
        ev(Ff['in'] + k * 0.11 + 0.25, 'tink', 0.12, panx(art_pos(k)[0]), f=1800 + 50 * k)
    ev(Ff['mitad'], 'chime', 0.3, 0.0)
    ev(Ff['ia'], 'pop', 0.3, 0.0)
    GEST.append((KW(6, 'estudio'), 0.8, 'present'))

def draw_F(cv, t, at=None):
    if t < Ff['in'] or t > Ff['out'] + 0.35:
        return
    out = 1 - S.ease_in(S.seg(t, Ff['out'], Ff['out'] + 0.3))
    for k in range(10):
        t0 = Ff['in'] + k * 0.11
        if t < t0:
            continue
        u = S.seg(t, t0, t0 + 0.28)
        x, y = art_pos(k)
        yy = y - 500 * (1 - S.bounce_out(u))
        ai = S.seg(t, Ff['mitad'] + 0.1 * AI_ARTS.index(k), Ff['mitad'] + 0.1 * AI_ARTS.index(k) + 0.25) if k in AI_ARTS else 0.0
        S.paste_center(cv, DD.article(ai, 110), x, yy, scale=out, angle=0.05 * math.sin(k * 2.1))
        if ai > 0.5:
            tw = 0.5 + 0.5 * math.sin(t * 7 + k)
            S.paste_center(cv, DD.sparkle(34), x + 38, yy - 52, scale=out * (0.6 + 0.4 * tw), angle=t)
    if t >= Ff['mitad']:
        S.paste_center(cv, D.label('~50 % DE LOS ARTÍCULOS NUEVOS (EN INGLÉS)', 26, fill=(160, 200, 255)), 650, 360, scale=pop_in(t, Ff['mitad']) * out)
    if t >= Ff['ia']:
        lbl(cv, 'Estudio de Graphite · los detectores de IA no son perfectos', 650, 910, pop_in(t, Ff['ia']) * out, (200, 200, 210), 20)


# ======================= escena G: el cuadro de camarones (frase 7) =======================
Gg = {}
PAINT_C = (660, 560)
def setup_G():
    Gg['in'] = P(7) - 0.35
    Gg['amen'] = KW(7, 'amén') - 0.15
    Gg['nadie'] = KW(7, 'nadie') - 0.1
    Gg['out'] = P(8) - 0.25
    add_throw(Gg['in'], PAINT_C, lambda t: DD.shrimp_painting(340), side='l', dur=0.4)
    for k in range(8):
        ev(Gg['amen'] + k * 0.09, 'pop', 0.2, (-0.5 if k % 2 else 0.5), f0=600 + 60 * k, f1=1200)
    ev(Gg['nadie'], 'tink', 0.3, 0.0, f=1200)
    GEST.append((P(7) + 0.05, 0.9, 'laugh'))

AMEN_POS = [(420, 380), (900, 420), (440, 600), (910, 640), (470, 820), (880, 860), (620, 930), (760, 300)]
def draw_G(cv, t, at=None):
    if t < Gg['in'] or t > Gg['out'] + 0.35:
        return
    out = 1 - S.ease_in(S.seg(t, Gg['out'], Gg['out'] + 0.3))
    th = THROWS_G[0] if THROWS_G else None
    if th:
        def place(c, sx, sy):
            S.paste_center(c, DD.shrimp_painting(340), PAINT_C[0], PAINT_C[1], sx=sx * out, sy=sy * out)
        draw_thrown(cv, th, t, place)
        lbl(cv, 'IMAGEN HECHA CON IA · FACEBOOK, 2024', PAINT_C[0], 300, pop_in(t, Gg['in'] + 0.5) * out, (255, 220, 120), 22)
    for k, (x, y) in enumerate(AMEN_POS):
        t0 = Gg['amen'] + k * 0.09
        if t < t0:
            continue
        pul = 1 + (0.08 * math.sin(t * 8 + k) if t >= Gg['nadie'] else 0)
        S.paste_center(cv, DD.amen_bubble('unk', 0.8), x, y - 10 * math.sin(t * 2 + k), scale=S.ease_back(S.seg(t, t0, t0 + 0.25)) * out * pul)


# ======================= escena T: el tuit (frase 8) =======================
Tt = {}
TW_C = (660, 470)
def setup_T():
    Tt['in'] = P(8) - 0.1
    Tt['cuentas'] = KW(8, 'cuentas') - 0.1
    ev(Tt['in'], 'whoosh', 0.4, 0.6); ev(Tt['in'] + 0.3, 'block', 0.45, 0.4)
    for k in range(7):
        ev(Tt['cuentas'] + k * 0.07, 'pop', 0.18, 0.3, f0=900, f1=1500)
    GEST.append((KW(8, 'CREYÓ') - 0.1, 1.0, 'chin'))
    add_slap(T_T_SLAP)

ROBO_POS = [(470, 720), (580, 760), (690, 720), (800, 760), (910, 720), (525, 860), (745, 860)]
def draw_T(cv, t, at=None):
    if t < Tt['in'] or t > T_T_SLAP + 1.0:
        return
    if t >= T_T_SLAP and at is None:
        shattered(cv, draw_T, T_T_SLAP, t, 23)
        return
    u = S.seg(t, Tt['in'], Tt['in'] + 0.35)
    x = TW_C[0] + 700 * (1 - S.ease_back(u))
    S.paste_center(cv, DD.tweet_card(600), x, TW_C[1])
    for k, (px, py) in enumerate(ROBO_POS):
        t0 = Tt['cuentas'] + k * 0.07
        if t < t0:
            continue
        S.paste_center(cv, DD.robot_face(84), px, py + 6 * math.sin(t * 5 + k), scale=S.ease_back(S.seg(t, t0, t0 + 0.25)))


# ======================= escena N: lo que NO está probado (frase 9) =======================
Nn = {}
FOLD_C = (600, 430)
BOT_C = (770, 790)
def setup_N():
    Nn['plan'] = KW(9, 'PLAN') - 0.45
    Nn['bot'] = KW(9, 'buscadores') - 0.3
    Nn['stamp'] = KW(9, 'DEMOSTRADO') - 0.05
    Nn['out'] = P(10) - 0.25
    add_throw(Nn['plan'], FOLD_C, lambda t: DD.secret_folder(330), side='l', dur=0.45)
    ev(Nn['bot'], 'roll', 0.25, 0.6, dur=0.6)
    ev(Nn['stamp'], 'thud', 0.55, 0.0); ev(Nn['stamp'] + 0.02, 'pop', 0.3, 0.0, f0=300, f1=200)
    GEST.append((P(9) + 0.02, 0.7, 'stop'))

def draw_N(cv, t, at=None):
    if t < Nn['plan'] or t > Nn['out'] + 0.35:
        return
    out = 1 - S.ease_in(S.seg(t, Nn['out'], Nn['out'] + 0.3))
    th = THROWS_N[0] if THROWS_N else None
    if th:
        def place(c, sx, sy):
            S.paste_center(c, DD.secret_folder(330), FOLD_C[0], FOLD_C[1], sx=sx * out, sy=sy * out)
        draw_thrown(cv, th, t, place)
    if t >= Nn['bot']:
        u = S.seg(t, Nn['bot'], Nn['bot'] + 0.6)
        x = BOT_C[0] + 500 * (1 - S.ease_out(u))
        S.paste_center(cv, DD.web_tile('page', 110), x - 150, BOT_C[1] + 30, scale=out)
        S.paste_center(cv, DD.spider_bot(t, 260), x, BOT_C[1], scale=out)
        S.paste_center(cv, DD.magnifier_icon(110), x - 120, BOT_C[1] - 10 + 8 * math.sin(t * 4), scale=out)
        if u >= 1:
            lbl(cv, 'BOT BUSCADOR: LEE PÁGINAS', BOT_C[0] - 60, BOT_C[1] - 170, pop_in(t, Nn['bot'] + 0.6) * out, (150, 230, 170), 24)
    if t >= Nn['stamp']:
        k = S.seg(t, Nn['stamp'], Nn['stamp'] + 0.18)
        S.paste_center(cv, stamp_img('NO PROBADO', 54, (240, 60, 60)), FOLD_C[0], FOLD_C[1] + 10, scale=(2.2 - 1.2 * S.ease_out(k)) * out, angle=-0.15, alpha=min(1, k * 3))


# ======================= escena R: remate (frase 10) =======================
Rr = {}
def setup_R():
    Rr['c1'] = KW(10, 'bots') - 0.1
    Rr['c2'] = KW(10, 'Internet') - 0.1
    Rr['c3'] = KW(10, 'quién') - 0.15
    Rr['voz'] = KW(10, 'confieso') - 0.1
    Rr['out'] = P(11) - 0.3
    ev(Rr['c1'], 'pop', 0.4, 0.2); ev(Rr['c2'], 'pop', 0.4, 0.2); ev(Rr['c3'], 'chime', 0.3, 0.2)
    ev(Rr['voz'], 'pop', 0.4, -0.3)
    GEST.append((Rr['voz'] - 0.75, 0.6, 'laugh'))

def draw_R(cv, t, at=None):
    if t < Rr['c1'] or t > Rr['out'] + 0.35:
        return
    out = 1 - S.ease_in(S.seg(t, Rr['out'], Rr['out'] + 0.3))
    for k, (txt, ok, y) in enumerate((('BOTS: SÍ, Y MUCHOS', True, 390), ('INTERNET MUERTO: NO', False, 520), ('¿QUIÉN ES HUMANO?', None, 650))):
        t0 = (Rr['c1'], Rr['c2'], Rr['c3'])[k]
        if t >= t0:
            S.paste_center(cv, DD.check_card(txt, ok, 600), 680, y, scale=pop_in(t, t0) * out)
    if t >= Rr['voz']:
        a = pop_in(t, Rr['voz']) * out
        S.paste_center(cv, D.label('MI VOZ: HECHA CON IA', 26, fill=(160, 220, 255)), 520, 800, scale=a)
        l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
        d.line([(420, 812), (340, 880)], fill=(160, 220, 255, int(230 * a)), width=5)
        cv.alpha_composite(l)


# ======================= cierre: botones y comentario =======================
Fin = {}
BTN = {'like': (810, 600), 'sub': (810, 735), 'follow': (810, 870)}
Q_C = (330, 560)

def setup_Fin():
    Fin['btn_in'] = P(11) - 0.4
    Fin['hit'] = {'like': KW(11, 'me gusta'), 'sub': KW(11, 'suscríbete'), 'follow': KW(11, 'sígueme')}
    Fin['q'] = KW(11, 'HUMANO') - 0.2
    for i, k in enumerate(('like', 'sub', 'follow')):
        ev(Fin['btn_in'] + i * 0.1, 'pop', 0.35, 0.4)
        th = Fin['hit'][k]
        JUMPS.append((th - 0.3, 0.55, 70))
        POINTS.append((th - 0.12, th + 0.08, 'l', (lambda kk: (lambda t: (BTN[kk][0] - 180, BTN[kk][1])))(k)))
        ev(th, 'click', 0.6, 0.5); ev(th + 0.02, 'pop', 0.4, 0.5, f0=600, f1=1400)
        if k == 'sub':
            ev(th + 0.05, 'bell', 0.6, 0.5)
        ev(th - 0.3 + 0.55, 'step', 0.5, panx(300))
    ev(Fin['q'], 'whoosh', 0.4, panx(Q_C[0])); ev(Fin['q'] + 0.3, 'block', 0.5, panx(Q_C[0]))
    for k in range(5):
        ev(KW(11, 'escribe') + k * 0.13, 'click', 0.12, panx(Q_C[0]))
    ev(T_END_SNAP, 'snap', 0.9, -0.2)
    ev(T_END_SNAP + 0.05, 'switch', 0.5, 0.0)
    ev(T_END_SNAP + 1.35, 'tvoff', 0.8, 0.0)

def draw_Fin(cv, t):
    if t >= Fin['btn_in'] and t < T_END_SNAP + 0.4:
        for i, k in enumerate(('like', 'sub', 'follow')):
            s = S.ease_back(S.seg(t, Fin['btn_in'] + i * 0.1, Fin['btn_in'] + i * 0.1 + 0.35)) * (1 - S.ease_in(S.seg(t, T_END_SNAP + 0.05, T_END_SNAP + 0.35)))
            th = Fin['hit'][k]
            pressed = 1.0 if t >= th else 0.0
            sq = 1 - 0.25 * S.jelly(t - th, 3, 6) if t >= th else 1.0
            S.paste_center(cv, D.end_button(k, pressed), BTN[k][0], BTN[k][1], scale=s, sx=2 - sq, sy=sq)
    if Fin['q'] <= t < T_END_SNAP + 0.4:
        out = S.ease_in(S.seg(t, T_END_SNAP + 0.05, T_END_SNAP + 0.35))
        u = S.seg(t, Fin['q'], Fin['q'] + 0.35)
        x = Q_C[0] - 500 * (1 - S.ease_out(u))
        S.paste_center(cv, DD.comment_box(t, '', 440), x, Q_C[1], scale=1 - out)


THROWS_A = []; THROWS_C = []; THROWS_D = []; THROWS_E = []; THROWS_G = []; THROWS_N = []

def setup_all():
    setup_walks()
    setup_title()
    setup_H()
    setup_A(); THROWS_A.append(THROWS[-1])
    setup_B()
    setup_C(); THROWS_C.append(THROWS[-1])
    setup_D(); THROWS_D.append(THROWS[-1])
    setup_E(); THROWS_E.append(THROWS[-1])
    setup_F()
    setup_G(); THROWS_G.append(THROWS[-1])
    setup_T()
    setup_N(); THROWS_N.append(THROWS[-1])
    setup_R()
    setup_Fin()
    react = [
        (KW(5, '51') + 0.05, 0.45, 55, None),             # ¡51 %!
        (KW(4, 'FAMOSA') + 0.05, 0.4, 40, 'thumbs'),
        (KW(10, 'HUMANO') + 0.05, 0.45, 65, 'up'),         # remate
    ]
    for t0, d, h, kind in react:
        if h > 0:
            JUMPS.append((t0, d, h))
            ev(t0 + d, 'step', 0.45, 0.0, heavy=0.9)
        if kind:
            REACT_ARMS.append((t0, d, kind))


def bg_at(t, light):
    L = LB.layers()
    base, arr = L['full'], L['full_np']
    if light >= 0.999:
        return base.copy()
    if light <= 0.001:
        return Image.new('RGBA', (W, H), (0, 0, 0, 255))
    return Image.fromarray((arr * light).astype(np.uint8), 'RGB').convert('RGBA')


setup_all()


def glitch(cv, t):
    """bandas corridas + separación de color (el susto)"""
    a = np.array(cv)
    rr = random.Random(int(t * 90))
    for _ in range(9):
        y0 = rr.randint(200, H - 300); h = rr.randint(12, 70); dx = rr.randint(-40, 40)
        a[y0:y0 + h] = np.roll(a[y0:y0 + h], dx, axis=1)
    out = a.copy()
    out[..., 0] = np.roll(a[..., 0], 8, axis=1)
    out[..., 2] = np.roll(a[..., 2], -8, axis=1)
    return Image.fromarray(out, 'RGBA')


def render_frame(t):
    pose, x, yf, light, glow = char_state(t)
    cv = bg_at(t, light)
    LB.draw_anim(cv, t, light)
    sw = 0.0
    if t >= T_END_SNAP:
        sw = 0.04 * math.sin((t - T_END_SNAP) * 5) * math.exp(-(t - T_END_SNAP))
    if T_H_SLAP <= t < T_H_SLAP + 1.6:
        sw += 0.06 * math.sin((t - T_H_SLAP) * 6) * math.exp(-(t - T_H_SLAP) * 2.0)
    S.draw_lamp(cv, on=1.0 if light > 0.5 else 0.0, swing=sw)
    if light > 0.5:
        S.glow_fast(cv, S.LAMP_X + math.sin(sw) * S.LAMP_Y, math.cos(sw) * S.LAMP_Y + 22, 90, (255, 230, 150), 0.6 * light)
    if t >= T_TITLE_FLY + 0.4 and t < T_END_SNAP + 0.1:
        S.draw_label(cv, LABEL_TXT, alpha=S.seg(t, T_TITLE_FLY + 0.4, T_TITLE_FLY + 0.6) * light)
    # ----- escenas -----
    draw_H(cv, t)
    draw_A(cv, t)
    draw_B(cv, t)
    draw_C(cv, t)
    draw_D(cv, t)
    draw_E(cv, t)
    draw_F(cv, t)
    draw_G(cv, t)
    draw_T(cv, t)
    draw_N(cv, t)
    draw_R(cv, t)
    draw_title(cv, t)
    # ----- sombra -----
    if light > 0.05:
        h = S.FLOOR_Y - yf
        sh_w = 150 * max(0.4, 1 - h / 600)
        d = ImageDraw.Draw(cv, 'RGBA')
        d.ellipse([x - sh_w, S.FLOOR_Y - 14, x + sh_w, S.FLOOR_Y + 12], fill=(0, 0, 0, int(110 * light * max(0.3, 1 - h / 500))))
    # ----- personaje -----
    if t < T_H_SLAP:
        char_light = 0.45
    elif t < T_END_SNAP + 1.3:
        char_light = 0.32 + 0.68 * light
    else:
        char_light = 0.32
    CH.render(cv, pose, dict(scale=S.SCALE, ox=x, oy=yf, view_yaw=0.12 * math.sin(t * 0.2)), light=char_light, t=t)
    draw_Fin(cv, t)
    sub, si = TL.subtitle_at(t)
    if sub and t < T_END_SNAP + 0.2:
        S.draw_subtitle(cv, sub)
    if T_GLITCH <= t < T_GLITCH + 0.35:
        cv = glitch(cv, t)
    dx, dy = shake_at(t)
    if dx or dy:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        sh.paste(cv, (dx, dy))
        cv = sh
    t_off = T_END_SNAP + 1.35
    if t >= t_off:
        u = t - t_off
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
