#!/usr/bin/env python3
# Portadas del capítulo 14 (la tarjeta madre).
import diagrams as D
import pc as PC
import thumbbase as T

ORANGE = ((255, 240, 170), (250, 170, 40), (70, 30, 5))
GREEN = ((170, 255, 200), (40, 170, 100), (8, 50, 20))

def v_a():
    img = T.base((140, 255, 190), deco=lambda k: PC.icon(('usb', 'disco', 'sonido', 'ram', 'cpu')[k % 5], 100))
    T.glow_paste(img, PC.tower(0.4, 1.0, 420, 700), 640, 1010, scale=1.0, angle=-0.04)
    T.title(img, '¿QUÉ ES UNA', 'TARJETA MADRE?', ORANGE, GREEN, s1=116, s2=104)
    T.stamp(img, 14, 880, 620)
    T.character(img, 'sorpresa', x=320)
    return img

def v_b():
    img = T.base((255, 210, 120), seed=7, deco=lambda k: PC.icon(('usb', 'disco', 'sonido', 'ram')[k % 4], 100))
    T.glow_paste(img, PC.bios_chip(1.0, 460, 0.6), 600, 900, angle=0.04)
    T.title(img, 'LO PRIMERO QUE', 'DESPIERTA', ORANGE, GREEN, y=300, s1=104, s2=132)
    import scene as S
    S.paste_center(img, D.label('¡BIP!', 70, fill=(255, 230, 120)), 820, 640, angle=0.1)
    T.character(img, 'feliz', x=780)
    T.stamp(img, 14, 220, 640)
    return img

if __name__ == '__main__':
    T.save(14, (('A', v_a), ('B', v_b)))
