#!/usr/bin/env python3
# Portadas del capítulo 15 (el celular y el agua).
import diagrams as D
import scene as S
import agua as A
import thumbbase as T

WHITE = ((255, 255, 255), (170, 210, 255), (10, 30, 70))
BLUE = ((170, 230, 255), (40, 140, 230), (6, 30, 70))

def v_a():
    img = T.base((120, 200, 255), deco=lambda k: A.drop_img(90, 'feliz' if k % 2 else None))
    S.glow_fast(img, 620, 1000, 520, (120, 170, 255), 0.7)
    S.paste_center(img, A.tank(560, 420, 0.62, 0.3, 0.5), 640, 1150)
    ph = A.phone(300, holes=1.0, t=0.2)
    S.paste_center(img, ph, 640, 850, angle=-0.06)
    A.drops(img, 0.35, (700, 1110), 14, seed=3, spread=0.9)
    T.title(img, '¿CÓMO AGUANTA', 'EL AGUA?', WHITE, BLUE, s1=112, s2=140)
    T.stamp(img, 15, 880, 620)
    T.character(img, 'sorpresa', x=300)
    return img

def v_b():
    img = T.base((255, 230, 120), seed=7, deco=lambda k: A.drop_img(80))
    T.glow_paste(img, A.rice_bowl(420, q=1.0), 600, 920, angle=0.04)
    T.title(img, '¿ARROZ', '¿O NO?', ((255, 240, 170), (250, 170, 40), (70, 30, 5)), BLUE, y=300, s1=140, s2=140)
    S.paste_center(img, D.label('CELULAR MOJADO', 56, fill=(170, 230, 255)), 540, 620)
    T.character(img, 'pensando', x=780)
    T.stamp(img, 15, 220, 700)
    return img

if __name__ == '__main__':
    T.save(15, (('A', v_a), ('B', v_b)))
