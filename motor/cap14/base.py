#!/usr/bin/env python3
# Motor común de escenas (sacado del cap. 13) para los capítulos 14, 15 y 16.
# El capítulo pone sus datos en este módulo (B.EXPR, B.WALKS, B.DRAWERS, ...) y este dibuja al personaje,
# los gestos, los lanzamientos, los manotazos que rompen los diagramas, los botones finales y el apagado.
import math
import random
import numpy as np
from PIL import Image, ImageDraw
import scene as S
import diagrams as D
import char3d as C
from timeline import TL, PHRASES

W, H = S.W, S.H
FPS = S.FPS
CH = C.Character()
HOME_X = 230
INTRO_X = 230
LABEL_TXT = ''
NP = len(PHRASES)

P = lambda i: TL.s(i)
E = lambda i: TL.e(i)
KW = TL.kw

# tiempos que pone el capítulo
T_LIGHT = 0.5            # se prende la luz
T_TITLE_FLY = P(1) + 0.15
T_WALK_HOME = P(1) + 0.2
T_END_SNAP = E(NP - 1) + 0.6
T_END = TL.END
DC = (650, 600)          # centro de la zona de diagramas

# ======================= eventos de sonido =======================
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
    for i in range(NP):
        if P(i) <= t <= E(i):
            return 0.35 + 0.35 * abs(math.sin(t * 17)) * abs(math.sin(t * 5.3))
    return 0.0

def speaking(t):
    for i in range(NP):
        if P(i) - 0.05 <= t <= E(i) + 0.05:
            return i
    return None

EXPR = [(0.0, 'curioso')]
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
    L_ = math.hypot(dx, dyu)
    if side == 'l':
        pz = math.atan2(dx, -dyu)
        pose.larm = (0.0, 0.0, pz); pose.lelbow = 0.0
        pose.larm_len = max(1.0, min(maxlen, L_ / (12 * S.SCALE)))
    else:
        pz = math.atan2(-dx, -dyu)
        pose.rarm = (0.0, 0.0, pz); pose.relbow = 0.0
        pose.rarm_len = max(1.0, min(maxlen, L_ / (12 * S.SCALE)))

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


WALKS = []
def pos_x(t):
    x = INTRO_X
    for a, b, x0, x1 in WALKS:
        if t >= b:
            x = x1
        elif t >= a:
            u = S.ease_io((t - a) / (b - a))
            return x0 + (x1 - x0) * u, (a, b, x0, x1)
    return x, None

def make_walks(plan):
    """plan: lista de (t0, x_destino, duración)"""
    x = INTRO_X
    for t0, x1, d in plan:
        WALKS.append((t0, t0 + d, x, x1))
        n = max(2, int(abs(x1 - x) / 60))
        for k in range(n):
            ev(t0 + 0.1 + k * (d - 0.2) / max(1, n - 1), 'step', 0.4, panx(x + (x1 - x) * k / max(1, n - 1)), heavy=0.75)
        x = x1


# ---- ganchos que pone el capítulo ----
def intro_pose(p, t, x, yf):
    pass

DIAGRAM_WINDOWS = []
def diagram_active(t):
    return any(a <= t < b for a, b in DIAGRAM_WINDOWS)

def light_at(t):
    if t > T_END_SNAP + 0.05:
        return 0.0
    if t < T_LIGHT:
        return 0.13
    return 0.13 + 0.87 * S.ease_out(S.seg(t, T_LIGHT, T_LIGHT + 0.18))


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
            elif kind == 'stop':
                tp.larm = (1.45, 0, 1.0); tp.lelbow = 0.9
                blend_arm(p, 'l', tp, k)
                p.lean -= 0.06 * k
            elif kind == 'shade':
                tp.rarm = (2.3, 0, -0.55); tp.relbow = 1.6
                blend_arm(p, 'r', tp, k)
                p.head = (p.head[0] + 0.12 * k, p.head[1], p.head[2])
            elif kind == 'ears':
                tp.larm = (1.2, 0, 1.3); tp.lelbow = 2.2; tp.rarm = (1.2, 0, 1.3); tp.relbow = 2.2
                blend_arm(p, 'l', tp, k); blend_arm(p, 'r', tp, k)
                p.sy *= 1 - 0.04 * k
            elif kind == 'laugh':
                tp.larm = (0.9, 0, -0.5); tp.lelbow = 1.5; tp.rarm = (0.9, 0, -0.5); tp.relbow = 1.5
                blend_arm(p, 'l', tp, k); blend_arm(p, 'r', tp, k)
                p.lean += 0.05 * k * math.sin(t * 22)
                p.head = (p.head[0] - 0.15 * k, p.head[1], p.head[2] + 0.06 * k * math.sin(t * 18))
            elif kind == 'chest':
                tp.larm = (1.6, 0, -0.35); tp.lelbow = 1.9; tp.rarm = (1.6, 0, -0.35); tp.relbow = 1.9
                blend_arm(p, 'l', tp, k); blend_arm(p, 'r', tp, k)
            elif kind == 'shrug':
                tp.larm = (0.4, 0, 1.2); tp.lelbow = 1.4; tp.rarm = (0.4, 0, 1.2); tp.relbow = 1.4
                blend_arm(p, 'l', tp, k); blend_arm(p, 'r', tp, k)
                p.head = (p.head[0], p.head[1], p.head[2] + 0.15 * k)
            elif kind == 'facepalm':
                tp.rarm = (2.0, 0, -0.45); tp.relbow = 2.1
                blend_arm(p, 'r', tp, k)
                p.head = (p.head[0] - 0.18 * k, p.head[1], p.head[2])
    # despedida
    a = KW(NP - 1, 'Nos') + 0.15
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
def add_throw(t0, target, side='l', dur=0.45, arc=180, spin=1.0, land_sfx='block', pitch=1.0):
    THROWS.append(dict(t0=t0, dur=dur, target=target, side=side, arc=arc, spin=spin))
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

