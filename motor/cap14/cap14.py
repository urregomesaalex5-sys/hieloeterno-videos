#!/usr/bin/env python3
# Capítulo 14: ¿Qué es una TARJETA MADRE? (pedido por @EmmanuelAbaunza-t1s). Vertical 1080x1920, 30 fps.
# Gancho en el segundo 0: laboratorio a oscuras con el título arriba y una torre de PC gigante. A los 0,45 s
# aprieta el botón: ¡BIP!, los ventiladores arrancan, las luces RGB recorren la placa y se prende la lámpara.
# Regla: cada rótulo sale de VERIFICACION.md (códigos M#).
import math
from PIL import Image, ImageDraw
import scene as S
import diagrams as D
import base as B
import pc as PC
from base import P, E, KW, ev, panx, add_throw, thrown, pop_in, lbl, stamp, burst_at, add_panel, big_text, GEST, POINTS, JUMPS, SHAKES, react
from timeline import TL, PHRASES

W, H = S.W, S.H
B.LABEL_TXT = 'CAP. 14 · LA TARJETA MADRE'
OUTNAME = 'cap14_tarjeta_madre.mp4'
B.INTRO_X = 230

# ======================= tiempos clave =======================
T_PRESS = 0.45                         # aprieta el botón: ¡BIP!
B.T_LIGHT = T_PRESS + 0.15
T_BONK = T_PRESS                       # (la música usa este nombre)
T_TITLE = T_PRESS
B.T_TITLE_FLY = P(1) + 0.15
B.T_WALK_HOME = P(1) + 0.2
T_END_SNAP = B.T_END_SNAP
T_END = B.T_END
TOWER_C = (720, 760)

# ======================= intro: la torre (frase 0 y comienzo de la 1) =======================
def setup_intro():
    POINTS.append((0.0, T_PRESS + 0.1, 'l', (TOWER_C[0] + 110, TOWER_C[1] + 250)))
    ev(T_PRESS, 'click', 0.6, panx(TOWER_C[0]))
    ev(T_PRESS + 0.05, 'beep', 0.7, panx(TOWER_C[0]))
    ev(T_PRESS + 0.1, 'fan', 0.35, panx(TOWER_C[0]), dur=2.2)
    ev(T_PRESS + 0.12, 'switch', 0.45, 0.0)
    JUMPS.append((T_PRESS + 0.25, 0.45, 50))
    ev(T_PRESS + 0.7, 'step', 0.45, 0.0, heavy=0.9)
    GEST.append((KW(0, 'DESPIERTA') - 0.1, 0.5, 'shade'))

def draw_intro(cv, t):
    t_out = P(1) + 0.1
    if t > t_out + 0.4:
        return
    on = S.ease_out(S.seg(t, T_PRESS + 0.05, T_PRESS + 0.5))
    k = 1 - S.ease_in(S.seg(t, t_out, t_out + 0.35))
    x = TOWER_C[0] + 500 * (1 - k)
    if on < 0.5:
        S.glow_fast(cv, TOWER_C[0], TOWER_C[1], 420, (120, 180, 255), 0.25)
    S.paste_center(cv, PC.tower(t, on), x, TOWER_C[1] + 40, scale=0.95)
    burst_at(cv, t, T_PRESS + 0.02, '¡BIP!', TOWER_C[0] + 150, TOWER_C[1] - 260, 54, d=0.8)

def intro_pose(p, t, x, yf):
    if t < T_PRESS + 0.1:
        p.head = (p.head[0] - 0.1, p.head[1] + 0.4, p.head[2]); p.look = (1.0, 0.2); p.lean += 0.06
    else:
        j = S.jelly(t - T_PRESS, 3.0, 4.0)
        p.sx *= 1 + 0.05 * j; p.sy *= 1 - 0.05 * j
B.intro_pose = intro_pose


# ======================= frase 1: el comentario y la promesa =======================
P1 = {}
def setup_p1():
    P1['c'] = P(1) + 0.15
    P1['prom'] = KW(1, 'Al final') - 0.1
    ev(P1['c'], 'pop', 0.45, 0.3); ev(P1['prom'], 'whoosh', 0.4, 0.3); ev(P1['prom'] + 0.35, 'block', 0.5, 0.3)
    GEST.append((P1['c'] + 0.1, 0.9, 'present'))

