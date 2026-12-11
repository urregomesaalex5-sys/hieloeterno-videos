#!/usr/bin/env python3
# Capítulo 12: Las luces de Navidad. Vertical 1080x1920, 30 fps.
# Gancho en el segundo 0: laboratorio en PENUMBRA con el título en pantalla. Él está ENREDADO en una serie
# de luces con el enchufe en la mano. A los 0,45 s lo mete al tomacorriente: ¡CLIC!, la serie se prende
# alrededor de su cuerpo y titila; gira como trompo, la serie sale volando y queda colgada arriba como
# guirnalda (titila todo el video y se apaga con el chasquido final).
# Mejora nueva de este capítulo: GUIRNALDA VIVA. La serie del gancho no se rompe: se queda arriba todo el
# video y titila al ritmo de lo que explica (en serie: todas igual; en el reto: se apaga la mitad).
# Regla: cada rótulo sale de VERIFICACION.md (códigos N#).
import math
import random
import numpy as np
from PIL import Image, ImageDraw
import scene as S
import diagrams as D
import inductor as I
import motor as M
import luces as LU
import trafo as TR
import lab as LB
import char3d as C
from timeline import TL, PHRASES

W, H = S.W, S.H
FPS = S.FPS
CH = C.Character()
HOME_X = 230
INTRO_X = 290
LABEL_TXT = 'CAP. 12 · LUCES DE NAVIDAD'

P = lambda i: TL.s(i)
E = lambda i: TL.e(i)
KW = TL.kw

# ======================= tiempos clave =======================
T_PLUG = 0.45                       # mete el enchufe: la serie se prende
T_BONK = T_PLUG                     # (la música usa este nombre)
T_TITLE = T_PLUG
T_UNWRAP = KW(0, 'TITILA') + 0.15   # gira como trompo y la serie sale volando a la pared de arriba
T_TITLE_FLY = P(1) + 0.15
T_WALK_HOME = P(1) + 0.2
T_H_SLAP = P(2) - 0.15              # se rompe la cajita de la promesa
T_S_SLAP = E(3) + 0.15              # se rompe la serie de dos caminos
T_B_SLAP = E(4) + 0.12              # se rompe el bombillito por dentro
T_K_SLAP = E(5) + 0.12              # se rompe el intermitente
T_E_SLAP = E(6) + 0.12              # se rompen las barras de energía
T_D_SLAP = E(7) + 0.12              # se rompe el LED / diodo
T_A_SLAP = E(8) + 0.15              # se rompen los LED al revés
T_END_SNAP = E(10) + 0.6
T_END = TL.END

# planos cercanos: el personaje se va a la esquina
CORNER = [(P(4) - 0.45, E(5) + 0.05)]
def corner_k(t):
    k = 0.0
    for a, b in CORNER:
        k = max(k, S.ease_io(S.seg(t, a, a + 0.4)) * (1 - S.ease_io(S.seg(t, b, b + 0.4))))
    return k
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
    a = KW(10, 'Navidad') + 0.4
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





# ======================= expresiones =======================
EXPR = [
    (0.0, 'curioso'), (T_PLUG + 0.02, 'sorpresa'), (KW(0, 'TITILA'), 'feliz'), (KW(0, 'Cómo'), 'pensando'), (KW(0, 'NAVIDAD'), 'feliz'),
    (P(1), 'guino'),
    (P(2), 'feliz'), (KW(2, 'VOLTIOS'), 'curioso'), (KW(2, '120'), 'sorpresa'), (KW(2, 'Colombia'), 'feliz'),
    (P(3), 'curioso'), (KW(3, 'apaga'), 'sorpresa'), (KW(3, 'CORTADO'), 'pensando'),
    (P(4), 'guino'), (KW(4, 'QUEMA'), 'sorpresa'), (KW(4, 'ALAMBRITO'), 'curioso'), (KW(4, 'prendidos'), 'feliz'),
    (P(5), 'pensando'), (KW(5, 'LÁMINA'), 'curioso'), (KW(5, 'titila'), 'feliz'),
    (P(6), 'feliz'), (KW(6, 'MENOS'), 'sorpresa'),
    (P(7), 'guino'), (KW(7, 'DIODOS'), 'feliz'), (KW(7, 'SENTIDO'), 'curioso'),
    (P(8), 'guino'), (KW(8, 'VOLTEA'), 'feliz'), (KW(8, 'luego'), 'corazon'),
    (P(9), 'corazon'),
    (P(10), 'feliz'), (KW(10, 'Reto'), 'guino'), (KW(10, 'caminos'), 'pensando'), (KW(10, 'Navidad'), 'feliz'),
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
        (T_WALK_HOME, HOME_X, 0.6),
        (KW(10, 'Reto') - 0.1, 290, 0.7),
    ]
    x = INTRO_X
    for t0, x1, d in plan:
        WALKS.append((t0, t0 + d, x, x1))
        n = max(2, int(abs(x1 - x) / 70))
        for k in range(n):
            ev(t0 + 0.12 + k * (d - 0.24) / max(1, n - 1), 'step', 0.4, panx(x + (x1 - x) * k / max(1, n - 1)), heavy=0.75)
        x = x1


def intro_pose(p, t, x, yf):
    # enredado con el enchufe en la mano: se inclina hacia el tomacorriente y se echa para atrás al prender
    if t < T_PLUG:
        p.lean -= 0.1
        p.head = (p.head[0] - 0.1, p.head[1] - 0.4, p.head[2])
        p.look = (-1.0, 0.3)
    elif t < P(0) + 1.4:
        u = t - T_PLUG
        j = S.jelly(u, 3.0, 4.0)
        p.lean += 0.18 * math.exp(-u * 3) + 0.03 * math.sin(u * 8)
        p.sx *= 1 + 0.07 * j; p.sy *= 1 - 0.07 * j
    if t < T_UNWRAP + 0.6:   # brazos pegados al cuerpo (está enredado)
        k = 1 - S.seg(t, T_UNWRAP, T_UNWRAP + 0.6)
        p.larm = (p.larm[0], p.larm[1], p.larm[2] * (1 - 0.6 * k))


