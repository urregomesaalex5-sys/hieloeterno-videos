#!/usr/bin/env python3
# Capítulo 15: ¿Cómo un celular aguanta el AGUA si tiene huecos? (pedido por @eselpa_YT1). Vertical 1080x1920, 30 fps.
# Gancho en el segundo 0: con la luz prendida, un celular gigante cae a un tanque de agua (¡SPLASH! a los 0,45 s),
# sale, se pone de pie y su parlante escupe chorritos de gotas mientras suena. Él se cubre y se ríe.
# Regla: cada rótulo sale de VERIFICACION.md.
import math
from PIL import Image
import scene as S
import diagrams as D
import base as B
import agua as A
from base import P, E, KW, ev, panx, add_throw, thrown, pop_in, lbl, stamp, burst_at, add_panel, big_text, GEST, POINTS, JUMPS, SHAKES, react
from timeline import TL, PHRASES

W, H = S.W, S.H
B.LABEL_TXT = 'CAP. 15 · EL CELULAR Y EL AGUA'
OUTNAME = 'cap15_celular_agua.mp4'
B.INTRO_X = 230

# ======================= tiempos clave =======================
T_SPLASH = 0.45
B.T_LIGHT = 0.0
T_BONK = T_SPLASH                      # (la música usa este nombre)
T_TITLE = 0.0
B.T_TITLE_FLY = P(1) + 0.15
B.T_WALK_HOME = P(1) + 0.2
T_END_SNAP = B.T_END_SNAP
T_END = B.T_END
TANK_C = (740, 930)
T_UP = KW(0, 'ESCUPE') - 0.45          # el celular sale del agua y se pone de pie
PHONE_UP = (740, 560)


Q15 = ['¿cómo es que un teléfono es capaz de', 'ser resistente contra el agua? aún tienen', 'lugares donde puede entrar el agua']
def bubble(heart=0.0, t=0.0):
    im = A.bubble2(Q15, '@eselpa_YT1', 1010, heart=heart, t=t)
    return im, 0.62


# ======================= intro: el tanque y el celular =======================
def setup_intro():
    ev(0.0, 'whoosh', 0.45, panx(TANK_C[0]))
    ev(T_SPLASH, 'splash', 0.85, panx(TANK_C[0]))
    ev(T_SPLASH + 0.25, 'bubble', 0.4, panx(TANK_C[0]))
    JUMPS.append((T_SPLASH + 0.05, 0.4, 45))
    ev(T_UP, 'whoosh', 0.35, panx(TANK_C[0]))
    ev(T_UP + 0.35, 'block', 0.45, panx(TANK_C[0]))
    ev(KW(0, 'ESCUPE') - 0.05, 'eject', 0.55, panx(PHONE_UP[0]), dur=1.6)
    ev(KW(0, 'HUECOS') - 0.1, 'pop', 0.4, 0.3)
    GEST.append((KW(0, 'ESCUPE'), 1.0, 'shade'))
    GEST.append((KW(0, 'AGUA') - 0.1, 0.7, 'laugh'))

