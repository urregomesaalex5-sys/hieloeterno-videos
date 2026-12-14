#!/usr/bin/env python3
# Capítulo 16: ¿Se pueden RESCATAR los datos de un celular dañado? (pedido por @CésarSánchezBautista). Vertical 1080x1920, 30 fps.
# Gancho en el segundo 0: con la luz prendida, un celular cae del techo y se estrella (¡CRAC! a los 0,45 s); la pantalla
# queda en telaraña y por dentro se ven sus fotos atrapadas rebotando contra el vidrio.
# Regla: cada rótulo sale de VERIFICACION.md.
import math
from PIL import Image
import scene as S
import diagrams as D
import base as B
import datos as X
from base import P, E, KW, ev, panx, add_throw, thrown, pop_in, lbl, stamp, burst_at, add_panel, big_text, GEST, POINTS, JUMPS, SHAKES, react
from timeline import TL, PHRASES

W, H = S.W, S.H
B.LABEL_TXT = 'CAP. 16 · RESCATAR TUS DATOS'
OUTNAME = 'cap16_rescatar_datos.mp4'
B.INTRO_X = 230

# ======================= tiempos clave =======================
T_CRAC = 0.45
B.T_LIGHT = 0.0
T_BONK = T_CRAC                        # (la música usa este nombre)
T_TITLE = 0.0
B.T_TITLE_FLY = P(1) + 0.15
B.T_WALK_HOME = P(1) + 0.2
T_END_SNAP = B.T_END_SNAP
T_END = B.T_END
PH_C = (760, 700)

Q16 = ['¿se puede traspasar la información directamente', 'de la memoria interna a un dispositivo? Tengo',
       'información atrapada en un dispositivo muy', 'dañado y viejo']
import agua as A   # el globo de comentario en varias líneas vive en agua.py
def cbubble(heart=0.0, t=0.0):
    return A.bubble2(Q16, '@CésarSánchezBautista', 1160, heart=heart, t=t), 0.54


# ======================= intro: el celular que se estrella =======================
def setup_intro():
    ev(0.0, 'whoosh', 0.45, panx(PH_C[0]))
    ev(T_CRAC, 'crack', 0.9, panx(PH_C[0]))
    ev(T_CRAC + 0.02, 'thud', 0.6, panx(PH_C[0]))
    SHAKES.append((T_CRAC, 0.35, 14))
    JUMPS.append((T_CRAC + 0.05, 0.4, 45))
    ev(KW(0, 'ATRAPADAS') - 0.1, 'pop', 0.35, 0.3)
    ev(KW(0, 'RESCATAR') - 0.1, 'whoosh', 0.35, 0.3)
    GEST.append((KW(0, 'ESTRELLÓ') + 0.1, 0.9, 'facepalm'))
    GEST.append((KW(0, 'RESCATAR') - 0.1, 0.9, 'present'))

def draw_intro(cv, t):
    t_out = P(1) + 0.1
    if t > t_out + 0.4:
        return
    k = 1 - S.ease_in(S.seg(t, t_out, t_out + 0.35))
    dx = 520 * (1 - k)
    if t < T_CRAC:
        u = S.ease_in(S.seg(t, 0.0, T_CRAC))
        S.paste_center(cv, X.phone_broken(250, t, 0, 0), PH_C[0] + dx, 200 + (PH_C[1] - 200) * u, angle=0.6 * (1 - u))
    else:
        cr = S.ease_out(S.seg(t, T_CRAC, T_CRAC + 0.25))
        tr = S.seg(t, KW(0, 'ATRAPADAS') - 0.6, KW(0, 'ATRAPADAS'))
        j = S.jelly(t - T_CRAC, 4, 5)
        S.paste_center(cv, X.phone_broken(300, t, cr, max(0.25, tr)), PH_C[0] + dx, PH_C[1], sx=1 + 0.08 * j, sy=1 - 0.08 * j)
        burst_at(cv, t, T_CRAC, '¡CRAC!', PH_C[0] + dx + 150, PH_C[1] + 180, 64, d=0.9)
        if t >= KW(0, 'ATRAPADAS'):
            lbl(cv, 'FOTOS ATRAPADAS', PH_C[0] + dx, PH_C[1] + 350, pop_in(t, KW(0, 'ATRAPADAS')) * k, (255, 220, 120), 30)

