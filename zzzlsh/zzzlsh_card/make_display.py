# -*- coding: utf-8 -*-
"""作品集展示图：正反面定稿（正面已含 4YZ-4B1 农机）放在皮革背景上
   - 中联收获名片_墨金_展示图.png            干净的卡片展示版
   - 中联收获名片_墨金_展示图_农机场景版.png   右侧附一台大图的场景版
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cardlib import soft_shadow

ROOT = HERE
BG = os.path.join(ROOT, 'bg', 'a_bg.png')
FIN = os.path.join(ROOT, 'final')
HARV = os.path.join(ROOT, 'product', 'harvester_4YZ-4B1.png')
BW, BH = 2400, 1560

SERIF = r'C:\Windows\Fonts\NotoSerifSC-VF.ttf'
SANS = r'C:\Windows\Fonts\NotoSansSC-VF.ttf'
WH = (244, 241, 234)
G2 = (168, 157, 138)
G3 = (150, 143, 130)


def bfont(path, px, weight=None):
    f = ImageFont.truetype(path, px)
    if weight:
        f.set_variation_by_name(weight)
    return f


def btrack(d, x, y, s, fnt, fill, tr=0.0, anchor='ls'):
    w = sum(fnt.getlength(c) for c in s) + tr * max(0, len(s) - 1)
    if anchor[0] == 'm':
        x -= w / 2
    elif anchor[0] == 'r':
        x -= w
    for c in s:
        d.text((x, y), c, font=fnt, fill=fill, anchor='ls')
        x += fnt.getlength(c) + tr
    return x


def add_glow(canvas, cx, cy, r, color, alpha=40):
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(color[0], color[1], color[2], alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.45))
    canvas.alpha_composite(layer)


def build(with_machine, out_name):
    bg = Image.open(BG).convert('RGB').resize((BW, BH), Image.LANCZOS)
    canvas = bg.convert('RGBA')

    ov = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle([0, 0, BW, 230], fill=(0, 0, 0, 118))
    od.rectangle([0, BH - 470, BW, BH], fill=(0, 0, 0, 105))
    canvas.alpha_composite(ov)

    # ---- 农机（可选：场景版） ----
    if with_machine:
        harv = Image.open(HARV).convert('RGBA')
        mw = 700
        mh = int(round(harv.height * mw / harv.width))
        harv = harv.resize((mw, mh), Image.LANCZOS)
        mx = BW - 96 - mw
        my = BH - 26 - mh
        add_glow(canvas, mx + mw // 2, my + int(mh * 0.6), 430, (255, 60, 24), alpha=26)
        alpha = harv.split()[3]
        mask = Image.new('L', (BW, BH), 0)
        mask.paste(alpha.point(lambda v: int(v * 0.62)), (mx + 10, my + 22))
        mask = mask.filter(ImageFilter.GaussianBlur(22))
        black = Image.new('RGBA', (BW, BH), (0, 0, 0, 255))
        black.putalpha(mask)
        canvas.alpha_composite(black)
        canvas.alpha_composite(harv, (mx, my))

    d = ImageDraw.Draw(canvas)

    # 标题
    btrack(d, 110, 118, '中联收获 · 销售名片', bfont(SERIF, 64, 'Bold'), WH, 5)
    btrack(d, 112, 168, '墨金 · 烫金 ｜ 90 × 54 mm ｜ 双面 300 dpi ｜ 分层 PSD 可改字', bfont(SANS, 28), (229, 220, 202), 1.5)
    btrack(d, BW - 110, 106, 'ZHONGLIAN HARVEST · BUSINESS CARD', bfont(SANS, 24, 'Medium'), G2, 4, 'rs')

    # 卡片
    cw, ch = 1063, 638
    gap = 68
    x0 = 110
    y0 = 232
    for i, fn in enumerate(['中联收获名片_墨金_正面.png', '中联收获名片_墨金_背面.png']):
        cx = x0 + i * (cw + gap)
        shd = soft_shadow((BW, BH), (cx, y0, cx + cw, y0 + ch), radius_mm=0, blur_mm=16, offset_mm=(0, 10), opacity=155)
        canvas.alpha_composite(shd)
        canvas.alpha_composite(Image.open(os.path.join(FIN, fn)).convert('RGBA'), (cx, y0))
    d = ImageDraw.Draw(canvas)

    btrack(d, x0 + 2, y0 + ch + 36, '正面 FRONT', bfont(SANS, 23), G2, 3)
    btrack(d, x0 + cw + gap + 2, y0 + ch + 36, '背面 BACK', bfont(SANS, 23), G2, 3)

    if with_machine:
        btrack(d, BW - 96, my - 26, '在售产品 · 中联收获 4YZ-4B1 玉米收获机', bfont(SANS, 24), (210, 200, 180), 1.2, 'rs')

    # ---- 左下：配色 + 字体 + 源文件 ----
    by = 1000
    btrack(d, 110, by, '配色', bfont(SANS, 25, 'Bold'), WH, 2)
    chips = [('#0C0D0F', '墨黑'), ('#C9A45C', '香槟金'), ('#E6D2A7', '暖金'), ('#96805A', '灰金')]
    cx = 110
    for hx, nm in chips:
        d.rectangle([cx, by + 24, cx + 76, by + 100], fill=hx)
        d.rectangle([cx, by + 24, cx + 76, by + 100], outline=(80, 76, 66), width=2)
        btrack(d, cx, by + 132, hx, bfont(SANS, 19), G2, 0.5)
        btrack(d, cx, by + 162, nm, bfont(SANS, 19), G3, 1)
        cx += 116

    btrack(d, 620, by, '字体', bfont(SANS, 25, 'Bold'), WH, 2)
    btrack(d, 620, by + 56, '思源宋体 Medium / Bold（标语 · 姓名）', bfont(SANS, 23), G2, 0.6)
    btrack(d, 620, by + 96, '思源黑体 Regular / Medium / Light（信息层级）', bfont(SANS, 23), G2, 0.6)
    btrack(d, 620, by + 136, 'Noto Serif（英文与数字 · 衬线）', bfont(SANS, 23), G2, 0.6)
    if with_machine:
        btrack(d, 620, by + 190, '源文件：中联收获名片_墨金_正面.psd / 背面.psd（文字层可直接改字）', bfont(SANS, 21), G3, 0.5)
    else:
        btrack(d, BW - 110, by, '源文件', bfont(SANS, 25, 'Bold'), WH, 2, 'rs')
        for i, ln in enumerate(['中联收获名片_墨金_正面.psd', '中联收获名片_墨金_背面.psd',
                                '文字层 19 个 · 可直接改字', '图形为嵌入智能对象 · 双击可换']):
            btrack(d, BW - 110, by + 56 + i * 42, ln, bfont(SANS, 23), G2, 0.6, 'rs')

    # 页脚
    btrack(d, 110, BH - 46, '作品集展示用 · 姓名与手机号为匿名占位（李 明 / 138 **** 5678）', bfont(SANS, 22), G3, 1)

    out = os.path.join(FIN, out_name)
    canvas.convert('RGB').save(out, optimize=True)
    print('saved', out, canvas.size)


def main():
    build(False, '中联收获名片_墨金_展示图.png')
    build(True, '中联收获名片_墨金_展示图_农机场景版.png')


if __name__ == '__main__':
    main()
