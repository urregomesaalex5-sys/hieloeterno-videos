#!/usr/bin/env python3
# Portadas del video de regreso: A (Instagram) y B (TikTok).
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import scene as S
import diagrams as D
import lab as LB
import char3d as C
import regreso as R

W, H = 1080, 1920
os.makedirs('out', exist_ok=True)


def base(ray_col=(255, 210, 110)):
    img = LB.layers()['full'].copy()
    img = Image.fromarray((np.array(img.convert('RGB'), np.float32) * 0.6).astype(np.uint8)).convert('RGBA')
    rays = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rays)
    cx, cy = 540, 980
    for k in range(16):
        a0 = k * 2 * math.pi / 16; a1 = a0 + 0.12
        d.polygon([(cx, cy), (cx + 1600 * math.cos(a0), cy + 1600 * math.sin(a0)), (cx + 1600 * math.cos(a1), cy + 1600 * math.sin(a1))], fill=ray_col + (44,))
    img.alpha_composite(rays.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, S.ROOM_T], fill=(20, 14, 8))
    d.rectangle([0, S.FLOOR_B, W, H], fill=(20, 14, 8))
    S.paste_center(img, R.cobweb(240), 120, S.ROOM_T + 120)
    S.paste_center(img, R.cobweb(240, True), W - 120, S.ROOM_T + 120)
    return img


def character(img, expr='feliz', x=560, arms_up=True):
    ch = C.Character()
    if arms_up:
        p = C.Pose(expr=expr, rarm=(0.2, 0, 2.6), relbow=0.3, larm=(0.2, 0, 2.6), lelbow=0.3, head=(0.1, -0.15, 0.06))
    else:
        p = C.Pose(expr=expr, rarm=(2.6, 0, -0.5), relbow=2.1, larm=(0.4, 0, 0.5), lelbow=0.9, head=(0.05, 0.2, 0.08))
    p.expr = expr
    ch.render(img, p, dict(scale=32, ox=x, oy=H + 420, view_yaw=0.25), light=1.0, t=0.2)
    S.glow_fast(img, x, H + 420 - 28 * 32, 260, (255, 190, 90), 0.25)


def title(img, y=330):
    S.paste_center(img, S.fancy_text('¡VOLVÍ!', 200, top=(255, 230, 120), bot=(255, 120, 30), outline=(70, 25, 5)), 540, y, angle=-0.04)


def v_a():
    img = base()
    title(img)
    S.paste_center(img, D.label('¿POR QUÉ ME FUI?', 62, fill=(255, 230, 120)), 540, 560)
    S.paste_center(img, R.calendar(33, 280), 830, 820, angle=-0.12)
    character(img, 'feliz', x=420)
    return img


def v_b():
    img = base(ray_col=(140, 220, 255))
    title(img, 310)
    S.paste_center(img, D.label('LES CUENTO LA VERDAD', 54, fill=(255, 230, 120)), 540, 540)
    for k in range(3):
        S.paste_center(img, R.video_card('ia', 170), 240 + 150 * k, 820 + 20 * (k % 2), angle=0.1 - 0.1 * k, alpha=0.75)
    S.glow_fast(img, 850, 800, 170, (255, 220, 120), 0.7)
    S.paste_center(img, R.video_card('nuevo', 210), 850, 800, angle=-0.08)
    character(img, 'sorpresa', x=600, arms_up=False)
    return img


if __name__ == '__main__':
    out = {}
    for k, fn in (('A', v_a), ('B', v_b)):
        im = fn().convert('RGB')
        im.save(f'out/regreso_portada_{k}.jpg', quality=92)
        out[k] = im
    sheet = Image.new('RGB', (W, H // 2))
    for i, k in enumerate(out):
        sheet.paste(out[k].resize((W // 2, H // 2)), (i * W // 2, 0))
    sheet.save('out/portadas_comparacion.jpg', quality=90)