def draw_intro(cv, t):
    t_out = P(1) + 0.1
    if t > t_out + 0.4:
        return
    k = 1 - S.ease_in(S.seg(t, t_out, t_out + 0.35))
    dx = 520 * (1 - k)
    sp = S.seg(t, T_SPLASH, T_SPLASH + 0.25) * (1 - S.seg(t, T_SPLASH + 0.9, T_SPLASH + 1.6))
    S.paste_center(cv, A.tank(440, 330, 0.62, t, sp), TANK_C[0] + dx, TANK_C[1])
    if t < T_SPLASH:
        u = S.ease_in(S.seg(t, 0.0, T_SPLASH))
        S.paste_center(cv, A.phone(220), TANK_C[0] + dx, 220 + (TANK_C[1] - 120 - 220) * u, angle=0.5 * (1 - u))
    elif t < T_UP:
        bob = 10 * math.sin(t * 6)
        S.paste_center(cv, A.phone(220), TANK_C[0] + dx + 20, TANK_C[1] - 20 + bob, angle=1.45, alpha=0.75)
    else:
        u = S.ease_out(S.seg(t, T_UP, T_UP + 0.4))
        x = TANK_C[0] + dx; y = TANK_C[1] - 20 + (PHONE_UP[1] - TANK_C[1] + 20) * u
        holes = S.seg(t, KW(0, 'HUECOS') - 0.1, KW(0, 'HUECOS') + 0.2)
        S.paste_center(cv, A.phone(260, holes=holes, t=t), x, y, angle=1.45 * (1 - u))
        spit = S.seg(t, KW(0, 'ESCUPE') - 0.05, KW(0, 'ESCUPE') + 0.1) * (1 - S.seg(t, P(1) - 0.3, P(1)))
        if spit > 0:
            src = (x + 60, y + 250)
            A.drops(cv, t, src, 12, seed=3, spread=0.8, alpha=spit)
            A.sound_waves(cv, (x + 60, y + 250), t, 3, 30, 30, (255, 240, 170), spit, (-60, 60))
    if t >= T_SPLASH:
        burst_at(cv, t, T_SPLASH, '¡SPLASH!', TANK_C[0] + dx, TANK_C[1] - 260, 62, d=0.9)
        A.drops(cv, t - T_SPLASH, (TANK_C[0] + dx - 60, TANK_C[1] - 120), 14, seed=7, spread=1.3,
                alpha=1 - S.seg(t, T_SPLASH + 0.5, T_SPLASH + 0.9))
    if t >= KW(0, 'ESCUPE') + 0.2:
        burst_at(cv, t, KW(0, 'ESCUPE') + 0.2, '¡BRRR!', PHONE_UP[0] + 230 + dx, PHONE_UP[1] + 140, 44, d=0.9, angle=-0.1)

def intro_pose(p, t, x, yf):
    if t < T_SPLASH + 0.05:
        p.head = (p.head[0] - 0.08, p.head[1] + 0.35, p.head[2]); p.look = (1.0, 0.4); p.lean += 0.05
    else:
        j = S.jelly(t - T_SPLASH, 3.0, 4.0)
        p.sx *= 1 + 0.05 * j; p.sy *= 1 - 0.05 * j
B.intro_pose = intro_pose


# ======================= frase 1: el comentario y la promesa del arroz =======================
P1 = {}
def setup_p1():
    P1['c'] = P(1) + 0.15
    P1['prom'] = KW(1, 'ARROZ') - 0.5
    ev(P1['c'], 'pop', 0.45, 0.3); ev(P1['prom'], 'whoosh', 0.4, 0.3); ev(P1['prom'] + 0.35, 'block', 0.5, 0.3)
    GEST.append((P1['c'] + 0.1, 0.9, 'present'))

def draw_p1(cv, t):
    im, sc = bubble()
    S.paste_center(cv, im, 660, 400, scale=sc * pop_in(t, P1['c']))
    if t >= P1['prom']:
        u = S.ease_out(S.seg(t, P1['prom'], P1['prom'] + 0.35))
        y = 720 - 500 * (1 - u)
        q = S.seg(t, KW(1, 'sirve'), KW(1, 'sirve') + 0.3)
        S.paste_center(cv, A.rice_bowl(300, q=q), 690, y + 20)
        lbl(cv, 'AL FINAL: ¿ARROZ O NO?', 690, y + 200, u, (255, 220, 120), 30)


# ======================= frase 2: el truco =======================
P2 = {}
def setup_p2():
    P2['wall'] = KW(2, 'TRUCO') - 0.1
    P2['no'] = KW(2, 'NO') - 0.1
    P2['si'] = KW(2, 'AIRE') - 0.1
    ev(P2['wall'], 'whoosh', 0.4, 0.3)
    ev(P2['no'], 'boing', 0.4, 0.3, f0=500, f1=250)
    ev(P2['si'], 'chime', 0.35, 0.3)
    GEST.append((P2['si'], 0.8, 'open'))