def diagram_active(t):
    return (P(2) + 0.4 <= t < T_S_SLAP) or (P(6) + 0.3 <= t < T_A_SLAP) or (P(9) + 0.3 <= t < P(10) - 0.2)


def light_at(t):
    if t > T_END_SNAP + 0.05:
        return 0.0
    # la serie brilla sola en la penumbra; la lámpara se prende cuando la guirnalda queda colgada
    return 0.2 + 0.8 * S.ease_out(S.seg(t, T_UNWRAP + 0.65, T_UNWRAP + 0.95))


# ======================= título =======================
_tc = {}
def title_imgs():
    if not _tc:
        _tc['a'] = S.fancy_text('¿CÓMO FUNCIONAN LAS', 60)
        _tc['b'] = S.fancy_text('LUCES DE NAVIDAD?', 92, top=(255, 120, 110), bot=(200, 30, 40), outline=(60, 6, 10))
    return _tc

def setup_title():
    ev(KW(0, 'NAVIDAD') - 0.05, 'block', 0.5, 0.0, pitch=1.1)
    ev(T_TITLE_FLY, 'whoosh', 0.4, 0.0)

def draw_title(cv, t):
    TI = title_imgs()
    if t < T_TITLE_FLY + 0.5:
        fly = S.ease_in(S.seg(t, T_TITLE_FLY, T_TITLE_FLY + 0.45))
        k0 = KW(0, 'NAVIDAD')
        bump = 1 + 0.12 * S.jelly(t - k0, 3, 5) if t >= k0 else 1.0
        ya = 430 + (S.ROOM_T + 46 - 430) * fly; yb = 525 + (S.ROOM_T + 46 - 525) * fly
        sc = 1 - 0.75 * fly
        S.paste_center(cv, TI['a'], 540, ya, scale=sc, alpha=1 - fly * 0.9)
        S.paste_center(cv, TI['b'], 540, yb, scale=sc * bump, alpha=1 - fly * 0.9)


# ======================= la serie del gancho y la guirnalda =======================
NB = 16                       # bombillitos de la serie
OUTLET = (105, 1050)          # tomacorriente en la pared, sobre el mesón
G_Y, G_SAG = 292, 34          # guirnalda colgada arriba (dos curvas)

def garland_pts():
    a = LU.catenary(20, G_Y, 540, G_Y, G_SAG, 30)
    b = LU.catenary(540, G_Y, 1060, G_Y, G_SAG, 30)
    return a + b[1:]
GPTS = garland_pts()
def garland_bulb(k):
    u = (k + 0.5) / NB
    p = D.along(GPTS, u)
    return (p[0], p[1] + 21)

def helix_bulb(k, x, yf):
    """posición del bombillito k enrollado en el cuerpo; front = adelante del personaje"""
    u = k / (NB - 1)
    ph = u * 4.5 * 2 * math.pi
    y = yf - 70 - u * 430
    return (x + 92 * math.sin(ph), y + 14 * math.cos(ph)), math.cos(ph) > -0.15

def chase_on(k, t, mode='chase'):
    """encendido de cada bombillito según la fase del video (la guirnalda acompaña lo que explica)"""
    if t < T_PLUG:
        return 0.0
    if t >= T_END_SNAP + 0.05:
        return 0.0
    if Fin and t >= Fin['q2']:                              # reto: se apaga la mitad
        return 1.0 if k < NB // 2 else 0.12
    if P(2) <= t < T_S_SLAP:                                # en serie: todas igual
        return 1.0
    if P(5) <= t < T_K_SLAP:                                # intermitente: toda la fila al tiempo
        return LU.blink_cycle(t, Kk['cycle'])[2] * 0.9 + 0.1
    if P(8) <= t < T_A_SLAP and t >= Aa['flip']:            # dos grupos por turnos
        g = int((t - Aa['flip']) / 0.5) % 2
        return 1.0 if k % 2 == g else 0.15
    ph = (t * 3.2 + k * 0.33) % 1.0
    return 0.25 + 0.75 * (0.5 + 0.5 * math.cos(ph * 2 * math.pi))

def setup_wrap():
    ev(T_PLUG, 'click', 0.7, panx(OUTLET[0]))
    ev(T_PLUG + 0.02, 'switch', 0.5, panx(OUTLET[0]))
    for k in range(6):
        ev(T_PLUG + 0.05 + k * 0.06, 'tink', 0.18, -0.5 + 0.2 * k, f=3200 + 400 * k)
    SPINS.append((T_UNWRAP, 0.6))
    ev(T_UNWRAP, 'whoosh', 0.55, 0.0)
    ev(T_UNWRAP + 0.65, 'switch', 0.45, 0.0)
    for k in range(5):
        ev(T_UNWRAP + 0.55 + k * 0.05, 'tink', 0.15, -0.6 + 0.3 * k, f=2800 + 300 * k)
    POINTS.append((0.0, T_PLUG + 0.2, 'r', (OUTLET[0] + 40, OUTLET[1] + 10)))
    GEST.append((T_PLUG + 0.6, 0.7, 'shade'))

def unwrap_k(t):
    return S.ease_io(S.seg(t, T_UNWRAP + 0.1, T_UNWRAP + 0.7))

def string_points(t, x, yf):
    out = []
    ku = unwrap_k(t)
    for k in range(NB):
        hp, front = helix_bulb(k, x, yf)
        gp = garland_bulb(k)
        if ku <= 0:
            out.append((hp, front))
        elif ku >= 1:
            out.append((gp, True))
        else:
            arc = -180 * math.sin(math.pi * ku)
            px = hp[0] + (gp[0] - hp[0]) * ku
            py = hp[1] + (gp[1] - hp[1]) * ku + arc
            out.append(((px, py), True))
    return out