def draw_p1(cv, t):
    k = pop_in(t, P1['c'])
    S.paste_center(cv, D.comment_bubble('¿qué es una targeta madre de una pc?', '@EmmanuelAbaunza-t1s', 560), 640, 430, scale=0.82 * k)
    if t >= P1['prom']:
        u = S.ease_out(S.seg(t, P1['prom'], P1['prom'] + 0.35))
        y = 720 - 500 * (1 - u)
        sw = 0.08 * math.sin((t - P1['prom']) * 4) * math.exp(-(t - P1['prom']) * 1.2)
        S.paste_center(cv, PC.bios_chip(0.0, 320), 690, y + 40, angle=sw)
        lbl(cv, 'AL FINAL: LO PRIMERO QUE DESPIERTA', 690, y + 220, u, (255, 220, 120), 28)


# ======================= frases 2 y 3: la ciudad y sus calles =======================
P2 = {}
CITY = {'cpu': (560, 480), 'ram': (895, 480), 'disco': (730, 830)}
def setup_p23():
    P2['cpu'] = KW(2, 'PROCESADOR') - 0.35
    P2['ram'] = KW(2, 'RAM') - 0.35
    P2['disco'] = KW(2, 'DISCO') - 0.35
    for k in ('cpu', 'ram', 'disco'):
        P2['th_' + k] = add_throw(P2[k], CITY[k], side='l', dur=0.42)
    P2['roads'] = KW(3, 'tarjeta') - 0.1
    P2['map'] = KW(3, 'MAPA')
    P2['sola'] = KW(3, 'SOLA') - 0.2
    ev(P2['roads'], 'marker', 0.4, 0.3, dur=0.9)
    ev(P2['map'], 'chime', 0.35, 0.3)
    ev(P2['sola'], 'boing', 0.3, 0.3, f0=300, f1=150)
    GEST.append((KW(3, 'CONECTA') - 0.1, 0.6, 'open'))
    B.DIAGRAM_WINDOWS.append((P(2) + 1.2, P(3) - 0.2))

def draw_p23(cv, t):
    sola = S.seg(t, P2['sola'], P2['sola'] + 0.3) * (1 - S.seg(t, P2['sola'] + 1.4, P2['sola'] + 1.7))
    if t >= P2['roads']:
        ka = S.ease_io(S.seg(t, P2['roads'], P2['roads'] + 0.5))
        kb = S.ease_io(S.seg(t, P2['roads'] + 0.3, P2['roads'] + 0.8))
        kc = S.ease_io(S.seg(t, P2['roads'] + 0.6, P2['roads'] + 1.1))
        al = 1 - 0.85 * sola
        PC.road(cv, CITY['cpu'], CITY['ram'], ka, al)
        PC.road(cv, CITY['cpu'], CITY['disco'], kb, al)
        PC.road(cv, CITY['ram'], CITY['disco'], kc, al)
        if ka >= 1:
            sq = []
            for (a, b) in (('cpu', 'ram'), ('cpu', 'disco'), ('ram', 'disco')):
                sq.append([CITY[a], CITY[b]])
            for j, pts in enumerate(sq):
                B.curr_squares(cv, pts, t + j * 0.3, 3, 0.6, on=al)
    names = {'cpu': ('PROCESADOR', (255, 210, 120)), 'ram': ('RAM', (150, 230, 170)), 'disco': ('DISCO', (170, 200, 255))}
    for k in ('cpu', 'ram', 'disco'):
        img = PC.building(k, 290)
        wob = 0.12 * math.sin(t * 9 + len(k)) * sola
        st = thrown(cv, P2['th_' + k], t, img.rotate(math.degrees(wob), resample=Image.BICUBIC, expand=True) if sola > 0 else img)
        if st and st[0] == 'land':
            ny = CITY[k][1] + 185
            lbl(cv, names[k][0], CITY[k][0], ny, pop_in(t, P2[k] + 0.45), names[k][1], 28)
            if sola > 0:
                S.paste_center(cv, B.big_text('?', 70, (255, 255, 255), (200, 200, 220), (30, 30, 40)), CITY[k][0] + 110, CITY[k][1] - 150, scale=sola)
    if t >= P2['map']:
        a = pop_in(t, P2['map']) * (1 - sola)
        S.paste_center(cv, big_text('TARJETA MADRE = MAPA DE CALLES', 40, (255, 240, 170), (250, 170, 40), (70, 30, 5)), 680, 300, scale=a * 0.9)
    if sola > 0.05:
        S.paste_center(cv, B.stamp_img('SIN ELLA: CADA UNO SOLO', 34, (230, 70, 70)), 700, 300, scale=sola * 0.9, angle=-0.05)