def draw_p2(cv, t):
    S.paste_center(cv, A.wall_pass(t, S.seg(t, P2['si'], P2['si'] + 0.4)), 690, 600, scale=pop_in(t, P2['wall']))
    lbl(cv, 'EL TRUCO', 690, 285, pop_in(t, P2['wall']), (255, 220, 120), 34)
    if t >= P2['no']:
        lbl(cv, 'AGUA: NO PASA', 540, 920, pop_in(t, P2['no']), (255, 120, 120), 26)
    if t >= P2['si']:
        lbl(cv, 'AIRE Y SONIDO: SÍ', 830, 980, pop_in(t, P2['si']), (140, 230, 160), 26)


# ======================= frase 3: pegante, empaques y caja hermética =======================
P3 = {}
def setup_p3():
    P3['ph'] = P(3) + 0.05
    P3['glue'] = KW(3, 'PEGANTE') - 0.1
    P3['gask'] = KW(3, 'EMPAQUES') - 0.1
    P3['btn'] = KW(3, 'botones') - 0.15
    P3['box'] = KW(3, 'HERMÉTICA') - 0.25
    ev(P3['ph'], 'whoosh', 0.4, 0.3)
    ev(P3['glue'], 'marker', 0.4, 0.3, dur=0.9)
    ev(P3['gask'], 'block', 0.4, 0.3)
    ev(P3['btn'], 'pop', 0.35, 0.3)
    ev(P3['box'], 'lock', 0.5, 0.3)
    GEST.append((P3['glue'], 0.8, 'count'))
    react(P3['box'] + 0.1, 0.45, 40, 'thumbs')
    B.DIAGRAM_WINDOWS.append((P(3) + 0.6, P(4) - 0.2))

def draw_p3(cv, t):
    kb = S.ease_io(S.seg(t, P3['box'], P3['box'] + 0.35))
    kg = S.seg(t, P3['glue'], P3['glue'] + 1.0)
    kk = S.seg(t, P3['gask'], P3['gask'] + 0.4)
    kbt = S.seg(t, P3['btn'], P3['btn'] + 0.3)
    S.paste_center(cv, A.exploded(kg, kk, kbt, 520), 690 - 120 * kb, 600, scale=pop_in(t, P3['ph']) * (1 - 0.35 * kb))
    if t >= P3['glue'] + 0.3:
        lbl(cv, 'PEGANTE', 520, 300, pop_in(t, P3['glue'] + 0.3), A.GLUE, 26)
    if t >= P3['gask'] + 0.3:
        lbl(cv, 'EMPAQUES DE CAUCHO', 830, 300, pop_in(t, P3['gask'] + 0.3), (220, 224, 236), 24)
    if kb > 0:
        S.paste_center(cv, A.locked_box(240), 880, 650, scale=kb)
        lbl(cv, 'CAJA HERMÉTICA', 880, 800, kb, (255, 220, 120), 26)
    if t >= P3['ph'] + 0.5:
        lbl(cv, 'PANTALLA · TAPA · BOTONES', 690, 960, pop_in(t, P3['ph'] + 0.5), (200, 210, 230), 22)


# ======================= frase 4: la telita con poros =======================
P4 = {}
def setup_p4():
    P4['ph'] = P(4) + 0.05
    P4['aire'] = KW(4, 'AIRE') - 0.15
    P4['tela'] = KW(4, 'TELITA') - 0.15
    P4['jack'] = KW(4, 'chaquetas') - 0.2
    P4['poros'] = KW(4, 'DIMINUTOS') - 0.3
    ev(P4['ph'], 'whoosh', 0.35, 0.3)
    ev(P4['aire'], 'pop', 0.35, 0.3)
    ev(P4['tela'], 'whoosh', 0.4, 0.3)
    ev(P4['jack'], 'pop', 0.4, 0.3)
    ev(P4['poros'], 'tink', 0.35, 0.3, f=2800)
    GEST.append((P4['ph'] + 0.1, 0.7, 'ears'))
    B.DIAGRAM_WINDOWS.append((P(4) + 0.6, P(5) - 0.2))