def thrown(cv, th, t, img, scale=1.0, alpha=1.0):
    """dibuja 'img' lanzada por el personaje; al llegar rebota como gelatina en su destino"""
    st = throw_state(th, t)
    if st is None:
        return None
    if st[0] == 'fly':
        S.paste_center(cv, img, st[1], st[2], scale=st[4] * scale, angle=st[3], alpha=alpha)
        S.speed_lines(cv, st[1] - 30, st[2] + 20, st[1] - 120, st[2] + 60, n=3, color=(255, 255, 255, 90), width=3, seed=int(th['t0'] * 10))
    else:
        S.paste_center(cv, img, th['target'][0], th['target'][1], sx=st[1] * scale, sy=st[2] * scale, alpha=alpha)
    return st


def curr_squares(cv, pts, t, n, speed, on=1.0, col=None, size=8):
    col = col or D.CURR
    d = ImageDraw.Draw(cv, 'RGBA')
    for k in range(n):
        p = D.along(pts, (t * speed + k / n) % 1.0)
        d.rectangle([p[0] - size, p[1] - size, p[0] + size, p[1] + size], fill=col + (int(255 * on),))


# ======================= paneles: aparecen, y al cambiar de tema se rompen de un manotazo =======================
PANELS = []   # dict(a, b, fn, slap, seed, y0, y1)
def add_panel(a, b, fn, slap=True, seed=None, y0=230, y1=1060):
    PANELS.append(dict(a=a, b=b, fn=fn, slap=slap, seed=seed if seed is not None else len(PANELS) * 7 + 3, y0=y0, y1=y1))
    if slap:
        add_slap(b)

_cap_cache = {}
def draw_panels(cv, t):
    for pn in PANELS:
        if t < pn['a']:
            continue
        if t < pn['b']:
            pn['fn'](cv, t)
        elif pn['slap'] and t < pn['b'] + 1.0:
            key = id(pn)
            if key not in _cap_cache:
                tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                pn['fn'](tmp, pn['b'] - 0.01)
                _cap_cache[key] = tmp.crop((0, pn['y0'], W, pn['y1']))
            D.shatter(cv, _cap_cache[key], 0, pn['y0'], t - pn['b'], seed=pn['seed'], tile=64, push=(300, -100))
        elif not pn['slap'] and t < pn['b'] + 0.35:
            # se encoge y desaparece
            tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            pn['fn'](tmp, pn['b'] - 0.01)
            k = 1 - S.ease_in(S.seg(t, pn['b'], pn['b'] + 0.3))
            if k > 0.02:
                S.paste_center(cv, tmp, W / 2, H / 2, scale=0.6 + 0.4 * k, alpha=k)

def add_slap(ts):
    SLAPS.append((ts, 'l'))
    ev(ts, 'whoosh', 0.5, 0.2); ev(ts + 0.05, 'crumble', 0.7, 0.2)

def pop_in(t, t0, d=0.3):
    return S.ease_back(S.seg(t, t0, t0 + d))

def fade_win(t, a, b, din=0.3, dout=0.3):
    if t < a or t > b + dout:
        return 0.0
    return S.ease_back(S.seg(t, a, a + din)) * (1 - S.ease_in(S.seg(t, b, b + dout)))