def intro_pose(p, t, x, yf):
    if t < T_CRAC + 0.05:
        p.head = (p.head[0] - 0.08, p.head[1] + 0.4, p.head[2]); p.look = (1.0, 0.5); p.lean += 0.05
    else:
        j = S.jelly(t - T_CRAC, 3.0, 4.0)
        p.sx *= 1 + 0.05 * j; p.sy *= 1 - 0.05 * j
B.intro_pose = intro_pose


# ======================= frase 1: el comentario y la promesa =======================
P1 = {}
def setup_p1():
    P1['c'] = P(1) + 0.15
    P1['prom'] = KW(1, 'FÁCIL') - 0.5
    ev(P1['c'], 'pop', 0.45, 0.3); ev(P1['prom'], 'whoosh', 0.4, 0.3); ev(P1['prom'] + 0.35, 'block', 0.5, 0.3)
    GEST.append((P1['c'] + 0.1, 0.9, 'present'))

def draw_p1(cv, t):
    im, sc = cbubble()
    S.paste_center(cv, im, 660, 410, scale=sc * pop_in(t, P1['c']))
    if t >= P1['prom']:
        u = S.ease_out(S.seg(t, P1['prom'], P1['prom'] + 0.35))
        y = 740 - 500 * (1 - u)
        S.paste_center(cv, X.cloud(300), 690, y)
        S.paste_center(cv, big_text('?', 90, (255, 240, 170), (250, 170, 40), (70, 30, 5)), 690, y + 10, scale=u)
        lbl(cv, 'AL FINAL: LO MÁS FÁCIL', 690, y + 140, u, (255, 220, 120), 30)


# ======================= frase 2: el chip de memoria (cap. 6) =======================
P2 = {}
def setup_p2():
    P2['b'] = P(2) + 0.05
    P2['chip'] = KW(2, 'CHIP') - 0.15
    P2['sold'] = KW(2, 'soldado') - 0.15
    P2['el'] = KW(2, 'ELECTRONES') - 0.15
    P2['c6'] = KW(2, 'CAP. 6') - 0.15
    ev(P2['b'], 'whoosh', 0.4, 0.3)
    ev(P2['chip'], 'block', 0.45, 0.3)
    ev(P2['sold'], 'zap', 0.3, 0.3)
    ev(P2['el'], 'tink', 0.35, 0.3, f=2800)
    ev(P2['c6'], 'thud', 0.45, 0.3)
    GEST.append((P2['chip'], 0.8, 'present'))
    B.DIAGRAM_WINDOWS.append((P(2) + 0.6, P(3) - 0.2))

def draw_p2(cv, t):
    glow = S.seg(t, P2['chip'], P2['chip'] + 0.3) * (0.6 + 0.4 * math.sin(t * 5))
    S.paste_center(cv, X.board_chip(t, 560, glow), 690, 520, scale=pop_in(t, P2['b']))
    if t >= P2['chip']:
        lbl(cv, 'CHIP DE MEMORIA', 690, 300, pop_in(t, P2['chip']), (255, 220, 120), 30)
    if t >= P2['sold']:
        lbl(cv, 'SOLDADO A LA PLACA', 690, 720, pop_in(t, P2['sold']), (200, 210, 230), 26)
    if t >= P2['el']:
        S.paste_center(cv, X.bits_cloud(t, 420, 180), 690, 830, scale=pop_in(t, P2['el']))
    stamp(cv, t, P2['c6'], 'CAP. 6 · LA MEMORIA', 720, 1010, 38, (250, 170, 40))