def draw_p4(cv, t):
    zoom = S.ease_io(S.seg(t, P4['tela'], P4['tela'] + 0.4))
    holes = S.seg(t, P4['ph'] + 0.2, P4['ph'] + 0.5)
    S.paste_center(cv, A.phone(230, holes=holes, t=t), 560, 600, scale=pop_in(t, P4['ph']) * (1 - 0.25 * zoom))
    if t >= P4['ph'] + 0.4:
        lbl(cv, 'PARLANTE Y MICRÓFONO', 560, 330, pop_in(t, P4['ph'] + 0.4), (255, 140, 140), 24)
    if t >= P4['aire']:
        A.sound_waves(cv, (620, 820), t, 3, 30, 30, (220, 240, 255), pop_in(t, P4['aire']), (-50, 50))
        lbl(cv, 'NECESITAN AIRE', 560, 900, pop_in(t, P4['aire']), (220, 240, 255), 24)
    if zoom > 0:
        S.paste_center(cv, A.mesh_zoom(t, 340), 870, 560, scale=zoom)
        line = [(620, 820), (760, 690)]
        B.line_layer(cv, line, (255, 230, 140), 6, zoom)
    if t >= P4['jack']:
        S.paste_center(cv, A.jacket(170), 880, 840, scale=pop_in(t, P4['jack']))
        lbl(cv, 'COMO UNA CHAQUETA IMPERMEABLE', 760, 960, pop_in(t, P4['jack'] + 0.2), (255, 170, 120), 22)
    if t >= P4['poros']:
        lbl(cv, 'POROS DIMINUTOS', 870, 360, pop_in(t, P4['poros']), (255, 230, 140), 26)


# ======================= frase 5: tensión superficial =======================
P5 = {}
def setup_p5():
    P5['z'] = P(5) + 0.05
    P5['ten'] = KW(5, 'TENSIÓN') - 0.15
    P5['junt'] = KW(5, 'JUNTAS') - 0.2
    P5['son'] = KW(5, 'SONIDO') - 0.15
    ev(P5['z'], 'drip', 0.45, 0.3)
    ev(P5['ten'], 'boing', 0.35, 0.3, f0=300, f1=500)
    ev(P5['junt'], 'pop', 0.35, 0.3)
    ev(P5['son'], 'chime', 0.35, 0.3)
    GEST.append((P5['junt'], 0.8, 'chest'))
    B.DIAGRAM_WINDOWS.append((P(5) + 0.6, P(6) - 0.2))

def draw_p5(cv, t):
    son = S.seg(t, P5['son'], P5['son'] + 0.4)
    S.paste_center(cv, A.mesh_zoom(t, 520, drop='arriba', sound=son), 690, 580, scale=pop_in(t, P5['z']))
    if t >= P5['ten']:
        lbl(cv, 'TENSIÓN SUPERFICIAL', 690, 290, pop_in(t, P5['ten']), (140, 200, 255), 30)
    if t >= P5['junt']:
        S.paste_center(cv, A.drop_img(110, 'feliz'), 950, 380, scale=pop_in(t, P5['junt']))
        lbl(cv, 'LAS GOTAS SE MANTIENEN JUNTAS', 690, 880, pop_in(t, P5['junt']), (255, 255, 255), 24)
    if son > 0:
        lbl(cv, 'EL SONIDO SÍ ATRAVIESA', 690, 950, son, (255, 230, 120), 26)


# ======================= frase 6: el modo que expulsa el agua =======================
P6 = {}
def setup_p6():
    P6['q'] = P(6) + 0.05
    P6['grave'] = KW(6, 'GRAVE') - 0.2
    P6['vib'] = KW(6, 'VIBRA') - 0.15
    P6['out'] = KW(6, 'AFUERA') - 0.4
    ev(P6['q'], 'boing', 0.35, 0.0, f0=420, f1=200)
    ev(P6['grave'], 'eject', 0.55, 0.3, dur=2.4)
    ev(P6['out'], 'splash', 0.35, 0.3)
    GEST.append((P6['q'] + 0.05, 0.8, 'chin'))
    react(P6['out'] + 0.3, 0.45, 50, 'up')
    B.DIAGRAM_WINDOWS.append((P(6) + 0.6, P(7) - 0.2))