def draw_string(cv, t, x, yf, layer):
    """layer 'back' (detrás del personaje) o 'front' (encima)"""
    ku = unwrap_k(t)
    pts = string_points(t, x, yf)
    light = light_at(t)
    l = D.L(W, H)
    # cable del enchufe: antes del giro va de la mano/tomacorriente al pie de la serie; después sube por la pared
    if layer == 'back':
        if t < T_PLUG:
            hx, hy = hand_pos(t, 'r')
            plug_p = (hx, hy)
        else:
            plug_p = (OUTLET[0], OUTLET[1] + 26)
        start = pts[0][0] if ku < 1 else (GPTS[0][0], GPTS[0][1])
        if ku < 1:
            mid = (plug_p[0] + 20, plug_p[1] + 120)
            LU.wire(l, [plug_p, mid, (start[0] - 20, start[1] + 30), start], 6)
        else:
            LU.wire(l, [plug_p, (OUTLET[0], OUTLET[1] - 60), (20, G_Y + 20), (20, G_Y)], 6)
    # cable entre bombillitos
    if ku >= 1:
        if layer == 'back':
            LU.wire(l, GPTS, 5)
    elif ku > 0:
        if layer == 'front':
            LU.wire(l, [p for p, f in pts], 5)
    else:
        for k in range(NB - 1):
            (p0, f0), (p1, f1) = pts[k], pts[k + 1]
            if (f0 and f1) == (layer == 'front'):
                LU.wire(l, [p0, p1], 5)
    cv.alpha_composite(l.done())
    for k, (p, front) in enumerate(pts):
        if (layer == 'front') != front and ku == 0:
            continue
        if ku > 0 and layer == 'back':
            continue
        if ku >= 1 and layer == 'front':
            continue
        col = LU.COLS[k % len(LU.COLS)]
        on = chase_on(k, t)
        ang = math.pi if ku >= 1 else (math.pi * ku if ku > 0 else 0.0)
        if ku >= 1:
            LU.draw_bulb(cv, p[0], p[1], col, on, 42, angle=ang)
        else:
            o = on * (1.0 if front else 0.5)
            if o > 0.05 and light < 0.9:
                S.glow_fast(cv, p[0], p[1], 70, LU._mix(col, (255, 255, 255), 0.2), 0.35 * o * (1 - light))
            LU.draw_bulb(cv, p[0], p[1], col, o, 56, angle=ang)
    if ku >= 1 and layer == 'back':
        for k, (p, front) in enumerate(pts):
            col = LU.COLS[k % len(LU.COLS)]
            LU.draw_bulb(cv, p[0], p[1], col, chase_on(k, t), 42, angle=math.pi)

def draw_outlet(cv, t):
    S.paste_center(cv, TR.outlet(70), OUTLET[0], OUTLET[1])
    if t < T_PLUG:
        hx, hy = hand_pos(t, 'r')
        S.paste_center(cv, TR.plug(46), hx - 4, hy - 20, angle=math.pi / 2)
    else:
        S.paste_center(cv, TR.plug_front(46), OUTLET[0], OUTLET[1] + 4)
    if T_PLUG <= t < T_PLUG + 0.6:
        a = S.ease_back(S.seg(t, T_PLUG, T_PLUG + 0.15)) * (1 - S.seg(t, T_PLUG + 0.45, T_PLUG + 0.6))
        S.paste_center(cv, burst('¡CLIC!', 40), OUTLET[0] + 90, OUTLET[1] - 120, scale=a, angle=0.1)


# ======================= escena H: promesa (frase 1) =======================
Hh = {}
BOX_C = (770, 760)
def setup_H():
    Hh['promise'] = KW(1, 'TRUCO') - 0.2
    ev(Hh['promise'], 'chime', 0.3, 0.3)
    add_slap(T_H_SLAP)

def draw_H(cv, t, at=None):
    if t > T_H_SLAP + 1.0 or t < Hh['promise']:
        return
    if t >= T_H_SLAP and at is None:
        shattered(cv, draw_H, T_H_SLAP, t, 3, y0=520, y1=960)
        return
    a = pop_in(t, Hh['promise'])
    jy = -18 * abs(math.sin((t - Hh['promise']) * 7)) if t >= Hh['promise'] + 0.3 else 0
    S.paste_center(cv, LU.control_box(230, 0, 0, True), BOX_C[0], BOX_C[1] + jy, scale=a, angle=0.05 * math.sin(t * 9))
    lbl(cv, 'AL FINAL: EL TRUCO', BOX_C[0], BOX_C[1] - 150, a, (255, 220, 120), 34)


# ======================= escena S: en serie, dos caminos (frases 2–3) =======================
Ss = {}
S_OUT = (450, 700)
ROW_Y = (500, 830)         # cable de arriba de cada camino (los bombillitos se paran encima)
ROW_RET = 70               # el cable de regreso va 70 px más abajo
BX = [575 + k * 62 for k in range(8)]
PULL = 4                   # el bombillito que se saca (camino A)
def row_path(r):
    y = ROW_Y[r]
    return [(S_OUT[0] + 40, S_OUT[1] - 20 + 40 * r), (520, S_OUT[1] - 20 + 40 * r), (520, y), (1030, y), (1030, y + ROW_RET),
            (550, y + ROW_RET), (550, S_OUT[1] + 40 * r)]

def setup_S():
    Ss['in'] = P(2) - 0.1
    Ss['serie'] = KW(2, 'SERIE') - 0.1
    Ss['v'] = KW(2, '2,5') - 0.1
    Ss['n50'] = KW(2, '50') - 0.1
    Ss['col'] = KW(2, 'Colombia') - 0.1
    Ss['pull'] = KW(3, 'SACAS') + 0.1
    Ss['off'] = Ss['pull'] + 0.25
    Ss['apaga'] = KW(3, 'apaga') - 0.05
    Ss['cut'] = KW(3, 'CORTADO') - 0.1
    ev(Ss['in'], 'block', 0.45, 0.2); ev(Ss['in'] + 0.12, 'block', 0.45, 0.4, pitch=1.1)
    ev(Ss['serie'], 'pop', 0.4, 0.2)
    for k in range(8):
        ev(Ss['v'] + k * 0.12, 'tink', 0.12, panx(BX[k]), f=2600 + 120 * k)
    ev(Ss['n50'], 'chime', 0.3, 0.2); ev(Ss['col'], 'pop', 0.4, 0.0)
    ev(Ss['pull'], 'pop', 0.5, panx(BX[PULL]), f0=900, f1=400)
    ev(Ss['off'], 'switch', 0.5, panx(800))
    ev(Ss['apaga'], 'boing', 0.35, 0.3, f0=400, f1=150)
    ev(Ss['cut'], 'block', 0.5, 0.2, pitch=0.8)
    POINTS.append((Ss['pull'] - 0.2, Ss['pull'] + 0.5, 'l', (BX[PULL], ROW_Y[0] - 30)))
    add_slap(T_S_SLAP)