# ======================= frase 3: depende de qué tan viejo =======================
P3 = {}
def setup_p3():
    P3['c'] = P(3) + 0.02
    P3['v'] = KW(3, 'VIEJO') - 0.2
    ev(P3['c'], 'boing', 0.4, 0.0, f0=420, f1=200)
    ev(P3['v'], 'pop', 0.4, panx(540)); ev(P3['v'] + 0.25, 'pop', 0.4, panx(850))
    GEST.append((P3['v'], 0.8, 'chin'))

def draw_p3(cv, t):
    burst_at(cv, t, P3['c'], 'RESPUESTA CORTA', 690, 320, 44, d=1.2, angle=-0.05)
    if t >= P3['v']:
        S.paste_center(cv, X.age_card(True, 260), 540, 650, scale=pop_in(t, P3['v']))
        S.paste_center(cv, X.age_card(False, 260), 850, 650, scale=pop_in(t, P3['v'] + 0.25))
        lbl(cv, 'DEPENDE', 690, 880, pop_in(t, P3['v'] + 0.5), (255, 255, 255), 34)


# ======================= frase 4: chip-off en los viejos =======================
P4 = {}
def setup_p4():
    P4['b'] = P(4) + 0.05
    P4['air'] = KW(4, 'AIRE') - 0.2
    P4['lift'] = KW(4, 'LECTOR') - 0.9
    P4['rd'] = KW(4, 'LECTOR') - 0.15
    P4['copy'] = KW(4, 'copiaba') - 0.1
    P4['off'] = KW(4, 'CHIP-OFF') - 0.1
    ev(P4['air'], 'fan', 0.35, 0.3, dur=1.4)
    ev(P4['lift'] + 0.3, 'pop', 0.4, 0.3)
    ev(P4['rd'], 'block', 0.45, 0.3)
    ev(P4['copy'], 'chime', 0.35, 0.3)
    ev(P4['off'], 'thud', 0.5, 0.3)
    B.DIAGRAM_WINDOWS.append((P(4) + 0.6, P(5) - 0.2))

def draw_p4(cv, t):
    lbl(cv, 'CELULAR VIEJO', 690, 285, pop_in(t, P4['b']), (250, 190, 90), 30)
    lift = S.ease_io(S.seg(t, P4['lift'], P4['lift'] + 0.6))
    mv = S.ease_io(S.seg(t, P4['rd'], P4['rd'] + 0.5))
    S.paste_center(cv, X.board_chip(t, 460, 0, chip=False), 560, 620, scale=pop_in(t, P4['b']))
    # el chip: soldado, luego levantado, luego viaja al lector
    cx = 560 + (860 - 560) * mv; cy = 620 - 150 * lift + (470 - 470) * mv
    chip = X.board_chip(t, 460, 0, True, 0.0).crop((140, 80, 320, 200))
    S.paste_center(cv, chip, cx, cy, scale=pop_in(t, P4['b']))
    if t >= P4['air'] and mv < 0.2:
        on = S.seg(t, P4['air'], P4['air'] + 0.2) * (1 - S.seg(t, P4['lift'] + 0.4, P4['lift'] + 0.6))
        S.paste_center(cv, X.hot_air(t, 220, on), 560, 390, alpha=1 - mv * 5)
        if on > 0:
            lbl(cv, 'AIRE CALIENTE', 400, 400, on, (255, 160, 90), 24)
    if lift > 0 and mv < 1:
        S.paste_center(cv, X.tweezers(200, lift), cx, cy - 110, alpha=1 - mv)
    if t >= P4['rd'] - 0.2:
        S.paste_center(cv, X.reader(240), 860, 650, scale=pop_in(t, P4['rd'] - 0.2))
    if t >= P4['copy']:
        n = int(1 + 5 * S.seg(t, P4['copy'], P4['off'] + 0.3))
        S.paste_center(cv, X.laptop(320, t, 0, n), 700, 880, scale=pop_in(t, P4['copy']))
    stamp(cv, t, P4['off'], 'CHIP-OFF', 690, 1030, 48, (250, 170, 40))