# ======================= frase 4: el sánduche y las pistas =======================
P4 = {}
def setup_p4():
    P4['sand'] = P(4) + 0.1
    P4['cobre'] = KW(4, 'COBRE') - 0.2
    P4['traces'] = KW(4, 'CAMINOS') - 0.2
    P4['pelo'] = KW(4, 'PELO') - 0.2
    for k in range(7):
        ev(P4['sand'] + 0.2 + k * 0.17, 'block', 0.35, 0.3, pitch=0.9 + 0.05 * k)
    ev(P4['traces'], 'whoosh', 0.4, 0.3)
    ev(P4['pelo'], 'pop', 0.4, 0.3)
    B.DIAGRAM_WINDOWS.append((P(4) + 0.6, P(5) - 0.2))

def draw_p4(cv, t):
    swap = S.ease_io(S.seg(t, P4['traces'], P4['traces'] + 0.35))
    if swap < 1:
        k = S.seg(t, P4['sand'], P4['sand'] + 1.3)
        S.paste_center(cv, PC.sandwich(k), 680, 560, scale=1 - 0.4 * swap, alpha=1 - swap)
        if t >= P4['sand'] + 0.4:
            lbl(cv, 'FIBRA DE VIDRIO', 520, 820, pop_in(t, P4['sand'] + 0.4) * (1 - swap), (130, 230, 150), 26)
        if t >= P4['cobre']:
            lbl(cv, 'CAPAS DE COBRE', 830, 820, pop_in(t, P4['cobre']) * (1 - swap), (255, 190, 110), 26)
            lbl(cv, 'COMO UN SÁNDUCHE', 680, 330, pop_in(t, P4['cobre'] + 0.4) * (1 - swap), (255, 255, 255), 26)
    if swap > 0:
        S.paste_center(cv, PC.traces_view(t), 680, 540, scale=0.6 + 0.4 * swap, alpha=swap)
        lbl(cv, 'CAMINOS DE COBRE: POR AQUÍ VIAJAN LOS DATOS', 680, 300, swap, (255, 220, 120), 24)
    if t >= P4['pelo']:
        S.paste_center(cv, PC.hair_compare(), 680, 860, scale=pop_in(t, P4['pelo']))


# ======================= frases 5 y 6: 12 V → 1 V y los reguladores =======================
P5 = {}
def setup_p56():
    P5['raro'] = P(5) + 0.05
    P5['psu'] = KW(5, '12') - 0.4
    P5['cpu'] = KW(5, 'procesador') - 0.3
    P5['th_psu'] = add_throw(P5['psu'], (530, 560), side='l', dur=0.42)
    P5['th_cpu'] = add_throw(P5['cpu'], (860, 560), side='l', dur=0.42)
    P5['vrm'] = KW(6, 'REGULADORES') - 0.2
    P5['bob'] = KW(6, 'BOBINAS') - 0.15
    P5['cond'] = KW(6, 'CONDENSADORES') - 0.15
    P5['par'] = KW(6, 'PAREJITO') - 0.4
    ev(P5['raro'], 'boing', 0.4, 0.0, f0=420, f1=180)
    ev(P5['vrm'], 'zap', 0.3, 0.3)
    ev(P5['bob'], 'block', 0.45, 0.3); ev(P5['cond'], 'block', 0.45, 0.3, pitch=1.2)
    ev(P5['par'], 'chime', 0.3, 0.3)
    GEST.append((P5['raro'] + 0.1, 0.6, 'chin'))
    react(KW(6, 'PAREJITO') + 0.05, 0.45, 50, 'thumbs')
    B.DIAGRAM_WINDOWS.append((P(6) + 0.6, P(7) - 0.2))

