# -*- coding: utf-8 -*-
"""从白底产品图里抠出一台中联收获 4YZ-4B1 玉米收获机（用于作品集展示图）"""
import os, sys
from collections import deque
from PIL import Image, ImageFilter
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')

SRC = r'F:\Claude\Design\zzzlsh_scrape\assets\products\yumishouhuoji\1387_g1.jpg'
OUT = r'F:\Claude\Design\zzzlsh_card\product'
os.makedirs(OUT, exist_ok=True)

im = Image.open(SRC).convert('RGB')
a = np.array(im).astype(np.int16)
h, w, _ = a.shape
mn = a.min(axis=2)
# 背景：接近纯白（整图 bg=255；机器的白色割台齿尖约 217-237，能分开）
cand = mn >= 245

vis = np.zeros((h, w), bool)
dq = deque()
for x in range(w):
    for y in (0, h - 1):
        if cand[y, x] and not vis[y, x]:
            vis[y, x] = True; dq.append((y, x))
for y in range(h):
    for x in (0, w - 1):
        if cand[y, x] and not vis[y, x]:
            vis[y, x] = True; dq.append((y, x))

while dq:
    y, x = dq.pop()
    if y > 0 and cand[y - 1, x] and not vis[y - 1, x]:
        vis[y - 1, x] = True; dq.append((y - 1, x))
    if y < h - 1 and cand[y + 1, x] and not vis[y + 1, x]:
        vis[y + 1, x] = True; dq.append((y + 1, x))
    if x > 0 and cand[y, x - 1] and not vis[y, x - 1]:
        vis[y, x - 1] = True; dq.append((y, x - 1))
    if x < w - 1 and cand[y, x + 1] and not vis[y, x + 1]:
        vis[y, x + 1] = True; dq.append((y, x + 1))

alpha = np.where(vis, 0, 255).astype(np.uint8)
am = Image.fromarray(alpha, 'L')
# 轻微收边，去掉 JPEG 白边；再羽化
am = am.filter(ImageFilter.MinFilter(3))
am = am.filter(ImageFilter.GaussianBlur(0.7))

rgba = im.convert('RGBA')
rgba.putalpha(am)
bbox = am.point(lambda v: 255 if v > 8 else 0).getbbox()
print('bbox', bbox)
pad = 6
x0, y0, x1, y1 = max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(w, bbox[2] + pad), min(h, bbox[3] + pad)
out = rgba.crop((x0, y0, x1, y1))
p = os.path.join(OUT, 'harvester_4YZ-4B1.png')
out.save(p)
print('saved', p, out.size)

# 预览：深色底
bg = Image.new('RGBA', out.size, (18, 18, 22, 255))
bg.alpha_composite(out)
bg.convert('RGB').save(os.path.join(OUT, '_pv_dark.jpg'), quality=88)
bg2 = Image.new('RGBA', out.size, (245, 245, 245, 255))
bg2.alpha_composite(out)
bg2.convert('RGB').save(os.path.join(OUT, '_pv_light.jpg'), quality=88)
print('preview saved')
