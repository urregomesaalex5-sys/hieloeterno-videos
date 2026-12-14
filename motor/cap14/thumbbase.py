# Base común de las portadas verticales (caps. 14 a 16): laboratorio oscurecido con rayos, personaje abajo y sello.
import math
import random
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import scene as S
import lab as LB
import char3d as C

W, H = 1080, 1920
os.makedirs('out', exist_ok=True)


def base(ray_col, dark=0.55, seed=4, deco=None, n_deco=10):
    img = LB.layers()['full'].copy()
    img = Image.fromarray((np.array(img.convert('RGB'), np.float32) * dark).astype(np.uint8)).convert('RGBA')
    rays = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rays)
    cx, cy = 540, 980
    for k in range(16):
        a0 = k * 2 * math.pi / 16; a1 = a0 + 0.12
        d.polygon([(cx, cy), (cx + 1600 * math.cos(a0), cy + 1600 * math.sin(a0)), (cx + 1600 * math.cos(a1), cy + 1600 * math.sin(a1))], fill=ray_col + (40,))
    img.alpha_composite(rays.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, S.ROOM_T], fill=(14, 10, 16))
    d.rectangle([0, S.FLOOR_B, W, H], fill=(14, 10, 16))
    if deco:
        r = random.Random(seed)
        for k in range(n_deco):
            x = r.choice([r.uniform(70, 200), r.uniform(880, 1010)]); y = r.uniform(600, 1350)
            S.paste_center(img, deco(k), x, y, angle=r.uniform(-0.5, 0.5))
    return img


def glow_paste(img, lay, x, y, scale=1.0, angle=0.0, col_blur=18, times=1):
    g = lay.filter(ImageFilter.GaussianBlur(col_blur))
    for _ in range(times):
        S.paste_center(img, g, x, y, scale=scale, angle=angle)
    S.paste_center(img, lay, x, y, scale=scale, angle=angle)


def character(img, expr='sorpresa', x=330, pose=None):
    ch = C.Character()
    p = pose or C.Pose(expr=expr, rarm=(2.4, 0, 0.5), relbow=0.6, larm=(0.4, 0, 0.5), lelbow=0.9, head=(0.1, -0.2, 0.08))
    p.expr = expr
    ch.render(img, p, dict(scale=32, ox=x, oy=H + 420, view_yaw=0.25), light=1.0, t=0.2)
    S.glow_fast(img, x, H + 420 - 28 * 32, 260, (255, 150, 60), 0.25)


def title(img, l1, l2, c1, c2, y=330, s1=120, s2=128):
    S.paste_center(img, S.fancy_text(l1, s1, top=c1[0], bot=c1[1], outline=c1[2]), 540, y, angle=-0.03)
    S.paste_center(img, S.fancy_text(l2, s2, top=c2[0], bot=c2[1], outline=c2[2]), 540, y + 150, angle=-0.03)


def stamp(img, n, x=880, y=760):
    S.paste_center(img, S.fancy_text(f'CAP. {n}', 64, top=(150, 255, 210), bot=(30, 170, 120), outline=(5, 50, 30)), x, y, angle=-0.12)


def save(cap, fns):
    out = {}
    for k, fn in fns:
        im = fn().convert('RGB')
        im.save(f'out/cap{cap}_portada_{k}.jpg', quality=92)
        out[k] = im
    sheet = Image.new('RGB', (W, H // 2), (0, 0, 0))
    for i, k in enumerate(out):
        sheet.paste(out[k].resize((W // 2, H // 2)), (i * W // 2, 0))
    sheet.save('out/portadas_comparacion.jpg', quality=90)