_stc = {}
def stamp_img(txt, size=40, col=(230, 60, 60)):
    key = ('stamp', txt, size, col)
    if key not in _stc:
        f = S.font(size)
        w, h, b = S.text_size(txt, f)
        l = D.L(w + 60, size + 50)
        l.rrect([8, 8, w + 52, size + 42], 10, fill=(255, 255, 255, 50), outline=col + (255,), width=6)
        l.text(((w + 60) / 2, (size + 50) / 2), txt, size, fill=col)
        _stc[key] = l.done()
    return _stc[key]

def stamp(cv, t, t0, txt, x, y, size=46, col=(230, 60, 60), angle=-0.08, out=1.0):
    """sello que cae de golpe (grande → normal)"""
    if t < t0:
        return
    k = S.seg(t, t0, t0 + 0.18)
    S.paste_center(cv, stamp_img(txt, size, col), x, y, scale=(2.2 - 1.2 * S.ease_out(k)) * out, angle=angle, alpha=min(1, k * 3) * out)

def burst(txt, size=70, col=(225, 40, 40)):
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
        l.text(c, txt, size, fill=col, black=True, stroke=3, stroke_fill=(60, 10, 10))
        _stc[key] = l.done()
    return _stc[key]

def burst_at(cv, t, t0, txt, x, y, size=60, d=0.9, angle=0.08):
    if t0 <= t < t0 + d:
        a = S.ease_back(S.seg(t, t0, t0 + 0.15)) * (1 - S.seg(t, t0 + d - 0.2, t0 + d))
        S.paste_center(cv, burst(txt, size), x, y, scale=a, angle=angle)

def lbl(cv, txt, x, y, a, col=(255, 255, 255), size=24):
    if a > 0.01:
        S.paste_center(cv, D.label(txt, size, fill=col), x, y, scale=a)

def big_text(txt, size, top, bot, outline):
    key = ('big', txt, size, top, bot, outline)
    if key not in _stc:
        _stc[key] = S.fancy_text(txt, size, top=top, bot=bot, outline=outline)
    return _stc[key]

def line_layer(cv, pts, col, width, alpha=1.0):
    l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    d.line(pts, fill=col + (int(255 * alpha),), width=width, joint='curve')
    cv.alpha_composite(l)


# ======================= título (en pantalla desde el cuadro 0) =======================
TITLE = None   # (img_a, img_b) que pone el capítulo
def draw_title(cv, t):
    if TITLE is None or t >= T_TITLE_FLY + 0.5:
        return
    fly = S.ease_in(S.seg(t, T_TITLE_FLY, T_TITLE_FLY + 0.45))
    ya = 268 + (S.ROOM_T + 46 - 268) * fly; yb = 372 + (S.ROOM_T + 46 - 372) * fly
    sc = 1 - 0.75 * fly
    bump = TITLE_BUMP(t) if TITLE_BUMP else 1.0
    S.paste_center(cv, TITLE[0], 540, ya, scale=sc * bump, alpha=1 - fly * 0.9)
    S.paste_center(cv, TITLE[1], 540, yb, scale=sc, alpha=1 - fly * 0.9)
TITLE_BUMP = None


# ======================= cierre: botones y reto =======================
Fin = {}
BTN = {'like': (810, 600), 'sub': (810, 735), 'follow': (810, 870)}
Q_C = (330, 560)
RETO_IMG = None   # función t -> imagen del reto (la pone el capítulo)

def setup_Fin(reto_word):
    i = NP - 1
    Fin['btn_in'] = P(i) - 0.4
    Fin['hit'] = {'like': KW(i, 'me gusta'), 'sub': KW(i, 'suscríbete'), 'follow': KW(i, 'sígueme')}
    Fin['q'] = KW(i, reto_word) - 0.2
    for j, k in enumerate(('like', 'sub', 'follow')):
        ev(Fin['btn_in'] + j * 0.1, 'pop', 0.35, 0.4)
        th = Fin['hit'][k]
        JUMPS.append((th - 0.3, 0.55, 70))
        POINTS.append((th - 0.12, th + 0.08, 'l', (lambda kk: (lambda t: (BTN[kk][0] - 180, BTN[kk][1])))(k)))
        ev(th, 'click', 0.6, 0.5); ev(th + 0.02, 'pop', 0.4, 0.5, f0=600, f1=1400)
        if k == 'sub':
            ev(th + 0.05, 'bell', 0.6, 0.5)
        ev(th - 0.3 + 0.55, 'step', 0.5, panx(300))
    ev(Fin['q'], 'whoosh', 0.4, panx(Q_C[0])); ev(Fin['q'] + 0.3, 'block', 0.5, panx(Q_C[0]))
    ev(T_END_SNAP, 'snap', 0.9, -0.2)
    ev(T_END_SNAP + 0.05, 'switch', 0.5, 0.0)
    ev(T_END_SNAP + 1.35, 'tvoff', 0.8, 0.0)