def row_on(r, t):
    if r == 0 and t >= Ss['off']:
        return 0.0
    return 1.0

def draw_S(cv, t, at=None):
    if t < Ss['in'] or t > T_S_SLAP + 1.0:
        return
    if t >= T_S_SLAP and at is None:
        shattered(cv, draw_S, T_S_SLAP, t, 5, y0=380, y1=1080)
        return
    a = pop_in(t, Ss['in'], 0.35)
    l = D.L(W, H)
    for r in (0, 1):
        LU.wire(l, row_path(r), 6)
    for r in (0, 1):
        on = row_on(r, t)
        if on > 0:
            curr_squares(l, row_path(r), t, 9, 0.25, on, col=LU.CURR, size=7)
    lay = l.done()
    if a < 0.999:
        S.paste_center(cv, lay, W / 2, H / 2, scale=a)
    else:
        cv.alpha_composite(lay)
    S.paste_center(cv, TR.outlet(80), S_OUT[0], S_OUT[1], scale=a)
    for r in (0, 1):
        for k, x in enumerate(BX):
            col = LU.COLS[(k + r) % len(LU.COLS)]
            y = ROW_Y[r] - 32
            if r == 0 and k == PULL and t >= Ss['pull']:
                u = t - Ss['pull']
                yy = y - 120 * S.ease_out(min(1, u / 0.4)) - 6 * math.sin(u * 3)
                S.paste_center(cv, LU.bulb(col, 0.0, 62), x + 40 * S.ease_out(min(1, u / 0.4)), yy, angle=0.5 * S.ease_out(min(1, u / 0.4)))
                S.paste_center(cv, LU.bulb(col, 0.0, 62, removed=True), x, y)
                continue
            LU.draw_bulb(cv, x, y, col, row_on(r, t), 62, scale=a)
    # rótulos
    lbl(cv, 'EN SERIE: UNO TRAS OTRO', 780, 405, pop_in(t, Ss['serie']) * (1 - S.seg(t, Ss['apaga'] - 0.2, Ss['apaga'])), (255, 230, 150), 30)
    if t >= Ss['v'] and t < Ss['pull']:
        for k, x in enumerate(BX):
            lbl(cv, '2,5 V', x, ROW_Y[0] + 36, pop_in(t, Ss['v'] + k * 0.12, 0.25), (255, 240, 170), 18)
    if Ss['n50'] <= t < Ss['pull']:
        S.paste_center(cv, S.fancy_text('50 × 2,5 V = 120 V', 52), 780, 990, scale=pop_in(t, Ss['n50'], 0.35))
    if Ss['col'] <= t < Ss['pull']:
        lbl(cv, 'EL ENCHUFE EN COLOMBIA: 120 V', 780, 1065, pop_in(t, Ss['col']), (150, 220, 255), 26)
    if t >= Ss['apaga']:
        lbl(cv, '¡ESTE CAMINO SE APAGA!', 780, 405, pop_in(t, Ss['apaga']), (255, 120, 110), 30)
        lbl(cv, 'ESTE SIGUE PRENDIDO ✓', 780, 990, pop_in(t, Ss['apaga'] + 0.2), (140, 240, 160), 28)
    if t >= Ss['cut']:
        aa = pop_in(t, Ss['cut'], 0.3)
        l2 = D.L(120, 120)
        l2.line([(20, 20), (100, 100)], (240, 50, 50, 255), 14); l2.line([(100, 20), (20, 100)], (240, 50, 50, 255), 14)
        S.paste_center(cv, l2.done(), BX[PULL], ROW_Y[0] - 20, scale=aa)
        S.paste_center(cv, stamp_img('CAMINO CORTADO', 40), 780, 680, scale=aa, angle=-0.08)


# ======================= escena B: el bombillito por dentro (frase 4) =======================
Bb = {}
B_C = (660, 640)
def setup_B():
    Bb['in'] = P(4) - 0.45
    Bb['burn'] = KW(4, 'QUEMA') + 0.05
    Bb['shunt'] = KW(4, 'ALAMBRITO') - 0.1
    Bb['flow'] = KW(4, 'corriente') - 0.2
    Bb['row'] = KW(4, 'demás') - 0.15
    add_throw(Bb['in'], B_C, lambda t: LU.bulb_inside(0, 0, 1, t, 0), side='l', dur=0.45, land_sfx='block')
    ev(Bb['burn'], 'zap', 0.45, 0.2); ev(Bb['burn'] + 0.03, 'pop', 0.4, 0.2, f0=1400, f1=300)
    ev(Bb['shunt'], 'chime', 0.35, 0.2); ev(Bb['flow'], 'zap', 0.25, 0.2)
    ev(Bb['row'], 'tink', 0.25, 0.3, f=3000)
    add_slap(T_B_SLAP)
B_THROW = []

