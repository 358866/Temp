# -*- coding: utf-8 -*-
"""把 67 款产品主图拼成一张总览图，方便后续挑款做设计"""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'F:\Claude\Design\zzzlsh_scrape'
OUT = os.path.join(ROOT, '郑州中联收获_产品总览图.png')
FONT = r'C:\Windows\Fonts\NotoSansSC-VF.ttf'

products = json.load(open(os.path.join(ROOT, 'products.json'), encoding='utf-8'))

COLS = 8
CW, CH = 240, 236
IMG_H = 156
GAP = 12
MARGIN = 28
BAR_H = 46
HEAD_H = 92

f_title = ImageFont.truetype(FONT, 34)
f_sub = ImageFont.truetype(FONT, 17)
f_bar = ImageFont.truetype(FONT, 22)
f_name = ImageFont.truetype(FONT, 15)
f_model = ImageFont.truetype(FONT, 16)
try:
    f_title.set_variation_by_name(b'Bold')
    f_bar.set_variation_by_name(b'Bold')
    f_model.set_variation_by_name(b'Bold')
except Exception:
    pass

cats = []
for p in products:
    if not cats or cats[-1][0] != p['category']:
        cats.append([p['category'], []])
    cats[-1][1].append(p)

W = MARGIN * 2 + COLS * CW + (COLS - 1) * GAP

# 先算高度
H = HEAD_H + MARGIN
for c, ps in cats:
    rows = (len(ps) + COLS - 1) // COLS
    H += BAR_H + rows * (CH + GAP) + 10
H += 30

img = Image.new('RGB', (W, H), (250, 250, 250))
d = ImageDraw.Draw(img)

# 顶部
d.rectangle([0, 0, W, HEAD_H], fill=(255, 24, 0))
d.text((MARGIN, 16), '郑州中联收获机械有限公司 · 产品总览', font=f_title, fill=(255, 255, 255))
d.text((MARGIN, 60), '官网 zzzlsh.com 共 %d 款（按栏目分组）· 图片为官网详情页主图 · 2026-12-18 整理' % len(products),
       font=f_sub, fill=(255, 225, 215))

y = HEAD_H + MARGIN - 10
for c, ps in cats:
    # 栏目条
    d.rectangle([MARGIN, y, W - MARGIN, y + BAR_H - 8], fill=(249, 130, 2))
    d.text((MARGIN + 14, y + 7), '%s  ·  %d 款' % (c, len(ps)), font=f_bar, fill=(255, 255, 255))
    y += BAR_H
    for i, p in enumerate(ps):
        r, col = divmod(i, COLS)
        x = MARGIN + col * (CW + GAP)
        cy = y + r * (CH + GAP)
        # 卡片底
        d.rectangle([x, cy, x + CW, cy + CH], fill=(255, 255, 255), outline=(225, 225, 225))
        # 图片
        fp = None
        for g in p.get('gallery_local', []):
            g2 = os.path.join(ROOT, g)
            if os.path.exists(g2):
                fp = g2
                break
        if fp:
            try:
                im = Image.open(fp).convert('RGB')
                im.thumbnail((CW - 6, IMG_H - 6))
                ox = x + (CW - im.width) // 2
                oy = cy + 3 + (IMG_H - 6 - im.height) // 2
                img.paste(im, (ox, oy))
            except Exception:
                pass
        # 文字
        label = '#%d %s' % (p['id'], p['model'] or '')
        d.text((x + 8, cy + IMG_H + 6), label, font=f_model, fill=(200, 20, 0))
        nm = p['name'].replace('中联收获', '').replace('“中联收获”', '').strip()
        while f_name.getlength(nm) > CW - 16 and len(nm) > 4:
            nm = nm[:-1]
        d.text((x + 8, cy + IMG_H + 30), nm, font=f_name, fill=(60, 60, 60))
    rows = (len(ps) + COLS - 1) // COLS
    y += rows * (CH + GAP) + 10

img.save(OUT)
print('saved', OUT, img.size, '%.1f MB' % (os.path.getsize(OUT) / 1e6))
