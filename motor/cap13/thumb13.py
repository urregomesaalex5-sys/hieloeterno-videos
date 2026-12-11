#!/usr/bin/env python3
# Portadas del capítulo 13 (el internet muerto) (el miniaturista hace varias versiones y se comparan).
import math
import random
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import scene as S
import diagrams as D

import inductor as I

import lab as LB
import char3d as C

W, H = 1080, 1920
os.makedirs('out', exist_ok=True)


def base(ray_col=(140, 255, 200), seed=4, deco=6):
    img = LB.layers()['full'].copy()
    img = Image.fromarray((np.array(img.convert('RGB'), np.float32) * 0.78).astype(np.uint8)).convert('RGBA')
    rays = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rays)
    cx, cy = 540, 900
    for k in range(16):
        a0 = k * 2 * math.pi / 16; a1 = a0 + 0.12
        d.polygon([(cx, cy), (cx + 1600 * math.cos(a0), cy + 1600 * math.sin(a0)), (cx + 1600 * math.cos(a1), cy + 1600 * math.sin(a1))],
                  fill=ray_col + (42,))
    img.alpha_composite(rays.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, S.ROOM_T], fill=(30, 18, 8))
    d.rectangle([0, S.FLOOR_B, W, H], fill=(30, 18, 8))
    r = random.Random(seed)
    for k in range(deco):
        x = r.choice([r.uniform(60, 170), r.uniform(910, 1020)]); y = r.uniform(600, 1300)
        S.paste_center(img, M.toy_motor(80), x, y, angle=r.uniform(-0.6, 0.6))
    return img


def glow_paste(img, lay, x, y, scale=1.0, angle=0.0, col_blur=18, times=2):
    g = lay.filter(ImageFilter.GaussianBlur(col_blur))
    for _ in range(times):
        S.paste_center(img, g, x, y, scale=scale, angle=angle)
    S.paste_center(img, lay, x, y, scale=scale, angle=angle)


def character(img, expr='sorpresa', x=560, sx=1.0, sy=1.0, pose=None):
    ch = C.Character()
    p = pose or C.Pose(expr=expr, rarm=(2.4, 0, 0.5), relbow=0.6, larm=(0.4, 0, 0.5), lelbow=0.9, head=(0.1, -0.2, 0.08))
    p.expr = expr; p.sx = sx; p.sy = sy
    ch.render(img, p, dict(scale=32, ox=x, oy=H + 420, view_yaw=0.25), light=1.0, t=0.2)
    S.glow_fast(img, x, H + 420 - 28 * 32, 260, (255, 150, 60), 0.25)


def stamp(img, x=860, y=760):
    st = S.fancy_text('CAP. 11', 64, top=(150, 255, 210), bot=(30, 170, 120), outline=(5, 50, 30))
    S.paste_center(img, st, x, y, angle=-0.12)
import dead as DD


def base13(ray_col=(255, 110, 120), seed=4):
    img = LB.layers()['full'].copy()
    img = Image.fromarray((np.array(img.convert('RGB'), np.float32) * 0.55).astype(np.uint8)).convert('RGBA')
    rays = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rays)
    cx, cy = 540, 980
    for k in range(16):
        a0 = k * 2 * math.pi / 16; a1 = a0 + 0.12
        d.polygon([(cx, cy), (cx + 1600 * math.cos(a0), cy + 1600 * math.sin(a0)), (cx + 1600 * math.cos(a1), cy + 1600 * math.sin(a1))], fill=ray_col + (40,))
    img.alpha_composite(rays.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, S.ROOM_T], fill=(18, 8, 12))
    d.rectangle([0, S.FLOOR_B, W, H], fill=(18, 8, 12))
    r = random.Random(seed)
    for k in range(10):
        x = r.choice([r.uniform(70, 200), r.uniform(880, 1010)]); y = r.uniform(560, 1350)
        S.paste_center(img, DD.robot_face(96), x, y, angle=r.uniform(-0.5, 0.5))
    return img


def phone_robots(img, x, y, sc=1.25, angle=-0.06):
    ph = DD.phone_feed(0.3, lambda i: 1.0 if i != 3 else 0.0, 48291)
    S.glow_fast(img, x, y, 520, (120, 170, 255), 0.7)
    glow_paste(img, ph, x, y, scale=sc, angle=angle, times=1)


def title13(img, y=330):
    S.paste_center(img, S.fancy_text('¿ESTÁ MUERTO', 128, top=(255, 130, 130), bot=(200, 30, 50), outline=(60, 5, 10)), 540, y, angle=-0.03)
    S.paste_center(img, S.fancy_text('EL INTERNET?', 128, top=(170, 230, 255), bot=(40, 120, 230), outline=(8, 24, 70)), 540, y + 150, angle=-0.03)


def stamp13(img, x=880, y=760):
    S.paste_center(img, S.fancy_text('CAP. 13', 64, top=(150, 255, 210), bot=(30, 170, 120), outline=(5, 50, 30)), x, y, angle=-0.12)


def v_a():
    img = base13()
    phone_robots(img, 600, 1000)
    title13(img)
    stamp13(img, 870, 640)
    character(img, 'sorpresa', x=330)
    return img


def v_b():
    img = base13(ray_col=(120, 200, 255), seed=7)
    phone_robots(img, 560, 960, sc=1.15, angle=0.05)
    title13(img, 300)
    S.paste_center(img, D.label('¿HUMANO O BOT?', 58, fill=(255, 230, 120)), 540, 580)
    character(img, 'asustado', x=760)
    stamp13(img, 220, 660)
    return img


if __name__ == '__main__':
    out = {}
    for k, fn in (('A', v_a), ('B', v_b)):
        im = fn().convert('RGB')
        im.save(f'out/cap13_portada_{k}.jpg', quality=92)
        out[k] = im
    sheet = Image.new('RGB', (W, H // 2), (0, 0, 0))
    for i, k in enumerate(out):
        sheet.paste(out[k].resize((W // 2, H // 2)), (i * W // 2, 0))
    sheet.save('out/portadas_comparacion.jpg', quality=90)