def draw_B(cv, t, at=None):
    if not B_THROW or t < Bb['in'] or t > T_B_SLAP + 1.0:
        return
    if t >= T_B_SLAP and at is None:
        shattered(cv, draw_B, T_B_SLAP, t, 7, y0=300, y1=1140)
        return
    burnt = 1.0 if t >= Bb['burn'] else 0.0
    shunt = S.seg(t, Bb['shunt'], Bb['shunt'] + 0.3)
    flow = 1.0 if t < Bb['burn'] else (1.0 if t >= Bb['flow'] else 0.0)
    glow = 1.0 if t < Bb['burn'] else 0.0
    img = LU.bulb_inside(burnt, shunt, glow, t, flow)
    def place(c, sx, sy):
        if glow > 0:
            S.glow_fast(c, B_C[0], B_C[1] - 200, 260, (255, 200, 110), 0.35)
        S.paste_center(c, img, B_C[0], B_C[1], sx=sx, sy=sy)
    st = draw_thrown(cv, B_THROW[0], t, place, img_now=img)
    if st is None or st[0] == 'fly':
        return
    pts = LU.bulb_inside_pts(*B_C)
    if Bb['burn'] <= t < Bb['burn'] + 0.6:
        aa = S.ease_back(S.seg(t, Bb['burn'], Bb['burn'] + 0.12)) * (1 - S.seg(t, Bb['burn'] + 0.45, Bb['burn'] + 0.6))
        S.glow_fast(cv, pts['fil'][0], pts['fil'][1], 120, (255, 230, 160), 0.9 * (1 - S.seg(t, Bb['burn'], Bb['burn'] + 0.3)))
        S.paste_center(cv, burst('¡PFF!', 40), pts['fil'][0] + 150, pts['fil'][1] - 80, scale=aa)
    lbl(cv, 'FILAMENTO', B_C[0], 400, pop_in(t, Bb['in'] + 0.5) * (1 - S.seg(t, Bb['burn'], Bb['burn'] + 0.2)), (255, 230, 150), 26)
    if t >= Bb['burn']:
        lbl(cv, 'SE QUEMÓ ✗', B_C[0], 400, pop_in(t, Bb['burn'] + 0.1), (255, 120, 110), 28)
    if t >= Bb['shunt']:
        lbl(cv, 'ALAMBRITO ESCONDIDO', B_C[0] + 10, pts['shunt'][1] + 70, pop_in(t, Bb['shunt']), (255, 230, 90), 28)
    if t >= Bb['row']:
        aa = pop_in(t, Bb['row'], 0.35)
        for k in range(7):
            x = 470 + k * 68
            col = LU.COLS[k % len(LU.COLS)]
            on = 0.0 if k == 3 else 1.0
            LU.draw_bulb(cv, x, 1040, col, on, 52, scale=aa)
        lbl(cv, 'LOS DEMÁS: ¡PRENDIDOS!', 680, 1110, aa, (140, 240, 160), 26)


# ======================= escena K: el intermitente (frase 5) =======================
Kk = {}
K_C = (660, 600)
def setup_K():
    Kk['in'] = T_B_SLAP + 0.12
    Kk['lam'] = KW(5, 'LÁMINA') - 0.1
    Kk['cycle'] = KW(5, 'calienta') - 0.25
    Kk['l1'] = KW(5, 'calienta') - 0.1
    Kk['l2'] = KW(5, 'enfría') - 0.1
    Kk['row'] = KW(5, 'titila') - 0.2
    add_throw(Kk['in'], K_C, lambda t: LU.blinker_inside(0, 0, 1), side='l', dur=0.42, land_sfx='block')
    ev(Kk['lam'], 'pop', 0.4, 0.2)
    # clic de la lámina en cada corte / conexión
    per = 1.6
    tt = Kk['cycle']
    while tt < T_K_SLAP:
        ev(tt + 0.45 * per, 'click', 0.18, 0.2)
        ev(tt + per - 0.02, 'click', 0.14, 0.2)
        tt += per
    add_slap(T_K_SLAP)
K_THROW = []

def draw_K(cv, t, at=None):
    if not K_THROW or t < Kk['in'] or t > T_K_SLAP + 1.0:
        return
    if t >= T_K_SLAP and at is None:
        shattered(cv, draw_K, T_K_SLAP, t, 9, y0=280, y1=1140)
        return
    heat, bend, on = LU.blink_cycle(t, Kk['cycle'])
    img = LU.blinker_inside(heat, bend, on)
    def place(c, sx, sy):
        if on > 0.5:
            S.glow_fast(c, K_C[0], K_C[1] - 160, 280, (255, 170, 120), 0.32)
        S.paste_center(c, img, K_C[0], K_C[1], sx=sx, sy=sy)
    st = draw_thrown(cv, K_THROW[0], t, place, img_now=img)
    if st is None or st[0] == 'fly':
        return
    lbl(cv, 'LÁMINA', K_C[0] - 10, 400, pop_in(t, Kk['lam']), (150, 210, 255), 30)
    if t >= Kk['l1']:
        lbl(cv, 'SE CALIENTA → SE DOBLA → CORTA', K_C[0], 930, pop_in(t, Kk['l1']), (255, 140, 110), 26)
    if t >= Kk['l2']:
        lbl(cv, 'SE ENFRÍA → CONECTA', K_C[0], 985, pop_in(t, Kk['l2']), (150, 210, 255), 26)
    if t >= Kk['row']:
        aa = pop_in(t, Kk['row'], 0.35)
        for k in range(7):
            x = 470 + k * 68
            col = LU.COLS[k % len(LU.COLS)]
            LU.draw_bulb(cv, x, 1075, col, on, 52, scale=aa)


# ======================= escena E: el LED gasta menos (frase 6) =======================
Ee = {}
E_C = (680, 640)
def setup_E():
    Ee['in'] = T_K_SLAP + 0.12
    Ee['led'] = KW(6, 'LED') - 0.05
    Ee['less'] = KW(6, 'MENOS') - 0.1
    add_throw(Ee['in'], E_C, lambda t: LU.energy_bars(1.0, 0.0), side='l', dur=0.42, land_sfx='block')
    ev(Ee['in'] + 0.45, 'roll', 0.3, 0.0, dur=0.5); ev(Ee['led'], 'roll', 0.3, 0.3, dur=0.4)
    ev(Ee['less'], 'block', 0.55, 0.4, pitch=0.9)
    add_slap(T_E_SLAP)
E_THROW = []