def draw_Fin(cv, t):
    if not Fin:
        return
    if t >= Fin['btn_in'] and t < T_END_SNAP + 0.4:
        for j, k in enumerate(('like', 'sub', 'follow')):
            s = S.ease_back(S.seg(t, Fin['btn_in'] + j * 0.1, Fin['btn_in'] + j * 0.1 + 0.35)) * (1 - S.ease_in(S.seg(t, T_END_SNAP + 0.05, T_END_SNAP + 0.35)))
            th = Fin['hit'][k]
            pressed = 1.0 if t >= th else 0.0
            sq = 1 - 0.25 * S.jelly(t - th, 3, 6) if t >= th else 1.0
            S.paste_center(cv, D.end_button(k, pressed), BTN[k][0], BTN[k][1], scale=s, sx=2 - sq, sy=sq)
    if RETO_IMG and Fin['q'] <= t < T_END_SNAP + 0.4:
        out = S.ease_in(S.seg(t, T_END_SNAP + 0.05, T_END_SNAP + 0.35))
        u = S.seg(t, Fin['q'], Fin['q'] + 0.35)
        x = Q_C[0] - 500 * (1 - S.ease_out(u))
        S.paste_center(cv, RETO_IMG(t), x, Q_C[1], scale=1 - out)


# ======================= fondo y cuadro final =======================
import lab as LB

def bg_at(t, light):
    L_ = LB.layers()
    base, arr = L_['full'], L_['full_np']
    if light >= 0.999:
        return base.copy()
    if light <= 0.001:
        return Image.new('RGBA', (W, H), (0, 0, 0, 255))
    return Image.fromarray((arr * light).astype(np.uint8), 'RGB').convert('RGBA')

DRAWERS_BACK = []    # funciones (cv, t) detrás de los paneles (p. ej. la intro)
DRAWERS_FRONT = []   # funciones (cv, t) delante del personaje
CHAR_LIGHT = None    # función t -> luz del personaje (opcional)
SWING = None         # función t -> vaivén extra de la lámpara

def render_frame(t):
    pose, x, yf, light, glow = char_state(t)
    cv = bg_at(t, light)
    LB.draw_anim(cv, t, light)
    sw = 0.0
    if t >= T_END_SNAP:
        sw = 0.04 * math.sin((t - T_END_SNAP) * 5) * math.exp(-(t - T_END_SNAP))
    if T_LIGHT <= t < T_LIGHT + 1.6:
        sw += 0.06 * math.sin((t - T_LIGHT) * 6) * math.exp(-(t - T_LIGHT) * 2.0)
    if SWING:
        sw += SWING(t)
    S.draw_lamp(cv, on=1.0 if light > 0.5 else 0.0, swing=sw)
    if light > 0.5:
        S.glow_fast(cv, S.LAMP_X + math.sin(sw) * S.LAMP_Y, math.cos(sw) * S.LAMP_Y + 22, 90, (255, 230, 150), 0.6 * light)
    if t >= T_TITLE_FLY + 0.4 and t < T_END_SNAP + 0.1:
        S.draw_label(cv, LABEL_TXT, alpha=S.seg(t, T_TITLE_FLY + 0.4, T_TITLE_FLY + 0.6) * light)
    for fn in DRAWERS_BACK:
        fn(cv, t)
    draw_panels(cv, t)
    draw_title(cv, t)
    if light > 0.05:
        h = S.FLOOR_Y - yf
        sh_w = 150 * max(0.4, 1 - h / 600)
        d = ImageDraw.Draw(cv, 'RGBA')
        d.ellipse([x - sh_w, S.FLOOR_Y - 14, x + sh_w, S.FLOOR_Y + 12], fill=(0, 0, 0, int(110 * light * max(0.3, 1 - h / 500))))
    if CHAR_LIGHT:
        char_light = CHAR_LIGHT(t, light)
    elif t < T_LIGHT:
        char_light = 0.45
    elif t < T_END_SNAP + 1.3:
        char_light = 0.32 + 0.68 * light
    else:
        char_light = 0.32
    CH.render(cv, pose, dict(scale=S.SCALE, ox=x, oy=yf, view_yaw=0.12 * math.sin(t * 0.2)), light=char_light, t=t)
    draw_Fin(cv, t)
    for fn in DRAWERS_FRONT:
        fn(cv, t)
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


def react(t0, d, h, kind=None):
    if h > 0:
        JUMPS.append((t0, d, h))
        ev(t0 + d, 'step', 0.45, 0.0, heavy=0.9)
    if kind:
        REACT_ARMS.append((t0, d, kind))