def draw_p6(cv, t):
    burst_at(cv, t, P6['q'], '¿Y LAS GOTAS?', 690, 300, 46, d=1.3, angle=-0.05)
    vib = S.seg(t, P6['vib'], P6['vib'] + 0.2)
    push = S.ease_in(S.seg(t, P6['out'], P6['out'] + 0.6))
    if t >= P6['q'] + 0.4:
        S.paste_center(cv, A.mesh_zoom(t, 460, drop='arriba' if push < 1 else None, vib=max(vib, 0.4 * S.seg(t, P6['grave'], P6['grave'] + 0.2)), push=push),
                       690, 600, scale=pop_in(t, P6['q'] + 0.4))
        if t < P6['grave']:
            lbl(cv, 'LA GOTA QUEDA ENCIMA DE LA TELITA', 690, 880, pop_in(t, P6['q'] + 0.6), (140, 200, 255), 24)
    if t >= P6['grave']:
        lbl(cv, 'SONIDO GRAVE', 690, 880, pop_in(t, P6['grave']), (255, 230, 120), 28)
    if t >= P6['vib']:
        lbl(cv, 'LA TELITA VIBRA Y EMPUJA EL AGUA', 690, 950, pop_in(t, P6['vib']), (140, 200, 255), 24)
    if push > 0:
        A.drops(cv, t, (690, 420), 10, seed=11, spread=0.6, alpha=min(1, push * 2))


# ======================= frase 7: el puerto de carga =======================
P7 = {}
def setup_p7():
    P7['port'] = P(7) + 0.05
    P7['moja'] = KW(7, 'moja') - 0.1
    P7['placa'] = KW(7, 'placa') - 0.2
    P7['aviso'] = KW(7, 'avisan') - 0.2
    ev(P7['port'], 'whoosh', 0.4, 0.3)
    ev(P7['moja'], 'drip', 0.45, 0.3)
    ev(P7['placa'], 'block', 0.45, 0.3)
    ev(P7['aviso'], 'beep', 0.4, 0.3)
    GEST.append((P7['placa'], 0.7, 'stop'))
    B.DIAGRAM_WINDOWS.append((P(7) + 0.6, P(8) - 0.2))

def draw_p7(cv, t):
    w = S.seg(t, P7['moja'], P7['moja'] + 0.8)
    S.paste_center(cv, A.port_section(t, w), 690, 520, scale=pop_in(t, P7['port']))
    lbl(cv, 'PUERTO DE CARGA', 690, 320, pop_in(t, P7['port']), (220, 224, 236), 28)
    if t >= P7['moja'] + 0.2:
        lbl(cv, 'CONTACTOS MOJADOS', 525, 720, pop_in(t, P7['moja'] + 0.2), (140, 200, 255), 22)
    if t >= P7['placa']:
        lbl(cv, 'SELLO', 728, 720, pop_in(t, P7['placa']), (255, 120, 120), 24)
        lbl(cv, 'PLACA SECA', 900, 720, pop_in(t, P7['placa'] + 0.15), (140, 230, 160), 24)
    if t >= P7['aviso']:
        S.paste_center(cv, A.notif(640), 690, 930, scale=pop_in(t, P7['aviso']))


# ======================= frase 8: IP68 =======================
P8 = {}
def setup_p8():
    P8['ip'] = P(8) + 0.05
    P8['th'] = add_throw(P8['ip'], (690, 380), side='l', dur=0.45)
    P8['6'] = KW(8, 'El 6') - 0.05
    P8['8'] = KW(8, 'El 8') - 0.05
    P8['marca'] = KW(8, 'marca') - 0.3
    ev(P8['6'], 'pop', 0.4, panx(530)); ev(P8['8'], 'pop', 0.4, panx(850))
    ev(P8['8'] + 0.3, 'bubble', 0.4, panx(850))
    ev(P8['marca'], 'tink', 0.35, 0.3, f=2600)
    B.DIAGRAM_WINDOWS.append((P(8) + 0.6, P(9) - 0.2))