# ======================= frase 5: cifrado = rompecabezas =======================
P5 = {}
def setup_p5():
    P5['raro'] = P(5) + 0.02
    P5['cif'] = KW(5, 'CIFRAN') - 0.15
    P5['rev'] = KW(5, 'REVUELTAS') - 0.3
    P5['rom'] = KW(5, 'rompecabezas') - 0.15
    ev(P5['raro'], 'boing', 0.4, 0.0, f0=420, f1=180)
    ev(P5['cif'], 'lock', 0.45, 0.3)
    ev(P5['rev'], 'whoosh', 0.45, 0.3, dur=0.8)
    ev(P5['rom'], 'pop', 0.35, 0.3)
    GEST.append((P5['raro'] + 0.1, 0.6, 'chin'))
    GEST.append((P5['rom'], 0.8, 'shrug'))
    B.DIAGRAM_WINDOWS.append((P(5) + 0.6, P(6) - 0.2))

def draw_p5(cv, t):
    burst_at(cv, t, P5['raro'], '¡LO RARO!', 690, 290, 50, d=1.0, angle=-0.06)
    if t >= P5['cif'] - 0.3:
        k = S.ease_io(S.seg(t, P5['rev'], P5['rev'] + 0.9))
        S.paste_center(cv, X.scramble(k, t, 360), 690, 600, scale=pop_in(t, P5['cif'] - 0.3))
    if t >= P5['cif']:
        lbl(cv, 'HOY: CIFRAN TODO', 690, 380, pop_in(t, P5['cif']), (120, 210, 255), 30)
    if t >= P5['rom']:
        lbl(cv, 'UN ROMPECABEZAS IMPOSIBLE', 690, 900, pop_in(t, P5['rom']), (255, 220, 120), 28)


# ======================= frase 6: la llave vive en el procesador =======================
P6 = {}
def setup_p6():
    P6['key'] = KW(6, 'LLAVE') - 0.2
    P6['cpu'] = KW(6, 'PROCESADOR') - 0.3
    P6['pin'] = KW(6, 'clave') - 0.2
    ev(P6['key'], 'tink', 0.4, 0.3, f=2400)
    ev(P6['cpu'], 'whoosh', 0.4, 0.3)
    ev(P6['cpu'] + 0.5, 'lock', 0.5, 0.3)
    ev(P6['pin'], 'beep', 0.35, 0.3)
    GEST.append((P6['key'], 0.8, 'present'))
    B.DIAGRAM_WINDOWS.append((P(6) + 0.6, P(7) - 0.2))

def draw_p6(cv, t):
    kin = S.ease_io(S.seg(t, P6['cpu'] + 0.1, P6['cpu'] + 0.5))
    if t >= P6['cpu']:
        S.paste_center(cv, X.cpu_vault(t, 400, kin, S.seg(t, P6['pin'], P6['pin'] + 0.3)), 690, 600, scale=pop_in(t, P6['cpu']))
        lbl(cv, 'ZONA SEGURA DEL PROCESADOR', 690, 850, pop_in(t, P6['cpu'] + 0.3), (255, 220, 120), 26)
    if t >= P6['key'] and kin < 1:
        u = S.ease_out(S.seg(t, P6['key'], P6['key'] + 0.3))
        S.paste_center(cv, X.key_img(200), 690, 300 + 40 * math.sin(t * 4), scale=u * (1 - kin), angle=0.15 * math.sin(t * 3))
        lbl(cv, 'LA LLAVE', 690, 390, u * (1 - kin), (250, 200, 60), 28)
    if t >= P6['pin']:
        X.chain(cv, (690, 760), (690, 960), S.seg(t, P6['pin'], P6['pin'] + 0.5), t)
        lbl(cv, 'AMARRADA A TU CLAVE', 690, 990, pop_in(t, P6['pin'] + 0.3), (200, 210, 230), 26)