def draw_p56(cv, t):
    burst_at(cv, t, P5['raro'], '¡LO RARO!', 680, 300, 50, d=1.1, angle=-0.06)
    phase2 = S.ease_io(S.seg(t, P5['vrm'], P5['vrm'] + 0.35))
    if phase2 < 1:
        a = 1 - phase2
        thrown(cv, P5['th_psu'], t, PC.psu(300), alpha=a)
        mood = 'asustado' if t >= KW(5, 'cerca') - 0.2 else 'pensando'
        thrown(cv, P5['th_cpu'], t, PC.cpu_face(mood, 270), alpha=a)
        if t >= P5['psu'] + 0.45:
            S.paste_center(cv, PC.volt_tag('12 V', (255, 200, 80), 240), 530, 760, scale=pop_in(t, P5['psu'] + 0.45) * a)
            if t < P5['cpu'] + 0.5:
                bx = 530 + (860 - 530) * ((t * 1.3) % 1.0)
                S.paste_center(cv, PC.bolt(110), bx, 520 - 40 * math.sin((t * 1.3 % 1.0) * math.pi), alpha=a)
        if t >= P5['cpu'] + 0.45:
            S.paste_center(cv, PC.volt_tag('~1 V', (120, 230, 160), 240), 860, 760, scale=pop_in(t, P5['cpu'] + 0.45) * a)
    if phase2 > 0:
        S.paste_center(cv, PC.cpu_face('feliz' if t >= P5['par'] else 'pensando', 230), 690, 490, scale=phase2)
        for j in range(3):
            if t >= P5['bob'] + j * 0.12:
                S.paste_center(cv, PC.choke(120), 530 + j * 160, 330, scale=pop_in(t, P5['bob'] + j * 0.12))
        if t >= P5['bob'] + 0.3:
            lbl(cv, 'BOBINAS · COMO EN EL CAP. 8', 690, 410, pop_in(t, P5['bob'] + 0.3), (255, 190, 110), 22)
        for j in range(3):
            if t >= P5['cond'] + j * 0.12:
                S.paste_center(cv, PC.cap_can(125), 530 + j * 160, 660, scale=pop_in(t, P5['cond'] + j * 0.12))
        if t >= P5['cond'] + 0.3:
            lbl(cv, 'CONDENSADORES · COMO EN EL CAP. 5', 690, 750, pop_in(t, P5['cond'] + 0.3), (150, 180, 255), 22)
        if t >= P5['vrm'] + 0.4:
            S.paste_center(cv, PC.stairs(S.seg(t, P5['vrm'] + 0.6, P5['par'])), 690, 880, scale=0.62 * pop_in(t, P5['vrm'] + 0.4))
        if t >= P5['par'] - 0.6:
            S.paste_center(cv, PC.ripple_graph(S.seg(t, P5['par'] - 0.3, P5['par'] + 0.5)), 690, 1010, scale=0.8 * pop_in(t, P5['par'] - 0.6))


# ======================= frase 7: el chipset agente de tránsito =======================
P7 = {}
ICONS7 = {'cpu': (500, 340), 'usb': (900, 340), 'disco': (500, 880), 'sonido': (900, 880)}
CHIPSET_C = (700, 590)
def setup_p7():
    P7['cop'] = P(7) + 0.05
    P7['th'] = add_throw(P7['cop'], CHIPSET_C, side='l', dur=0.45)
    P7['ic'] = {'cpu': KW(7, 'procesador') - 0.2, 'usb': KW(7, 'USB') - 0.2, 'disco': KW(7, 'discos') - 0.2, 'sonido': KW(7, 'sonido') - 0.2}
    for k, t0 in P7['ic'].items():
        ev(t0, 'pop', 0.4, panx(ICONS7[k][0]))
    ev(KW(7, 'TRÁNSITO') - 0.1, 'whistle', 0.45, 0.3)
    ev(KW(7, 'tráfico') - 0.1, 'whistle', 0.35, 0.3)
    B.DIAGRAM_WINDOWS.append((P(7) + 0.6, P(8) - 0.2))

def draw_p7(cv, t):
    wh = max(S.seg(t, KW(7, 'TRÁNSITO') - 0.1, KW(7, 'TRÁNSITO') + 0.1) * (1 - S.seg(t, KW(7, 'TRÁNSITO') + 0.5, KW(7, 'TRÁNSITO') + 0.7)),
             S.seg(t, KW(7, 'tráfico') - 0.1, KW(7, 'tráfico') + 0.1) * (1 - S.seg(t, KW(7, 'tráfico') + 0.5, KW(7, 'tráfico') + 0.7)))
    for k, pos in ICONS7.items():
        t0 = P7['ic'][k]
        if t >= t0:
            a = pop_in(t, t0)
            pts = [CHIPSET_C, pos]
            PC.road(cv, CHIPSET_C, pos, S.ease_out(S.seg(t, t0, t0 + 0.35)) * 0.86, 0.9)
            B.curr_squares(cv, pts, t + len(k) * 0.2, 2, 0.8, on=min(1, a))
            S.paste_center(cv, PC.icon(k, 150), pos[0], pos[1], scale=a)
    st = thrown(cv, P7['th'], t, PC.cop_chip(t, 290, wh))
    if st and st[0] == 'land':
        lbl(cv, 'CHIPSET · EL AGENTE DE TRÁNSITO', CHIPSET_C[0], CHIPSET_C[1] + 215, pop_in(t, P7['cop'] + 0.5), (255, 220, 120), 24)