def draw_p8(cv, t):
    thrown(cv, P8['th'], t, A.ip_badge(200))
    if t >= P8['6']:
        S.paste_center(cv, A.dust_card(t, 300), 530, 700, scale=pop_in(t, P8['6']))
    if t >= P8['8']:
        S.paste_center(cv, A.depth_card(t, 300), 850, 700, scale=pop_in(t, P8['8']))
    if t >= P8['marca']:
        lbl(cv, 'EN LO QUE DIGA LA MARCA · AGUA DULCE', 690, 940, pop_in(t, P8['marca']), (255, 220, 120), 24)


# ======================= frase 9: el pegante se gasta =======================
P9 = {}
def setup_p9():
    P9['ojo'] = P(9) + 0.02
    P9['glue'] = KW(9, 'GASTA') - 0.2
    P9['h'] = [KW(9, 'años') - 0.15, KW(9, 'golpes') - 0.15, KW(9, 'calor') - 0.15]
    P9['w'] = [KW(9, 'mar') - 0.15, KW(9, 'piscina') - 0.15, KW(9, 'jabón') - 0.15]
    P9['gar'] = KW(9, 'GARANTÍA') - 0.2
    ev(P9['ojo'], 'boing', 0.35, 0.0, f0=420, f1=180)
    ev(P9['glue'], 'crack', 0.4, 0.3)
    for t0 in P9['h'] + P9['w']:
        ev(t0, 'pop', 0.35, 0.3)
    ev(P9['gar'], 'thud', 0.5, 0.3)
    GEST.append((P9['ojo'], 0.7, 'stop'))
    GEST.append((P9['gar'] + 0.1, 0.8, 'facepalm'))
    B.DIAGRAM_WINDOWS.append((P(9) + 0.6, P(10) - 0.2))

def draw_p9(cv, t):
    burst_at(cv, t, P9['ojo'], '¡OJO!', 690, 280, 52, d=0.9, angle=-0.06)
    if t >= P9['glue']:
        S.paste_center(cv, A.glue_crack(S.seg(t, P9['glue'], P9['h'][2] + 0.4), 480), 690, 420, scale=pop_in(t, P9['glue']))
    for j, (k, t0) in enumerate(zip(('anios', 'golpe', 'calor'), P9['h'])):
        if t >= t0:
            S.paste_center(cv, A.hazard(k, 130), 540 + j * 150, 580, scale=pop_in(t, t0))
    for j, (k, t0) in enumerate(zip(('mar', 'piscina', 'jabon'), P9['w'])):
        if t >= t0:
            S.paste_center(cv, A.hazard(k, 130), 540 + j * 150, 740, scale=pop_in(t, t0))
    if t >= P9['w'][0]:
        lbl(cv, 'LO DAÑAN MÁS RÁPIDO', 690, 830, pop_in(t, P9['w'][0]), (255, 140, 120), 22)
    if t >= P9['gar']:
        S.paste_center(cv, A.warranty(230), 690, 980, scale=pop_in(t, P9['gar']))
        stamp(cv, t, P9['gar'] + 0.25, 'NO CUBRE AGUA', 690, 990, 42, (230, 60, 60))


# ======================= frase 10: el papelito rojo =======================
P10 = {}
def setup_p10():
    P10['pap'] = KW(10, 'PAPELITO') - 0.2
    P10['rojo'] = KW(10, 'ROJO') - 0.35
    P10['tec'] = KW(10, 'técnico') - 0.15
    ev(P10['pap'], 'pop', 0.4, 0.3)
    ev(P10['rojo'], 'drip', 0.45, 0.3)
    ev(P10['rojo'] + 0.3, 'boing', 0.3, 0.3, f0=300, f1=600)
    ev(P10['tec'], 'whoosh', 0.35, 0.3)
    GEST.append((P10['pap'], 0.8, 'present'))
    B.DIAGRAM_WINDOWS.append((P(10) + 0.6, P(11) - 0.2))