# ======================= frase 7: solo el chip = candado sin llave =======================
P7 = {}
def setup_p7():
    P7['chip'] = P(7) + 0.05
    P7['lock'] = KW(7, 'CANDADO') - 0.2
    P7['ruido'] = KW(7, 'RUIDO') - 0.2
    P7['roba'] = KW(7, 'roba') - 0.2
    ev(P7['chip'], 'pop', 0.4, 0.3)
    ev(P7['lock'], 'lock', 0.5, 0.3)
    ev(P7['ruido'], 'static', 0.45, 0.3, dur=0.9)
    ev(P7['roba'], 'thud', 0.45, 0.3)
    GEST.append((P7['ruido'], 0.7, 'shrug'))
    react(P7['roba'] + 0.5, 0.45, 40, 'thumbs')
    B.DIAGRAM_WINDOWS.append((P(7) + 0.6, P(8) - 0.2))

def draw_p7(cv, t):
    chip = X.board_chip(t, 460, 0, True, 0.0).crop((140, 80, 320, 200))
    S.paste_center(cv, chip, 520, 360, scale=1.3 * pop_in(t, P7['chip']))
    lbl(cv, 'SOLO EL CHIP', 520, 460, pop_in(t, P7['chip']), (220, 224, 236), 24)
    if t >= P7['lock']:
        S.paste_center(cv, X.padlock(200), 860, 400, scale=pop_in(t, P7['lock']))
        lbl(cv, 'CANDADO SIN LLAVE', 860, 560, pop_in(t, P7['lock'] + 0.2), (250, 200, 60), 24)
    if t >= P7['ruido']:
        S.paste_center(cv, X.noise_screen(t, 400, 260), 690, 730, scale=pop_in(t, P7['ruido']))
        lbl(cv, 'PURO RUIDO', 690, 890, pop_in(t, P7['ruido'] + 0.2), (255, 255, 255), 28)
    if t >= P7['roba']:
        lbl(cv, 'SI ROBAN EL CHIP: NO VEN TUS FOTOS', 690, 990, pop_in(t, P7['roba']), (140, 230, 160), 24)


# ======================= frase 8: revivir el celular original =======================
P8 = {}
def setup_p8():
    P8['ph'] = P(8) + 0.05
    # en esta frase la voz sigue después del subtítulo ("Ahí pones tu clave y copias todo"),
    # así que los tiempos salen de la posición de cada palabra en el texto que se grabó
    TF = lambda f: P(8) + f * (E(8) - P(8))
    P8['tec'] = TF(0.351) - 0.15
    P8['t'] = [TF(0.511) - 0.15, TF(0.586) - 0.15, TF(0.644) - 0.15]
    P8['on'] = TF(0.764) - 0.1
    P8['copy'] = TF(0.885) - 0.2
    ev(P8['ph'], 'whoosh', 0.4, 0.3)
    ev(P8['tec'], 'zap', 0.3, 0.3)
    for t0 in P8['t']:
        ev(t0, 'pop', 0.4, 0.3)
    ev(P8['on'], 'chime', 0.45, 0.3)
    ev(P8['copy'], 'whoosh', 0.35, 0.3, dur=1.2)
    GEST.append((P8['tec'], 0.8, 'count'))
    react(P8['on'] + 0.1, 0.45, 60, 'up')
    B.DIAGRAM_WINDOWS.append((P(8) + 0.6, P(9) - 0.2))

def draw_p8(cv, t):
    lbl(cv, 'REVIVIR EL ORIGINAL', 690, 285, pop_in(t, P8['ph']), (140, 230, 160), 30)
    on = t >= P8['on']
    S.paste_center(cv, X.phone_broken(200, t, 1.0, 0.0, screen_on=on), 530, 560, scale=pop_in(t, P8['ph']))
    if t >= P8['tec']:
        S.paste_center(cv, X.soldering(240, t), 790, 420, scale=pop_in(t, P8['tec']), angle=0.2 * math.sin(t * 6))
    for j, (k, t0) in enumerate(zip(('conector', 'corto', 'bateria'), P8['t'])):
        if t >= t0:
            S.paste_center(cv, X.tools_row(k, 120), 760 + (j - 1) * 135, 580, scale=pop_in(t, t0))
    if on:
        burst_at(cv, t, P8['on'], '¡PRENDIÓ!', 530, 330, 40, d=1.0)
        prog = S.seg(t, P8['copy'], E(8))
        S.paste_center(cv, X.laptop(360, t, prog, int(6 * prog)), 760, 860, scale=pop_in(t, P8['copy'] - 0.2))
        if t >= P8['copy']:
            lbl(cv, 'PONES TU CLAVE Y COPIAS TODO', 690, 1020, pop_in(t, P8['copy']), (255, 220, 120), 24)