# ======================= frase 8: la pila CR2032 =======================
P8 = {}
def setup_p8():
    P8['pila'] = P(8) + 0.05
    P8['reloj'] = KW(8, 'RELOJ') - 0.25
    P8['aj'] = KW(8, 'AJUSTES') - 0.25
    P8['desc'] = KW(8, 'desconectes') - 0.25
    ev(P8['pila'], 'roll', 0.35, 0.3, dur=0.6)
    ev(P8['reloj'], 'tink', 0.35, 0.3, f=2600)
    ev(P8['aj'], 'pop', 0.35, 0.3)
    ev(P8['desc'], 'pop', 0.35, 0.3, f0=900, f1=300)
    B.DIAGRAM_WINDOWS.append((P(8) + 0.8, P(9) - 0.2))

def draw_p8(cv, t):
    u = S.seg(t, P8['pila'], P8['pila'] + 0.7)
    x = 680 + 500 * (1 - S.ease_out(u))
    spin = (1 - S.ease_out(u)) * 2.0
    S.paste_center(cv, PC.coin_cell(290, spin), x, 430)
    if u >= 1:
        lbl(cv, 'PILA CR2032 · 3 V', 680, 605, pop_in(t, P8['pila'] + 0.7), (220, 224, 236), 26)
    if t >= P8['reloj']:
        S.paste_center(cv, PC.clock(t, 230), 530, 790, scale=pop_in(t, P8['reloj']))
    if t >= P8['aj']:
        S.paste_center(cv, PC.gear(t, 190), 850, 790, scale=pop_in(t, P8['aj']))
        lbl(cv, 'EN MUCHOS PC', 850, 910, pop_in(t, P8['aj'] + 0.2), (200, 200, 210), 20)
    if t >= P8['desc']:
        S.paste_center(cv, PC.plug_off(170), 690, 1000, scale=pop_in(t, P8['desc']))


# ======================= frases 9 y 10: la BIOS (lo prometido) y el pitido =======================
P9 = {}
BIOS_C = (680, 460)
def setup_p910():
    P9['chip'] = P(9) + 0.1
    P9['eye'] = KW(9, 'BIOS') - 0.1
    P9['rows'] = [KW(9, 'memoria') - 0.15, KW(9, 'disco') - 0.15, KW(9, 'pantalla') - 0.15]
    P9['mando'] = KW(9, 'MANDO') - 0.2
    ev(P9['chip'], 'whoosh', 0.4, 0.3)
    ev(P9['eye'], 'boing', 0.35, 0.3, f0=300, f1=700)
    for t0 in P9['rows']:
        ev(t0 + 0.05, 'tink', 0.35, 0.3, f=3000)
    ev(P9['mando'], 'chime', 0.35, 0.3)
    react(P(9) + 0.05, 0.45, 60, 'up')
    P9['falta'] = KW(10, 'FALTA') - 0.1
    P9['bip3'] = KW(10, 'PITIDOS') - 0.05
    P9['bip1'] = KW(10, 'BIP') - 0.05
    P9['ok'] = KW(10, 'todo bien') - 0.15
    for k in range(3):
        ev(P9['bip3'] + k * 0.22, 'beep', 0.4, 0.3)
    ev(P9['bip1'], 'beep', 0.55, 0.3)
    ev(P9['ok'], 'chime', 0.4, 0.3)
    react(P9['ok'] + 0.05, 0.45, 60, 'thumbs')
    B.DIAGRAM_WINDOWS.append((P(9) + 0.6, P(10) + 1.0))