def draw_E(cv, t, at=None):
    if not E_THROW or t < Ee['in'] or t > T_E_SLAP + 1.0:
        return
    if t >= T_E_SLAP and at is None:
        shattered(cv, draw_E, T_E_SLAP, t, 11, y0=330, y1=1000)
        return
    land = Ee['in'] + 0.42
    ki = S.ease_out(S.seg(t, land, land + 0.6))
    kl = S.ease_out(S.seg(t, Ee['led'], Ee['led'] + 0.5))
    img = LU.energy_bars(max(0.02, ki), kl)
    st = draw_thrown(cv, E_THROW[0], t, lambda c, sx, sy: S.paste_center(c, img, E_C[0], E_C[1], sx=sx, sy=sy), img_now=LU.energy_bars(1.0, 0.0))
    if st is None or st[0] == 'fly':
        return
    if t >= Ee['less']:
        S.paste_center(cv, stamp_img('−70 %', 64, (60, 200, 110)), 880, 470, scale=pop_in(t, Ee['less'], 0.3), angle=-0.12)


# ======================= escena L: los LED son diodos (frase 7) =======================
Ll = {}
L_LED = (560, 600)
L_SYM = (850, 600)
def setup_L():
    Ll['in'] = T_E_SLAP + 0.12
    Ll['sym'] = KW(7, 'DIODOS') - 0.1
    Ll['cap4'] = KW(7, 'capítulo') - 0.1
    Ll['dir'] = KW(7, 'SENTIDO') - 0.3
    add_throw(Ll['in'], L_LED, lambda t: LU.led((255, 70, 70), 1.0, 300), side='l', dur=0.42, land_sfx='block')
    ev(Ll['sym'], 'pop', 0.4, 0.4); ev(Ll['cap4'], 'chime', 0.3, 0.3); ev(Ll['dir'], 'zap', 0.3, 0.3)
    add_slap(T_D_SLAP)
L_THROW = []

def draw_L(cv, t, at=None):
    if not L_THROW or t < Ll['in'] or t > T_D_SLAP + 1.0:
        return
    if t >= T_D_SLAP and at is None:
        shattered(cv, draw_L, T_D_SLAP, t, 13, y0=330, y1=1000)
        return
    img = LU.led((255, 70, 70), 1.0, 300)
    def place(c, sx, sy):
        S.glow_fast(c, L_LED[0], L_LED[1] - 80, 170, (255, 110, 100), 0.4)
        S.paste_center(c, img, L_LED[0], L_LED[1], sx=sx, sy=sy)
    st = draw_thrown(cv, L_THROW[0], t, place, img_now=img)
    if st is None or st[0] == 'fly':
        return
    if t >= Ll['sym']:
        a = pop_in(t, Ll['sym'], 0.3)
        S.paste_center(cv, LU.diode_symbol(260), L_SYM[0], L_SYM[1], scale=a)
        lbl(cv, 'LED = DIODO', L_SYM[0], L_SYM[1] - 110, a, (255, 230, 150), 30)
    if t >= Ll['cap4']:
        lbl(cv, 'CAP. 4 · EL DIODO', 700, 400, pop_in(t, Ll['cap4']), (255, 220, 120), 30)
    if t >= Ll['dir']:
        a = pop_in(t, Ll['dir'], 0.3)
        l = D.L(W, 200)
        LU_w = [(430, 100), (1040, 100)]
        l.line(LU_w, (232, 232, 232, 255), 6)
        curr_squares(l, LU_w, t, 7, 0.45, a, oy=0, col=LU.CURR, size=9)
        cv.alpha_composite(l.done(), (0, 760))
        S.paste_center(cv, LU.diode_symbol(200), 735, 860, scale=a)
        lbl(cv, 'SOLO ASÍ  →  ✓', 735, 950, a, (140, 240, 160), 28)
        lbl(cv, '←  AL REVÉS: NO PASA ✗', 735, 1010, pop_in(t, Ll['dir'] + 0.4), (255, 130, 120), 24)


# ======================= escena A: dos grupos al revés y la cajita (frase 8) =======================
Aa = {}
A_BOX = (470, 630)
A_TOP, A_BOT = 470, 790
A_X = [640 + k * 75 for k in range(6)]
def setup_A():
    Aa['in'] = T_D_SLAP + 0.12
    Aa['lado'] = KW(8, 'lado') - 0.1
    Aa['rev'] = KW(8, 'REVÉS') - 0.1
    Aa['flip'] = KW(8, 'VOLTEA') - 0.05
    Aa['dance'] = KW(8, 'luego') - 0.1
    add_throw(Aa['in'], A_BOX, lambda t: LU.control_box(230, 0, 0, True), side='l', dur=0.42, land_sfx='block')
    ev(Aa['lado'], 'pop', 0.35, 0.3); ev(Aa['rev'], 'pop', 0.35, 0.4, f0=700, f1=300)
    ev(Aa['flip'] - 0.15, 'click', 0.4, panx(A_BOX[0]))
    tt = Aa['flip']
    while tt < T_A_SLAP:
        ev(tt, 'click', 0.12, panx(A_BOX[0])); tt += 0.5
    SPINS.append((Aa['dance'], 0.55)); JUMPS.append((Aa['dance'] + 0.55, 0.4, 45))
    ev(Aa['dance'], 'whoosh', 0.35, 0.0)
    add_slap(T_A_SLAP)
A_THROW = []

def polarity(t):
    """+1: el cable de arriba es +, prenden los rojos (miran hacia abajo); -1: los verdes"""
    if t < Aa['flip']:
        return 1 if t < Aa['rev'] else -1
    return 1 if int((t - Aa['flip']) / 0.5) % 2 == 0 else -1