def draw_p10(cv, t):
    red = S.seg(t, P10['rojo'] + 0.25, P10['rojo'] + 0.7)
    if t >= P10['pap']:
        S.paste_center(cv, A.lci(red, 320), 690, 560, scale=pop_in(t, P10['pap']))
        lbl(cv, 'PAPELITO INDICADOR', 690, 400, pop_in(t, P10['pap']), (220, 224, 236), 26)
    if P10['rojo'] <= t < P10['rojo'] + 0.3:
        u = S.seg(t, P10['rojo'], P10['rojo'] + 0.3)
        S.paste_center(cv, A.drop_img(70), 690, 300 + 220 * u)
    if red > 0:
        lbl(cv, '¿AGUA? SE PONE ROJO', 690, 720, red, (255, 120, 120), 28)
    if t >= P10['tec']:
        u = S.ease_out(S.seg(t, P10['tec'], P10['tec'] + 0.4))
        S.paste_center(cv, A.tech_lupa(220), 900 - 120 * u, 640, scale=u)
        lbl(cv, 'EL TÉCNICO SABE SI SE MOJÓ', 690, 880, pop_in(t, P10['tec'] + 0.3), (255, 220, 120), 24)


# ======================= frase 11: lo prometido (arroz no) y gracias =======================
P11 = {}
def setup_p11():
    P11['bowl'] = P(11) + 0.05
    P11['x'] = KW(11, 'NO sirve') - 0.05
    P11['s'] = [KW(11, 'Apágalo') - 0.1, KW(11, 'sécalo') - 0.1, KW(11, 'AIRE') - 0.3]
    P11['gr'] = KW(11, 'Gracias') - 0.1
    ev(P11['bowl'], 'whoosh', 0.4, 0.3)
    ev(P11['x'], 'thud', 0.55, 0.3)
    for t0 in P11['s']:
        ev(t0, 'pop', 0.4, 0.3)
    ev(P11['gr'], 'pop', 0.4, 0.3)
    GEST.append((P11['x'], 0.7, 'stop'))
    GEST.append((P11['gr'], 1.0, 'chest'))

def draw_p11(cv, t):
    gone = S.ease_io(S.seg(t, P11['s'][0] - 0.3, P11['s'][0]))
    if gone < 1:
        xm = S.ease_out(S.seg(t, P11['x'], P11['x'] + 0.25))
        S.paste_center(cv, A.rice_bowl(300, x_mark=xm), 690, 520, scale=pop_in(t, P11['bowl']) * (1 - gone))
        lbl(cv, 'LO PROMETIDO', 690, 320, pop_in(t, P11['bowl']) * (1 - gone), (255, 220, 120), 30)
        if xm > 0:
            lbl(cv, 'EL ARROZ NO SIRVE', 690, 720, xm * (1 - gone), (255, 120, 120), 30)
    for j, (txt, t0) in enumerate(zip(('APÁGALO', 'SÉCALO POR FUERA', 'DÉJALO SECAR AL AIRE'), P11['s'])):
        if t >= t0:
            S.paste_center(cv, A.step_card(j + 1, txt, 520), 690, 330 + j * 115, scale=pop_in(t, t0))
    if t >= P11['gr']:
        im, sc = bubble(1.0, t)
        S.paste_center(cv, im, 670, 790, scale=sc * pop_in(t, P11['gr']))


# ======================= cierre =======================
B.RETO_IMG = lambda t: A.reto_card(t)