def draw_p9(cv, t):
    k = S.ease_out(S.seg(t, P9['chip'], P9['chip'] + 0.35))
    y = BIOS_C[1] - 400 * (1 - k)
    eye = S.ease_out(S.seg(t, P9['eye'], P9['eye'] + 0.35))
    look = math.sin(t * 2.5) * 0.8 if eye > 0.9 else 0.0
    S.paste_center(cv, PC.bios_chip(eye, 380, look), BIOS_C[0], y)
    if t >= P9['eye']:
        lbl(cv, 'LO PRIMERO QUE DESPIERTA', BIOS_C[0], 300, pop_in(t, P9['eye']), (255, 220, 120), 26)
    for j, (txt, t0) in enumerate(zip(('MEMORIA', 'DISCO', 'PANTALLA'), P9['rows'])):
        if t >= t0:
            S.paste_center(cv, PC.check_row(txt, True, 470), BIOS_C[0], 690 + j * 105, scale=pop_in(t, t0))
    if t >= P9['mando']:
        u = S.ease_io(S.seg(t, P9['mando'], P9['mando'] + 0.6))
        bx = BIOS_C[0] + 150 + 120 * u; by = 470 - 40 * math.sin(u * math.pi)
        S.paste_center(cv, PC.icon('sistema', 160), 930, 470, scale=pop_in(t, P9['mando']))
        S.paste_center(cv, PC.baton(110), bx, by, angle=u * 0.6)
        lbl(cv, 'SISTEMA', 930, 580, pop_in(t, P9['mando'] + 0.2), (170, 210, 255), 22)

def draw_p10(cv, t):
    S.paste_center(cv, PC.bios_chip(1.0, 320, 0.6 * math.sin(t * 3)), 570, 430)
    if t >= P9['falta']:
        bt = P9['bip3']
        act = 0
        for k in range(3):
            if bt + k * 0.22 <= t < bt + k * 0.22 + 0.15:
                act = 1
        S.paste_center(cv, PC.speaker_beep(t, 3, 260, act), 880, 430, scale=pop_in(t, P9['falta']))
        S.paste_center(cv, PC.check_row('ALGO FALTA: BIP BIP BIP', False, 580), 690, 660, scale=pop_in(t, P9['bip3']))
    if t >= P9['bip1']:
        S.paste_center(cv, PC.check_row('UN BIP: ¡TODO BIEN!', True, 580), 690, 780, scale=pop_in(t, P9['bip1']))
    burst_at(cv, t, P9['bip1'], '¡BIP!', 860, 300, 48, d=0.8)
    if t >= P9['ok']:
        S.paste_center(cv, PC.tower(t, 1.0, 230, 380), 690, 1000, scale=pop_in(t, P9['ok']))


# ======================= frase 11: remate y gracias =======================
P11 = {}
def setup_p11():
    P11['c1'] = KW(11, 'PIENSA') - 0.15
    P11['c2'] = KW(11, 'GUARDA') - 0.15
    P11['c3'] = KW(11, 'NADA') - 0.15
    P11['gr'] = KW(11, 'Gracias') - 0.1
    P11['serie'] = KW(11, 'CAPÍTULO') - 0.1
    ev(P11['c1'], 'pop', 0.4, 0.3); ev(P11['c2'], 'pop', 0.4, 0.3); ev(P11['c3'], 'chime', 0.35, 0.3)
    ev(P11['gr'], 'pop', 0.4, 0.3)
    ev(P11['serie'], 'thud', 0.5, 0.3)
    GEST.append((P11['gr'], 1.0, 'chest'))

def draw_p11(cv, t):
    rows = (('NO PIENSA: ESO ES LA CPU', False, 330), ('NO GUARDA: ESO ES EL DISCO', False, 440), ('CONECTA TODO', True, 550))
    for (txt, ok, y), t0 in zip(rows, (P11['c1'], P11['c2'], P11['c3'])):
        if t >= t0:
            S.paste_center(cv, PC.check_row(txt, ok, 600), 690, y, scale=pop_in(t, t0) * 0.95)
    if t >= P11['gr']:
        S.paste_center(cv, D.comment_bubble('¿como funciona una computadora?', '@EmmanuelAbaunza-t1s', 520, heart=1.0, t=t), 680, 730, scale=0.78 * pop_in(t, P11['gr']))
    stamp(cv, t, P11['serie'], 'SERIE DEL PC · CAP. 1', 690, 920, 44, (250, 170, 40))


# ======================= cierre =======================
B.RETO_IMG = lambda t: PC.reto_card(t)