# ======================= frase 9: lo que NO hay que hacer =======================
P9 = {}
def setup_p9():
    P9['ojo'] = P(9) + 0.02
    P9['cal'] = KW(9, 'calientes') - 0.15
    P9['con'] = KW(9, 'CONGELES') - 0.15
    P9['rst'] = KW(9, 'RESTABLEZCAS') - 0.15
    P9['key'] = KW(9, 'LLAVE') - 0.15
    ev(P9['ojo'], 'boing', 0.35, 0.0, f0=420, f1=180)
    for t0 in (P9['cal'], P9['con'], P9['rst']):
        ev(t0, 'pop', 0.4, 0.3); ev(t0 + 0.3, 'thud', 0.4, 0.3)
    ev(P9['key'], 'crack', 0.5, 0.3)
    GEST.append((P9['ojo'], 0.7, 'stop'))
    GEST.append((P9['key'], 0.8, 'facepalm'))
    B.DIAGRAM_WINDOWS.append((P(9) + 0.6, P(10) - 0.2))

def draw_p9(cv, t):
    burst_at(cv, t, P9['ojo'], '¡OJO!', 690, 290, 52, d=0.9, angle=-0.06)
    for j, (k, t0, txt) in enumerate(zip(('calor', 'congelador', 'reset'), (P9['cal'], P9['con'], P9['rst']),
                                          ('CALOR', 'CONGELADOR', 'DE FÁBRICA'))):
        if t >= t0:
            x = 510 + j * 180
            S.paste_center(cv, X.tools_row(k, 150), x, 520, scale=pop_in(t, t0))
            X.x_over(cv, x, 520, 62, S.seg(t, t0 + 0.3, t0 + 0.45))
            lbl(cv, txt, x, 630, pop_in(t, t0 + 0.1), (255, 140, 120), 22)
    if t >= P9['key']:
        u = S.seg(t, P9['key'], P9['key'] + 0.6)
        S.paste_center(cv, X.key_img(220), 690, 800 + 60 * u, alpha=1 - u, angle=0.4 * u)
        if u > 0.2:
            lbl(cv, 'BORRA LA LLAVE PARA SIEMPRE', 690, 920, S.seg(u, 0.2, 0.5), (255, 120, 120), 28)


# ======================= frase 10: pantalla rota, OTG y microSD =======================
P10 = {}
def setup_p10():
    P10['ph'] = KW(10, 'PANTALLA') - 0.2
    P10['m'] = KW(10, 'MOUSE') - 0.2
    P10['otg'] = KW(10, 'OTG') - 0.3
    P10['sd'] = KW(10, 'MICROSD') - 0.2
    P10['rd'] = KW(10, 'otro') - 0.2
    ev(P10['ph'], 'crack', 0.35, 0.3)
    ev(P10['m'], 'pop', 0.4, 0.3); ev(P10['otg'], 'block', 0.4, 0.3)
    ev(P10['m'] + 0.9, 'click', 0.5, 0.3); ev(P10['m'] + 1.6, 'click', 0.5, 0.3)
    ev(P10['sd'], 'eject', 0.35, 0.3, dur=0.5)
    ev(P10['rd'], 'block', 0.45, 0.3)
    GEST.append((P10['m'], 0.8, 'present'))
    B.DIAGRAM_WINDOWS.append((P(10) + 0.6, P(11) - 0.2))

