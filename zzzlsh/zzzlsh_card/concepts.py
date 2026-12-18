# -*- coding: utf-8 -*-
"""郑州中联收获机械 · 销售名片：三个方案的概念图（正反面 300dpi）+ 展示板"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardlib import (P, W, H, M, I, font, track_w, track, vtrack, vgrad, dgrad, glow, grain,
                     load_rgba, place, tint, text_mask, fill_mask, soft_shadow, qr_placeholder, save_card)

ROOT = r'F:\Claude\Design\zzzlsh_card'
BRAND = os.path.join(ROOT, 'brand')
OUT = os.path.join(ROOT, 'concepts')
BG = os.path.join(ROOT, 'bg')

# ---------------- 文案（占位可改） ----------------
NAME = '李 明'
TITLE = '销售经理'
TITLE_EN = 'SALES MANAGER'
MOBILE = '138 0000 0000'
TEL = '400-677-5699'
MAIL = 'sales@zzzlsh.com'
WEB = 'www.zzzlsh.com'
ADDR = '河南省荥阳市豫龙镇310国道北侧'
COMP = '郑州中联收获机械有限公司'
COMP_EN = 'ZHONGLIAN HARVEST'
SLOGAN = '为农业服务  为用户创造价值'

GOLD = (201, 164, 92)
GOLD_L = (231, 207, 150)
GOLD_D = (150, 128, 90)
INK = (27, 25, 22)
GRAY = (131, 124, 111)
RED = (216, 35, 26)
RULE = (217, 210, 194)
PAPER = (250, 247, 241)
WHITE = (245, 244, 240)
GRAPH = (21, 23, 26)


def logo(kind):
    im = load_rgba(os.path.join(BRAND, 'logo_%s.png' % kind))
    return im.crop((22, 31, 492, 175))


def rotated(im, deg):
    return im.rotate(deg, resample=Image.BICUBIC, expand=True)


def put_center(base, im, cx_mm, cy_mm):
    base.alpha_composite(im, (int(M(cx_mm) - im.width / 2), int(M(cy_mm) - im.height / 2)))


# =====================================================================
#  方案 A —— 墨金 · 烫金
# =====================================================================
def a_base():
    base = dgrad(W, H, (25, 26, 30), (7, 7, 9), 55).convert('RGBA')
    glow(base, (M(14), M(4)), M(46), GOLD, alpha=30, blur=M(24))
    base = grain(base, 2.0, seed=11)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle([M(3.0), M(3.0), W - M(3.0), H - M(3.0)], outline=(GOLD[0], GOLD[1], GOLD[2], 105), width=max(1, I(0.20)))
    od.rectangle([M(4.1), M(4.1), W - M(4.1), H - M(4.1)], outline=(GOLD[0], GOLD[1], GOLD[2], 48), width=max(1, I(0.11)))
    base.alpha_composite(ov)
    return base


def a_front():
    base = a_base()
    d = ImageDraw.Draw(base)
    # Z 暗纹
    z = load_rgba(os.path.join(BRAND, 'z_shape_white_sq.png'))
    z = tint(z, GOLD, alpha=17)
    place(base, z, 49.5, 13.0, h_mm=33.0)
    d = ImageDraw.Draw(base)
    # logo
    place(base, logo('gold'), 7.2, 5.4, w_mm=26.5)
    d = ImageDraw.Draw(base)
    # 右上 EST. 1995
    track(d, M(81.6), M(8.9), 'EST. 1995', font('latin', 5.4), GOLD, M(0.42), 'rs')
    # 左下：标语
    track(d, M(8.3), M(34.6), SLOGAN, font('serif', 11.2, 'Medium'), GOLD_L, M(0.30))
    d.line([M(8.3), M(38.3), M(20.3), M(38.3)], fill=GOLD, width=max(1, I(0.15)))
    track(d, M(8.3), M(42.7), COMP, font('sans', 6.3, 'Regular'), GOLD, M(0.34))
    track(d, M(8.3), M(46.7), 'ZHONGLIAN HARVEST · ' + WEB.upper(), font('latin', 5.0), GOLD_D, M(0.42))
    return base


def a_back():
    base = a_base()
    d = ImageDraw.Draw(base)
    place(base, logo('gold'), 7.2, 5.5, w_mm=15.5)
    d = ImageDraw.Draw(base)
    track(d, M(81.6), M(8.9), WEB, font('latin', 5.2), GOLD_D, M(0.30), 'rs')

    # 姓名
    f_name = font('serif', 22, 'Bold')
    xe = track(d, M(8.4), M(21.6), NAME, f_name, (244, 239, 226), M(0.50))
    # 职务
    track(d, xe + M(2.8), M(19.1), TITLE, font('sans', 7.2, 'Medium'), GOLD_L, M(0.24))
    track(d, xe + M(2.8), M(22.3), TITLE_EN, font('latin', 5.0), GOLD_D, M(0.40))
    # 分隔线
    d.line([M(8.4), M(25.3), M(44.5), M(25.3)], fill=(GOLD[0], GOLD[1], GOLD[2], 150), width=max(1, I(0.13)))

    rows = [('手机', MOBILE, 'latin', 9.2), ('电话', TEL, 'latin', 9.2), ('邮箱', MAIL, 'latin', 7.6),
            ('网址', WEB, 'latin', 7.6), ('地址', ADDR, 'sans', 6.4)]
    ys = [29.7, 34.0, 38.4, 42.6, 46.9]
    for (lab, val, k, pt), y in zip(rows, ys):
        track(d, M(8.4), M(y), lab, font('sans', 5.4, 'Light'), (172, 146, 96), M(0.26))
        if k == 'latin':
            track(d, M(19.6), M(y), val, font('latin', pt), (236, 230, 216), M(0.06))
        else:
            track(d, M(19.6), M(y + 0.15), val, font('sans', pt, 'Regular'), (226, 219, 205), M(0.10))

    # 二维码位
    q = qr_placeholder(I(17.5), GOLD_L, line_alpha=165)
    base.alpha_composite(q, (I(64.3), I(26.4)))
    d = ImageDraw.Draw(base)
    track(d, M(73.05), M(47.4), '扫码加微信', font('sans', 5.2, 'Light'), (172, 146, 96), M(0.22), 'ms')
    return base


# =====================================================================
#  方案 B —— 素白 · 朱印
# =====================================================================
def b_base():
    base = vgrad(W, H, (252, 250, 245), (247, 243, 235)).convert('RGBA')
    base = grain(base, 1.6, seed=21)
    d = ImageDraw.Draw(base)
    d.rectangle([0, 0, I(2.9), H], fill=RED)
    return base


def b_front():
    base = b_base()
    d = ImageDraw.Draw(base)
    # 朱印（红色方块 + 白 Z）
    sx, sy, ss = 70.4, 8.8, 12.2
    d.rounded_rectangle([M(sx), M(sy), M(sx + ss), M(sy + ss)], radius=M(0.45), fill=RED)
    z = load_rgba(os.path.join(BRAND, 'z_shape_white_sq.png'))
    zw = I(8.6 * 147 / 144)
    z2 = z.resize((zw, I(8.6)), Image.LANCZOS)
    base.alpha_composite(z2, (I(sx + ss / 2) - zw // 2, I(sy + ss / 2) - I(4.3)))
    d = ImageDraw.Draw(base)

    # 主标题
    track(d, M(12.9), M(26.8), '中联收获', font('serif', 25.5, 'Black'), INK, M(1.25))
    track(d, M(13.3), M(32.6), COMP_EN, font('latin', 6.8), GRAY, M(0.82))
    d.line([M(12.9), M(35.7), M(38.0), M(35.7)], fill=INK, width=max(1, I(0.13)))
    track(d, M(12.9), M(39.7), COMP, font('sans', 6.4, 'Regular'), (60, 55, 48), M(0.34))
    track(d, M(12.9), M(43.8), '始于 1995  ·  收获机械制造专家', font('sans', 5.6, 'Light'), GRAY, M(0.22))
    track(d, M(12.9), M(49.0), WEB.upper(), font('latin', 5.2), GRAY, M(0.42))

    # 右侧竖排
    vtrack(d, M(82.2), M(29.3), '收获机械制造专家', font('serif', 6.4, 'Regular'), (152, 143, 126), M(2.62))
    return base


def b_back():
    base = b_base()
    d = ImageDraw.Draw(base)
    # 右上官方 logo
    place(base, logo('color'), 64.0, 7.4, w_mm=18.0)
    d = ImageDraw.Draw(base)

    # 姓名
    xe = track(d, M(13.0), M(21.8), NAME, font('serif', 21, 'Black'), INK, M(0.50))
    # 职务
    d.rectangle([M(13.0), M(24.6), M(13.0) + M(1.25), M(24.6) + M(1.25)], fill=RED)
    x2 = track(d, M(16.4), M(26.2), TITLE, font('sans', 6.8, 'Medium'), RED, M(0.26))
    track(d, x2 + M(2.2), M(26.2), TITLE_EN, font('latin', 5.0), GRAY, M(0.40))
    d.line([M(13.0), M(29.6), M(81.8), M(29.6)], fill=RULE, width=max(1, I(0.13)))

    rows = [('手机', MOBILE, 'latin', 8.8), ('电话', TEL, 'latin', 8.8), ('邮箱', MAIL, 'latin', 7.4),
            ('网址', WEB, 'latin', 7.4), ('地址', ADDR, 'sans', 6.3)]
    ys = [33.9, 37.45, 41.0, 44.55, 48.1]
    for (lab, val, k, pt), y in zip(rows, ys):
        track(d, M(13.0), M(y), lab, font('sans', 5.0, 'Medium'), RED, M(0.2))
        if k == 'latin':
            track(d, M(24.0), M(y), val, font('latin', pt), INK, M(0.05))
        else:
            track(d, M(24.0), M(y + 0.15), val, font('sans', pt, 'Regular'), INK, M(0.10))

    q = qr_placeholder(I(15.6), INK, line_alpha=150)
    base.alpha_composite(q, (I(66.2), I(31.4)))
    d = ImageDraw.Draw(base)
    track(d, M(74.0), M(50.4), '扫码加微信', font('sans', 5.2, 'Light'), GRAY, M(0.22), 'ms')
    return base


# =====================================================================
#  方案 C —— 赤 · 玄铁
# =====================================================================
def c_front():
    base = dgrad(W, H, (255, 60, 32), (208, 15, 0), 32).convert('RGBA')
    glow(base, (M(16), M(4)), M(40), (255, 255, 255), alpha=30, blur=M(22))
    base = grain(base, 2.0, seed=31)
    # 旋转的大 Z 暗纹
    z = load_rgba(os.path.join(BRAND, 'z_shape_white_sq.png'))
    z = tint(z, (255, 255, 255), alpha=30)
    z = z.resize((I(36), I(35.3)), Image.LANCZOS)
    zr = rotated(z, 13)
    put_center(base, zr, 70.5, 27.5)
    d = ImageDraw.Draw(base)

    place(base, logo('white'), 7.8, 6.6, w_mm=33.0)
    d = ImageDraw.Draw(base)

    track(d, M(7.8), M(34.2), SLOGAN, font('serif', 12.4, 'Black'), (255, 255, 255), M(0.36))
    track(d, M(7.9), M(39.5), 'SINCE 1995  ｜  国家高新技术企业  ｜  服务热线  ' + TEL, font('sans', 5.5, 'Medium'),
          (255, 240, 236), M(0.18))
    track(d, M(7.8), M(47.4), WEB, font('latin', 5.5), (255, 244, 240), M(0.32))
    track(d, M(82.2), M(47.4), COMP_EN, font('latin', 5.5), (255, 235, 228), M(0.50), 'rs')
    return base


def c_back():
    base = vgrad(W, H, (23, 25, 29), (16, 18, 21)).convert('RGBA')
    glow(base, (M(96), M(26)), M(36), (255, 46, 22), alpha=34, blur=M(20))
    base = grain(base, 2.2, seed=41)
    # 红色竖带
    band = dgrad(I(10.2), H, (255, 46, 22), (214, 14, 0), 60).convert('RGBA')
    base.alpha_composite(band, (0, 0))
    d = ImageDraw.Draw(base)

    # 竖带顶部小 Z
    zw = load_rgba(os.path.join(BRAND, 'mark_white.png'))
    zw = tint(zw, (255, 255, 255), alpha=235)
    place(base, zw, 3.0, 5.4, h_mm=4.2)
    d = ImageDraw.Draw(base)
    # 竖排职务
    vtrack(d, M(5.1), M(13.2), TITLE, font('sans', 9.4, 'Bold'), (255, 255, 255), M(4.55))
    # 竖排英文
    yy = 32.8
    for ch in 'SALES MANAGER':
        if ch == ' ':
            continue
        d.text((M(5.1), M(yy)), ch, font=font('latinsB', 4.6), fill=(255, 232, 226), anchor='mt')
        yy += 1.55

    # 右上小 Z
    place(base, tint(load_rgba(os.path.join(BRAND, 'mark_white.png')), (245, 244, 240), alpha=235), 79.2, 6.8, h_mm=6.4)
    d = ImageDraw.Draw(base)

    # 姓名
    xe = track(d, M(15.6), M(21.8), NAME, font('sans', 21, 'Bold'), (246, 245, 241), M(0.42))
    # 红色短线
    d.line([M(15.6), M(25.5), M(42.0), M(25.5)], fill=(255, 46, 22), width=max(1, I(0.30)))

    rows = [('手机', MOBILE, 'latin', 9.0), ('电话', TEL, 'latin', 9.0), ('邮箱', MAIL, 'latin', 7.5),
            ('网址', WEB, 'latin', 7.5), ('地址', ADDR, 'sans', 6.3)]
    ys = [30.4, 34.7, 39.0, 43.3, 47.6]
    for (lab, val, k, pt), y in zip(rows, ys):
        track(d, M(15.6), M(y), lab, font('sans', 5.4, 'Light'), (140, 146, 155), M(0.24))
        if k == 'latin':
            track(d, M(25.6), M(y), val, font('latin', pt), (240, 239, 234), M(0.05))
        else:
            track(d, M(25.6), M(y + 0.15), val, font('sans', pt, 'Regular'), (228, 227, 222), M(0.08))

    q = qr_placeholder(I(16.0), (236, 235, 230), line_alpha=140)
    base.alpha_composite(q, (I(65.8), I(29.6)))
    d = ImageDraw.Draw(base)
    track(d, M(73.8), M(48.7), '扫码加微信', font('sans', 5.2, 'Light'), (140, 146, 155), M(0.22), 'ms')
    track(d, M(15.6), M(51.4), 'ZHONGLIAN HARVEST  ·  SINCE 1995', font('latins', 4.6), (112, 118, 127), M(0.30))
    return base


# =====================================================================
#  展示板
# =====================================================================
BOARD_W, BOARD_H = 2400, 1560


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


def make_board(tag, bg_file, front_png, back_png, title, notes, dark=True, title_color=None, sub_color=None, note_color=None):
    bg = Image.open(os.path.join(BG, bg_file)).convert('RGB').resize((BOARD_W, BOARD_H), Image.LANCZOS)
    canvas = bg.convert('RGBA')
    # 压暗/提亮以保证文字可读
    if dark:
        ov = Image.new('RGBA', (BOARD_W, BOARD_H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rectangle([0, 0, BOARD_W, 250], fill=(0, 0, 0, 70))
        od.rectangle([0, BOARD_H - 480, BOARD_W, BOARD_H], fill=(0, 0, 0, 95))
        canvas.alpha_composite(ov)
    else:
        ov = Image.new('RGBA', (BOARD_W, BOARD_H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rectangle([0, 0, BOARD_W, 250], fill=(255, 252, 246, 90))
        od.rectangle([0, BOARD_H - 480, BOARD_W, BOARD_H], fill=(255, 252, 246, 150))
        canvas.alpha_composite(ov)

    d = ImageDraw.Draw(canvas)
    tc = title_color or ((245, 243, 238) if dark else (24, 22, 19))
    sc = sub_color or ((205, 198, 184) if dark else (98, 92, 82))
    nc = note_color or ((220, 214, 202) if dark else (54, 50, 44))
    nc2 = (160, 155, 146) if dark else (128, 122, 110)

    f_title = bfont(r'C:\Windows\Fonts\NotoSerifSC-VF.ttf', 68, 'Bold')
    f_sub = bfont(r'C:\Windows\Fonts\NotoSansSC-VF.ttf', 30, 'Regular')
    f_tag = bfont(r'C:\Windows\Fonts\NotoSansSC-VF.ttf', 28, 'Medium')

    btrack(d, 110, 118, title, f_title, tc, 6)
    btrack(d, 112, 168, '商务名片 · 90 × 54 mm · 双面 · 300 dpi · 出血 3 mm', f_sub, sc, 1.5)
    btrack(d, BOARD_W - 110, 100, tag, f_tag, sc, 4, 'rs')

    # 卡片 + 阴影
    cw, ch = 1063, 638
    gap = 72
    x0 = (BOARD_W - (cw * 2 + gap)) // 2
    y0 = 268
    for i, fp in enumerate([front_png, back_png]):
        cx = x0 + i * (cw + gap)
        sh = soft_shadow((BOARD_W, BOARD_H), (cx, y0, cx + cw, y0 + ch), radius_mm=0, blur_mm=16, offset_mm=(0, 10),
                         opacity=150 if dark else 80)
        canvas.alpha_composite(sh)
        card = Image.open(fp).convert('RGBA')
        canvas.alpha_composite(card, (cx, y0))
    d = ImageDraw.Draw(canvas)
    f_lab = bfont(r'C:\Windows\Fonts\NotoSansSC-VF.ttf', 24, 'Regular')
    btrack(d, x0 + 2, y0 + ch + 40, '正面 FRONT', f_lab, sc, 3)
    btrack(d, x0 + cw + gap + 2, y0 + ch + 40, '背面 BACK', f_lab, sc, 3)
    btrack(d, x0 + cw * 2 + gap - 2, y0 + ch + 40, '郑州中联收获机械有限公司 · 名片设计方案', f_lab, nc2, 1.5, 'rs')

    # 底部说明三栏
    ny = 1030
    col_w = 700
    f_h = bfont(r'C:\Windows\Fonts\NotoSansSC-VF.ttf', 30, 'Bold')
    f_b = bfont(r'C:\Windows\Fonts\NotoSansSC-VF.ttf', 25, 'Regular')
    for i, (h, lines) in enumerate(notes):
        x = 110 + i * (col_w + 50)
        d.line([x, ny - 14, x + 36, ny - 14], fill=(nc[0], nc[1], nc[2], 200), width=3)
        btrack(d, x, ny + 30, h, f_h, nc, 2)
        yy = ny + 84
        for ln in lines:
            btrack(d, x, yy, ln, f_b, nc2, 0.6)
            yy += 40

    out = canvas.convert('RGB')
    p = os.path.join(OUT, 'board_%s.png' % tag)
    out.save(p, optimize=True)
    print('saved', p, out.size)
    return p


def main():
    os.makedirs(OUT, exist_ok=True)
    cards = {}
    for name, fn in [('A_front', a_front), ('A_back', a_back), ('B_front', b_front), ('B_back', b_back),
                     ('C_front', c_front), ('C_back', c_back)]:
        img = fn()
        p = os.path.join(OUT, name + '.png')
        save_card(img, p)
        cards[name] = p
        print('saved', p)

    make_board('A', 'a_bg.png', cards['A_front'], cards['A_back'], '方案 A ｜ 墨金 · 烫金', notes=[
        ('设计要点', ['哑黑底 + 双细金线框，克制而贵气',
                    '金色版 logo 与右侧 Z 形暗纹呼应',
                    '宋体标语 + 衬线数字，突出商务质感',
                    '正面只留品牌，信息集中在背面']),
        ('工艺建议', ['400g 黑卡纸，双面覆哑膜',
                    'logo · 姓名 · 线条 烫香槟金',
                    'Z 暗纹 局部压凹 / 击凸',
                    '圆角 3 mm，可选黑边']),
        ('配色 / 字体', ['墨黑 #0C0D0F ｜ 香槟金 #C9A45C',
                       '暖金 #E6D2A7 ｜ 灰金 #96805A',
                       '思源宋体（标题）', '思源黑体（信息）']),
    ], dark=True)

    make_board('B', 'b_bg.png', cards['B_front'], cards['B_back'], '方案 B ｜ 素白 · 朱印', notes=[
        ('设计要点', ['暖白棉纸底 + 朱红竖条与 Z 方印',
                    '特大字距宋体主标题，用留白代替装饰',
                    '朱红只做点缀：印章、竖条、标签',
                    '右侧竖排小字，东方文人气质']),
        ('工艺建议', ['450g 棉纸 / 特种纸，微毛边',
                    '专红印刷 + 压凹 Z 印',
                    '标题文字可做凸印', '可选 3 mm 圆角']),
        ('配色 / 字体', ['棉纸白 #FAF7F1 ｜ 朱红 #D8231A',
                       '墨黑 #1B1916 ｜ 灰 #837C6F',
                       '思源宋体 Black（标题）', '思源黑体（信息）']),
    ], dark=False)

    make_board('C', 'c_bg.png', cards['C_front'], cards['C_back'], '方案 C ｜ 赤 · 玄铁', notes=[
        ('设计要点', ['正面品牌红渐变满版 + 白色标志，冲击力强',
                    '背面玄铁灰 + 红色竖带，机械工业感',
                    '粗黑体 + 衬线数字，力量与秩序',
                    'Z 暗纹旋转，制造速度感']),
        ('工艺建议', ['350g 哑粉纸，双面覆触感膜',
                    '专色红 + 正面文字烫白/丝印白',
                    '背面红带可做局部 UV', '可选圆角 2 mm']),
        ('配色 / 字体', ['中联红 #FF2A12 ｜ 玄铁灰 #15171A',
                       '纯白 #F5F4F0 ｜ 灰蓝 #8C9199',
                       '思源黑体 Bold（标题）', '思源宋体（数字）']),
    ], dark=True)

    # 三方案缩略总览
    boards = [os.path.join(OUT, 'board_%s.png' % x) for x in ('A', 'B', 'C')]
    thumbs = [Image.open(b).resize((760, 494), Image.LANCZOS) for b in boards]
    sheet = Image.new('RGB', (760, 494 * 3 + 20), (30, 30, 30))
    for i, t in enumerate(thumbs):
        sheet.paste(t, (0, i * (494 + 10)))
    sheet.save(os.path.join(OUT, 'overview_ABC.jpg'), quality=88)
    print('overview saved')


if __name__ == '__main__':
    main()