def draw_A(cv, t, at=None):
    if not A_THROW or t < Aa['in'] or t > T_A_SLAP + 1.0:
        return
    if t >= T_A_SLAP and at is None:
        shattered(cv, draw_A, T_A_SLAP, t, 15, y0=330, y1=1060)
        return
    lid = S.seg(t, Aa['in'] + 0.5, Aa['in'] + 0.8)
    chip = 1.0 if t >= Aa['flip'] else 0.3
    box = LU.control_box(230, lid, chip, lid < 0.5)
    land = Aa['in'] + 0.42
    if t >= land:
        a = pop_in(t, land, 0.35)
        pol = polarity(t)
        l = D.L(W, H)
        for y in (A_TOP, A_BOT):
            l.line([(A_BOX[0] + 100, A_BOX[1] - 20 + (y - A_TOP) * 0.15), (A_BOX[0] + 130, y), (1040, y)], (232, 232, 232, int(255 * a)), 6)
        for k, x in enumerate(A_X):
            l.line([(x, A_TOP), (x, 555)], (205, 210, 218, int(255 * a)), 4)
            l.line([(x, 705), (x, A_BOT)], (205, 210, 218, int(255 * a)), 4)
        if t >= Aa['lado']:
            # corriente: del + al − pasando por los LED que conducen
            for k, x in enumerate(A_X):
                red = (k % 2 == 0)
                cond = (red and pol > 0) or ((not red) and pol < 0)
                if cond:
                    path = [(x, A_TOP), (x, A_BOT)] if pol > 0 else [(x, A_BOT), (x, A_TOP)]
                    curr_squares(l, path, t + k * 0.1, 3, 0.9, a, col=LU.CURR, size=7)
        cv.alpha_composite(l.done())
        for k, x in enumerate(A_X):
            red = (k % 2 == 0)
            col = (255, 70, 70) if red else (70, 220, 110)
            on = 0.0
            if t >= Aa['lado']:
                on = 1.0 if ((red and pol > 0) or ((not red) and pol < 0)) else 0.0
            if on > 0:
                S.glow_fast(cv, x, 630, 80, col, 0.5)
            S.paste_center(cv, LU.led(col, on, 150, down=red), x, 630, scale=a)
            # flechita de sentido
            if t >= (Aa['lado'] if red else Aa['rev']):
                ar = D.L(40, 40)
                if red:
                    ar.poly([(6, 8), (34, 8), (20, 34)], fill=col + (255,))
                else:
                    ar.poly([(6, 32), (34, 32), (20, 6)], fill=col + (255,))
                S.paste_center(cv, ar.done(), x + 30, 630, scale=pop_in(t, Aa['lado'] if red else Aa['rev'], 0.25))
        # signos + / − que se voltean
        top_s, bot_s = ('+', '−') if pol > 0 else ('−', '+')
        lbl(cv, top_s, 1050, A_TOP - 40, a, (255, 230, 120) if top_s == '+' else (150, 210, 255), 34)
        lbl(cv, bot_s, 1050, A_BOT + 40, a, (255, 230, 120) if bot_s == '+' else (150, 210, 255), 34)
        if t >= Aa['lado']:
            lbl(cv, 'UNOS HACIA UN LADO', 760, 410, pop_in(t, Aa['lado']) * (1 - S.seg(t, Aa['flip'] - 0.2, Aa['flip'])), (255, 140, 130), 26)
        if t >= Aa['rev']:
            lbl(cv, 'OTROS AL REVÉS', 760, 860, pop_in(t, Aa['rev']), (140, 240, 160), 26)
        if t >= Aa['flip']:
            lbl(cv, 'LA CAJITA VOLTEA LA CORRIENTE', 700, 410, pop_in(t, Aa['flip']), (255, 230, 150), 28)
    st = draw_thrown(cv, A_THROW[0], t, lambda c, sx, sy: S.paste_center(c, box, A_BOX[0], A_BOX[1], sx=sx, sy=sy), img_now=LU.control_box(230, 0, 0, True))


# ======================= escena F: remate (frase 9) =======================
Ff = {}
def setup_F():
    Ff['in'] = P(9) - 0.1
    Ff['t1'] = KW(9, 'SERIE') - 0.15
    Ff['t2'] = KW(9, 'SALVAVIDAS') - 0.25
    Ff['t3'] = KW(9, 'BAILAR') - 0.3
    for k in ('t1', 't2', 't3'):
        ev(Ff[k], 'pop', 0.45, 0.2)
    ev(Ff['t3'] + 0.05, 'chime', 0.35, 0.0)
    GEST.append((P(9) + 0.1, 1.0, 'open'))

def draw_F(cv, t, at=None):
    if t < Ff['t1'] or t > P(10) + 0.1:
        return
    out = 1 - S.ease_in(S.seg(t, P(10) - 0.25, P(10) + 0.1))
    rows = [(Ff['t1'], 450, 'CAMINO EN SERIE', (255, 214, 80), (255, 120, 30)),
            (Ff['t2'], 650, 'ALAMBRITO SALVAVIDAS', (255, 240, 140), (230, 170, 20)),
            (Ff['t3'], 850, 'CAJITA QUE LAS HACE BAILAR', (170, 225, 255), (40, 120, 230))]
    for i, (t0, y, txt, top, bot) in enumerate(rows):
        if t < t0:
            continue
        a = pop_in(t, t0, 0.35) * out
        ix = 470
        if i == 0:
            for k in range(3):
                LU.draw_bulb(cv, ix - 60 + k * 60, y + 10, LU.COLS[k], 1.0, 54, scale=a)
        elif i == 1:
            S.paste_center(cv, LU.bulb_inside(1, 1, 0, t, 1), ix, y, scale=0.32 * a)
        else:
            S.paste_center(cv, LU.control_box(230, 1, 1), ix, y - 20, scale=0.62 * a)
        S.paste_center(cv, S.fancy_text(txt, 40, top=top, bot=bot), 790, y, scale=a)


# ======================= cierre: botones, reto y feliz Navidad =======================
Fin = {}
BTN = {'like': (810, 660), 'sub': (810, 795), 'follow': (810, 930)}
Q_C = (330, 640)