def draw_p10(cv, t):
    sdph = S.ease_io(S.seg(t, P10['sd'] - 0.2, P10['sd'] + 0.2))
    if sdph < 1:
        a = 1 - sdph
        cur = None
        if t >= P10['otg']:
            u = (t - P10['otg']) * 0.5
            cur = (0.5 + 0.35 * math.sin(u * 3), 0.5 + 0.3 * math.sin(u * 2.2))
        S.paste_center(cv, X.phone_broken(210, t, 1.0, 0.0, black=True, cursor=cur), 540, 560, scale=pop_in(t, P10['ph']), alpha=a)
        lbl(cv, 'PANTALLA ROTA, PERO PRENDE', 690, 285, pop_in(t, P10['ph']) * a, (255, 220, 120), 26)
        if t >= P10['m']:
            S.paste_center(cv, X.mouse(150, S.seg(t, P10['m'] + 0.9, P10['m'] + 1.0) * (1 - S.seg(t, P10['m'] + 1.1, P10['m'] + 1.2))), 870, 520, scale=pop_in(t, P10['m']), alpha=a)
            lbl(cv, 'ANDROID + MOUSE', 870, 680, pop_in(t, P10['m']) * a, (140, 230, 160), 24)
        if t >= P10['otg']:
            S.paste_center(cv, X.otg(220), 720, 820, scale=pop_in(t, P10['otg']), alpha=a)
            lbl(cv, 'ADAPTADOR OTG', 720, 900, pop_in(t, P10['otg']) * a, (200, 210, 230), 24)
    if sdph > 0:
        u = S.ease_out(S.seg(t, P10['sd'], P10['sd'] + 0.6))
        x = 520 + (840 - 520) * S.ease_io(S.seg(t, P10['rd'], P10['rd'] + 0.5))
        y = 600 - 120 * math.sin(math.pi * S.seg(t, P10['rd'], P10['rd'] + 0.5))
        S.paste_center(cv, X.microsd(150), x, y, scale=u)
        lbl(cv, 'LA MICROSD', 520, 330, u, (250, 200, 60), 28)
        if t >= P10['rd'] - 0.2:
            S.paste_center(cv, X.reader(260, 'OTRO APARATO'), 840, 720, scale=pop_in(t, P10['rd'] - 0.2))


# ======================= frase 11: lo prometido (la nube) y gracias =======================
P11 = {}
def setup_p11():
    P11['cl'] = KW(11, 'HOY') - 0.2
    P11['up'] = KW(11, 'NUBE') - 0.1
    P11['ok'] = KW(11, 'salvo') - 0.3
    P11['gr'] = KW(11, 'Gracias') - 0.1
    ev(P11['cl'], 'whoosh', 0.4, 0.3)
    ev(P11['up'], 'whoosh', 0.35, 0.3, dur=1.2)
    ev(P11['ok'], 'chime', 0.45, 0.3)
    ev(P11['gr'], 'pop', 0.4, 0.3)
    react(P11['ok'] + 0.05, 0.45, 50, 'thumbs')
    GEST.append((P11['gr'], 1.0, 'chest'))

def draw_p11(cv, t):
    lbl(cv, 'LO PROMETIDO: ACTIVA HOY', 690, 285, pop_in(t, P(11)), (255, 220, 120), 30)
    if t >= P11['cl']:
        S.paste_center(cv, X.cloud(360, S.seg(t, P11['ok'], P11['ok'] + 0.3)), 690, 450, scale=pop_in(t, P11['cl']))
        lbl(cv, 'COPIA EN LA NUBE', 690, 590, pop_in(t, P11['cl'] + 0.2), (170, 210, 255), 28)
    if t >= P11['up'] and t < P11['gr']:
        for k in range(5):
            ph = ((t - P11['up']) * 0.9 + k / 5) % 1.0
            S.paste_center(cv, X.photo(90, k), 560 + k * 60, 760 - 280 * ph, alpha=math.sin(ph * math.pi))
    if t >= P11['gr']:
        im, sc = cbubble(1.0, t)
        S.paste_center(cv, im, 670, 820, scale=sc * pop_in(t, P11['gr']))


