#!/usr/bin/env python3
# Portadas del capítulo 16 (rescatar los datos).
import diagrams as D
import scene as S
import datos as X
import thumbbase as T

WHITE = ((255, 255, 255), (255, 200, 150), (70, 20, 10))
ORANGE = ((255, 230, 140), (240, 120, 40), (70, 25, 5))

def v_a():
    img = T.base((255, 160, 120), deco=lambda k: X.photo(90, k))
    S.glow_fast(img, 640, 960, 520, (255, 170, 120), 0.6)
    T.glow_paste(img, X.phone_broken(330, 1.3, 1.0, 1.0), 640, 1000, angle=-0.05)
    T.title(img, '¿SE PUEDEN', 'RESCATAR?', WHITE, ORANGE, s1=116, s2=140)
    S.paste_center(img, D.label('TUS FOTOS ATRAPADAS', 52, fill=(255, 230, 120)), 540, 610)
    T.stamp(img, 16, 900, 720)
    T.character(img, 'sorpresa', x=300)
    return img

def v_b():
    img = T.base((255, 210, 100), seed=7, deco=lambda k: X.photo(80, k + 2))
    T.glow_paste(img, X.padlock(320), 520, 960, angle=-0.05)
    S.paste_center(img, X.key_img(300), 800, 860, angle=0.4)
    T.title(img, 'CANDADO', 'SIN LLAVE', ORANGE, WHITE, y=300, s1=130, s2=130)
    S.paste_center(img, D.label('¿Y TUS FOTOS?', 58, fill=(255, 230, 120)), 540, 620)
    T.character(img, 'pensando', x=780)
    T.stamp(img, 16, 220, 700)
    return img

if __name__ == '__main__':
    T.save(16, (('A', v_a), ('B', v_b)))