# ======================= expresiones y caminatas =======================
B.EXPR[:] = [
    (0.0, 'curioso'), (T_SPLASH, 'sorpresa'), (KW(0, 'ESCUPE'), 'feliz'), (KW(0, 'AGUA'), 'curioso'),
    (P(1), 'feliz'), (KW(1, 'ARROZ'), 'guino'),
    (P(2), 'guino'), (KW(2, 'NO'), 'pensando'), (KW(2, 'AIRE'), 'feliz'),
    (P(3), 'curioso'), (KW(3, 'PEGANTE'), 'pensando'), (KW(3, 'HERMÉTICA'), 'feliz'),
    (P(4), 'sorpresa'), (KW(4, 'TELITA'), 'curioso'), (KW(4, 'DIMINUTOS'), 'feliz'),
    (P(5), 'feliz'), (KW(5, 'JUNTAS'), 'guino'), (KW(5, 'SONIDO'), 'sorpresa'),
    (P(6), 'guino'), (KW(6, 'GRAVE'), 'curioso'), (KW(6, 'AFUERA'), 'feliz'),
    (P(7), 'curioso'), (KW(7, 'placa'), 'feliz'), (KW(7, 'avisan'), 'pensando'),
    (P(8), 'feliz'), (KW(8, 'El 6'), 'curioso'), (KW(8, 'SUMERGIDO'), 'sorpresa'), (KW(8, 'marca'), 'pensando'),
    (P(9), 'sorpresa'), (KW(9, 'GASTA'), 'pensando'), (KW(9, 'GARANTÍA'), 'pensando'),
    (P(10), 'sorpresa'), (KW(10, 'ROJO'), 'feliz'), (KW(10, 'técnico'), 'guino'),
    (P(11), 'guino'), (KW(11, 'NO sirve'), 'sorpresa'), (KW(11, 'Apágalo'), 'feliz'), (KW(11, 'Gracias'), 'corazon'),
    (P(12), 'feliz'), (KW(12, 'RETO'), 'guino'), (KW(12, 'HONDO'), 'curioso'), (KW(12, 'Nos'), 'corazon'),
    (T_END_SNAP + 0.3, 'feliz'), (T_END_SNAP + 0.75, 'apagado'),
]

def setup_all():
    B.make_walks([(B.T_WALK_HOME, B.HOME_X, 0.5), (P(4) + 0.15, 300, 0.45), (P(6) + 0.1, B.HOME_X, 0.45),
                  (P(9) + 0.25, 300, 0.45), (P(11) + 0.25, B.HOME_X, 0.45)])
    B.TITLE = (S.fancy_text('¿CÓMO UN CELULAR', 80, top=(255, 255, 255), bot=(170, 210, 255), outline=(10, 30, 70)),
               S.fancy_text('AGUANTA EL AGUA?', 96, top=(170, 230, 255), bot=(40, 140, 230), outline=(6, 30, 70)))
    k0 = KW(0, 'AGUA')
    B.TITLE_BUMP = lambda t: 1 + 0.12 * S.jelly(t - k0, 3, 5) if t >= k0 else 1.0
    ev(k0 - 0.05, 'block', 0.5, 0.0, pitch=1.1)
    ev(B.T_TITLE_FLY, 'whoosh', 0.4, 0.0)
    setup_intro()
    B.DRAWERS_BACK.append(draw_intro)
    setup_p1(); add_panel(P(1) + 0.1, P(2) - 0.15, draw_p1)
    setup_p2(); add_panel(P(2) - 0.1, P(3) - 0.12, draw_p2)
    setup_p3(); add_panel(P(3), P(4) - 0.12, draw_p3)
    setup_p4(); add_panel(P(4), P(5) - 0.12, draw_p4)
    setup_p5(); add_panel(P(5), P(6) - 0.12, draw_p5, slap=False)
    setup_p6(); add_panel(P(6) - 0.1, P(7) - 0.12, draw_p6)
    setup_p7(); add_panel(P(7), P(8) - 0.12, draw_p7)
    setup_p8(); add_panel(P(8), P(9) - 0.12, draw_p8)
    setup_p9(); add_panel(P(9), P(10) - 0.12, draw_p9)
    setup_p10(); add_panel(P(10), P(11) - 0.12, draw_p10)
    setup_p11(); add_panel(P(11), P(12) - 0.3, draw_p11, slap=False)
    B.setup_Fin('RETO')


setup_all()
EVENTS = B.EVENTS
render_frame = B.render_frame
set_voice_env = B.set_voice_env


if __name__ == '__main__':
    print('duración', round(T_END, 2))
    for i in range(len(PHRASES)):
        print(i, round(P(i), 2), round(E(i), 2), PHRASES[i][1][:50])