# ======================= expresiones y caminatas =======================
B.EXPR[:] = [
    (0.0, 'curioso'), (T_PRESS + 0.05, 'sorpresa'), (KW(0, 'DESPIERTA'), 'feliz'), (KW(0, 'TARJETA'), 'curioso'),
    (P(1), 'feliz'), (KW(1, 'Al final'), 'guino'),
    (P(2), 'curioso'), (KW(2, 'PROCESADOR'), 'pensando'), (KW(2, 'RAM'), 'feliz'), (KW(2, 'DISCO'), 'curioso'),
    (P(3), 'sorpresa'), (KW(3, 'MAPA'), 'feliz'), (KW(3, 'SOLA'), 'pensando'),
    (P(4), 'curioso'), (KW(4, 'sánduche'), 'feliz'), (KW(4, 'PELO'), 'sorpresa'),
    (P(5), 'guino'), (KW(5, '12'), 'sorpresa'), (KW(5, 'cerca'), 'pensando'),
    (P(6), 'feliz'), (KW(6, 'BOBINAS'), 'curioso'), (KW(6, 'PAREJITO'), 'feliz'),
    (P(7), 'curioso'), (KW(7, 'TRÁNSITO'), 'guino'), (KW(7, 'USB'), 'feliz'),
    (P(8), 'sorpresa'), (KW(8, 'RELOJ'), 'curioso'), (KW(8, 'AJUSTES'), 'pensando'),
    (P(9), 'feliz'), (KW(9, 'BIOS'), 'sorpresa'), (KW(9, 'memoria'), 'curioso'), (KW(9, 'MANDO'), 'feliz'),
    (P(10), 'pensando'), (KW(10, 'BIP'), 'sorpresa'), (KW(10, 'todo bien'), 'feliz'),
    (P(11), 'guino'), (KW(11, 'NADA'), 'feliz'), (KW(11, 'Gracias'), 'corazon'), (KW(11, 'CAPÍTULO'), 'feliz'),
    (P(12), 'feliz'), (KW(12, 'RETO'), 'guino'), (KW(12, 'PRIMERO'), 'curioso'), (KW(12, 'Nos'), 'corazon'),
    (T_END_SNAP + 0.3, 'feliz'), (T_END_SNAP + 0.75, 'apagado'),
]

def setup_all():
    B.make_walks([(B.T_WALK_HOME, B.HOME_X, 0.5), (P(4) + 0.15, 300, 0.45), (P(6) + 0.1, B.HOME_X, 0.45),
                  (P(9) + 0.25, 300, 0.45), (P(11) + 0.25, B.HOME_X, 0.45)])
    B.TITLE = (S.fancy_text('¿QUÉ ES UNA', 86, top=(255, 240, 170), bot=(250, 170, 40), outline=(70, 30, 5)),
               S.fancy_text('TARJETA MADRE?', 98, top=(170, 255, 200), bot=(40, 170, 100), outline=(8, 50, 20)))
    k0 = KW(0, 'TARJETA')
    B.TITLE_BUMP = lambda t: 1 + 0.12 * S.jelly(t - k0, 3, 5) if t >= k0 else 1.0
    ev(k0 - 0.05, 'block', 0.5, 0.0, pitch=1.1)
    ev(B.T_TITLE_FLY, 'whoosh', 0.4, 0.0)
    setup_intro()
    B.DRAWERS_BACK.append(draw_intro)
    setup_p1(); add_panel(P(1) + 0.1, P(2) - 0.15, draw_p1)
    setup_p23(); add_panel(P(2) - 0.4, P(4) - 0.12, draw_p23)
    setup_p4(); add_panel(P(4), P(5) - 0.12, draw_p4)
    setup_p56(); add_panel(P(5), P(7) - 0.12, draw_p56)
    setup_p7(); add_panel(P(7), P(8) - 0.12, draw_p7)
    setup_p8(); add_panel(P(8), P(9) - 0.12, draw_p8)
    setup_p910(); add_panel(P(9), P(10) - 0.1, draw_p9, slap=False); add_panel(P(10) - 0.1, P(11) - 0.12, draw_p10)
    setup_p11(); add_panel(P(11), P(12) - 0.3, draw_p11, slap=False)
    B.setup_Fin('RETO')
    react(KW(3, 'MAPA') + 0.05, 0.4, 40, None)


setup_all()
EVENTS = B.EVENTS
render_frame = B.render_frame
set_voice_env = B.set_voice_env


if __name__ == '__main__':
    print('duración', round(T_END, 2))
    for i in range(len(PHRASES)):
        print(i, round(P(i), 2), round(E(i), 2), PHRASES[i][1][:50])