# ======================= cierre =======================
B.RETO_IMG = lambda t: X.reto_card(t)


# ======================= expresiones y caminatas =======================
B.EXPR[:] = [
    (0.0, 'curioso'), (T_CRAC, 'sorpresa'), (KW(0, 'ESTRELLÓ'), 'pensando'), (KW(0, 'RESCATAR'), 'curioso'),
    (P(1), 'feliz'), (KW(1, 'FÁCIL'), 'guino'),
    (P(2), 'curioso'), (KW(2, 'ELECTRONES'), 'feliz'), (KW(2, 'CAP. 6'), 'guino'),
    (P(3), 'sorpresa'), (KW(3, 'VIEJO'), 'pensando'),
    (P(4), 'curioso'), (KW(4, 'AIRE'), 'sorpresa'), (KW(4, 'copiaba'), 'feliz'),
    (P(5), 'guino'), (KW(5, 'CIFRAN'), 'sorpresa'), (KW(5, 'rompecabezas'), 'pensando'),
    (P(6), 'curioso'), (KW(6, 'PROCESADOR'), 'feliz'), (KW(6, 'clave'), 'guino'),
    (P(7), 'sorpresa'), (KW(7, 'RUIDO'), 'pensando'), (KW(7, 'roba'), 'feliz'),
    (P(8), 'feliz'), (P(8) + 0.35 * (E(8) - P(8)), 'curioso'), (P(8) + 0.76 * (E(8) - P(8)), 'feliz'),
    (P(9), 'sorpresa'), (KW(9, 'RESTABLEZCAS'), 'pensando'), (KW(9, 'LLAVE'), 'sorpresa'),
    (P(10), 'curioso'), (KW(10, 'MOUSE'), 'feliz'), (KW(10, 'MICROSD'), 'guino'),
    (P(11), 'feliz'), (KW(11, 'NUBE'), 'guino'), (KW(11, 'Gracias'), 'corazon'),
    (P(12), 'feliz'), (KW(12, 'RETO'), 'guino'), (KW(12, 'CHIP-OFF'), 'curioso'), (KW(12, 'Nos'), 'corazon'),
    (T_END_SNAP + 0.3, 'feliz'), (T_END_SNAP + 0.75, 'apagado'),
]

def setup_all():
    B.make_walks([(B.T_WALK_HOME, B.HOME_X, 0.5), (P(4) + 0.15, 300, 0.45), (P(6) + 0.1, B.HOME_X, 0.45),
                  (P(9) + 0.25, 300, 0.45), (P(11) + 0.25, B.HOME_X, 0.45)])
    B.TITLE = (S.fancy_text('¿SE PUEDEN RESCATAR', 74, top=(255, 255, 255), bot=(255, 200, 150), outline=(70, 20, 10)),
               S.fancy_text('TUS DATOS?', 104, top=(255, 230, 140), bot=(240, 120, 40), outline=(70, 25, 5)))
    k0 = KW(0, 'RESCATAR')
    B.TITLE_BUMP = lambda t: 1 + 0.12 * S.jelly(t - k0, 3, 5) if t >= k0 else 1.0
    ev(k0 - 0.05, 'block', 0.5, 0.0, pitch=1.1)
    ev(B.T_TITLE_FLY, 'whoosh', 0.4, 0.0)
    setup_intro()
    B.DRAWERS_BACK.append(draw_intro)
    setup_p1(); add_panel(P(1) + 0.1, P(2) - 0.15, draw_p1)
    setup_p2(); add_panel(P(2), P(3) - 0.12, draw_p2)
    setup_p3(); add_panel(P(3), P(4) - 0.12, draw_p3)
    setup_p4(); add_panel(P(4), P(5) - 0.12, draw_p4)
    setup_p5(); add_panel(P(5), P(6) - 0.12, draw_p5)
    setup_p6(); add_panel(P(6), P(7) - 0.12, draw_p6)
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