def setup_Fin():
    Fin['btn_in'] = P(10) - 0.4
    Fin['hit'] = {'like': KW(10, 'me gusta'), 'sub': KW(10, 'suscríbete'), 'follow': KW(10, 'sígueme')}
    Fin['q'] = KW(10, 'Reto') - 0.1
    Fin['q2'] = KW(10, 'MITAD') - 0.1
    Fin['q3'] = KW(10, 'caminos') - 0.2
    Fin['xmas'] = KW(10, 'Navidad') - 0.3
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
    ev(Fin['q2'], 'switch', 0.4, 0.0); ev(Fin['q3'], 'pop', 0.4, panx(Q_C[0]))
    ev(Fin['xmas'], 'chime', 0.45, 0.0)
    for k in range(5):
        ev(Fin['xmas'] + 0.1 + k * 0.07, 'tink', 0.15, -0.6 + 0.3 * k, f=3000 + 350 * k)
    GEST.append((KW(10, 'caminos'), 0.9, 'chin'))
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
        kk = (1 - out)
        S.paste_center(cv, LU.reto_card(400), x, Q_C[1], scale=kk)
        S.paste_center(cv, D.label('RETO', 30, fill=(255, 220, 120)), Q_C[0], Q_C[1] - 225,
                       scale=S.ease_back(S.seg(t, Fin['q'] + 0.2, Fin['q'] + 0.5)) * kk)
        if t >= Fin['q2']:
            a = S.ease_back(S.seg(t, Fin['q2'], Fin['q2'] + 0.3)) * kk
            S.paste_center(cv, D.label('SE APAGA LA MITAD', 26, fill=(255, 130, 120)), Q_C[0] + 20, Q_C[1] + 225, scale=a)
        if t >= Fin['q3']:
            a = S.ease_back(S.seg(t, Fin['q3'], Fin['q3'] + 0.3)) * kk
            S.paste_center(cv, D.label('¿CUÁNTOS CAMINOS TIENE?', 28, fill=(255, 255, 255)), Q_C[0] + 20, Q_C[1] + 282, scale=a)
    if Fin['xmas'] <= t < T_END_SNAP + 0.4:
        a = S.ease_back(S.seg(t, Fin['xmas'], Fin['xmas'] + 0.35)) * (1 - S.ease_in(S.seg(t, T_END_SNAP + 0.05, T_END_SNAP + 0.35)))
        bump = 1 + 0.08 * S.jelly(t - Fin['xmas'] - 0.35, 3, 5)
        S.paste_center(cv, S.fancy_text('¡FELIZ NAVIDAD!', 84, top=(255, 120, 110), bot=(200, 30, 40), outline=(60, 6, 10)), 540, 410, scale=a * bump)


def setup_all():
    setup_walks()
    setup_title()
    setup_wrap()
    setup_H()
    setup_S()
    setup_B(); B_THROW.append(THROWS[-1])
    setup_K(); K_THROW.append(THROWS[-1])
    setup_E(); E_THROW.append(THROWS[-1])
    setup_L(); L_THROW.append(THROWS[-1])
    setup_A(); A_THROW.append(THROWS[-1])
    setup_F()
    setup_Fin()
    react = [
        (T_PLUG + 0.06, 0.4, 40, None),                    # ¡se prendió!
        (Bb['row'] + 0.1, 0.4, 0, 'thumbs'),               # los demás siguen prendidos
        (Ee['less'] + 0.05, 0.4, 45, 'thumbs'),            # −70 %
        (KW(9, 'BAILAR') + 0.1, 0.45, 65, 'up'),           # remate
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


def render_frame(t):
    pose, x, yf, light, glow = char_state(t)
    cv = bg_at(t, light)
    LB.draw_anim(cv, t, light)
    sw = 0.0
    if t >= T_END_SNAP:
        sw = 0.04 * math.sin((t - T_END_SNAP) * 5) * math.exp(-(t - T_END_SNAP))
    S.draw_lamp(cv, on=max(0.0, (light - 0.2) / 0.8), swing=sw)
    if light > 0.25:
        S.glow_fast(cv, S.LAMP_X + math.sin(sw) * S.LAMP_Y, math.cos(sw) * S.LAMP_Y + 22, 90, (255, 230, 150), 0.6 * (light - 0.2) / 0.8)
    if t >= T_TITLE_FLY + 0.4 and t < T_END_SNAP + 0.1:
        S.draw_label(cv, LABEL_TXT, alpha=S.seg(t, T_TITLE_FLY + 0.4, T_TITLE_FLY + 0.6) * light)
    draw_outlet(cv, t)
    # ----- modo esquina (planos cercanos) -----
    ck = corner_k(t)
    xr = x + (150 - x) * ck
    scl = S.SCALE * (1 - 0.3 * ck)
    draw_string(cv, t, xr, yf, 'back')
    # ----- escenas -----
    draw_H(cv, t)
    draw_S(cv, t)
    draw_B(cv, t)
    draw_K(cv, t)
    draw_E(cv, t)
    draw_L(cv, t)
    draw_A(cv, t)
    draw_F(cv, t)
    draw_title(cv, t)
    # ----- sombra -----
    if light > 0.05:
        h = S.FLOOR_Y - yf
        sh_w = 150 * max(0.4, 1 - h / 600) * (1 - 0.3 * ck)
        d = ImageDraw.Draw(cv, 'RGBA')
        d.ellipse([xr - sh_w, S.FLOOR_Y - 14, xr + sh_w, S.FLOOR_Y + 12], fill=(0, 0, 0, int(110 * light * max(0.3, 1 - h / 500))))
    # ----- personaje -----
    char_light = 0.32 + 0.68 * light if t < T_END_SNAP + 1.3 else 0.32
    if t < T_UNWRAP + 0.9:
        char_light = max(char_light, 0.55 + 0.25 * S.seg(t, T_PLUG, T_PLUG + 0.2))
    CH.render(cv, pose, dict(scale=scl, ox=xr, oy=yf, view_yaw=0.12 * math.sin(t * 0.2)), light=char_light, t=t)
    draw_string(cv, t, xr, yf, 'front')
    draw_Fin(cv, t)
    sub, si = TL.subtitle_at(t)
    if sub and t < T_END_SNAP + 0.2:
        S.draw_subtitle(cv, sub)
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
