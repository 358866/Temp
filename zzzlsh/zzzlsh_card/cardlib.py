# -*- coding: utf-8 -*-
"""名片绘制公共工具：毫米坐标、字体、字距、渐变、发光、二维码占位等"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

P = 300 / 25.4 * 2.0        # 2× 超采样绘制：每毫米像素数（成品 300dpi）
CARD_W, CARD_H = 90.0, 54.0
W, H = int(round(CARD_W * P)), int(round(CARD_H * P))
PT_PX = 300 / 72.0 * 2.0     # 1pt 在 2× 画布上的像素

FONT_DIR = r'C:\Windows\Fonts'
F_SANS = os.path.join(FONT_DIR, 'NotoSansSC-VF.ttf')
F_SERIF = os.path.join(FONT_DIR, 'NotoSerifSC-VF.ttf')
F_LATIN = os.path.join(FONT_DIR, 'NotoSerif-Regular.ttf')
F_LATIN_B = os.path.join(FONT_DIR, 'NotoSerif-Bold.ttf')
F_LATINS = os.path.join(FONT_DIR, 'NotoSans-Regular.ttf')
F_LATINS_B = os.path.join(FONT_DIR, 'NotoSans-Bold.ttf')

_CACHE = {}


def M(v):
    """mm → px（浮点）"""
    return v * P


def I(v):
    return int(round(v * P))


def font(kind, pt, weight=None):
    """kind: sans/serif/latin/latinB/latins/latinsB；pt 为字号（点）"""
    key = (kind, pt, weight)
    if key in _CACHE:
        return _CACHE[key]
    px = max(1, int(round(pt * PT_PX)))
    if kind == 'sans':
        f = ImageFont.truetype(F_SANS, px)
        if weight:
            f.set_variation_by_name(weight)
    elif kind == 'serif':
        f = ImageFont.truetype(F_SERIF, px)
        if weight:
            f.set_variation_by_name(weight)
    elif kind == 'latin':
        f = ImageFont.truetype(F_LATIN, px)
    elif kind == 'latinB':
        f = ImageFont.truetype(F_LATIN_B, px)
    elif kind == 'latins':
        f = ImageFont.truetype(F_LATINS, px)
    elif kind == 'latinsB':
        f = ImageFont.truetype(F_LATINS_B, px)
    else:
        raise ValueError(kind)
    _CACHE[key] = f
    return f


def track_w(s, fnt, tr=0.0):
    if not s:
        return 0.0
    return sum(fnt.getlength(c) for c in s) + tr * (len(s) - 1)


def track(draw, x, y, s, fnt, fill, tr=0.0, anchor='ls'):
    """按字距绘制（基线坐标）。anchor 首字母 l/m/r 控制水平对齐。返回结束 x。"""
    w = track_w(s, fnt, tr)
    if anchor[0] == 'm':
        x -= w / 2
    elif anchor[0] == 'r':
        x -= w
    for c in s:
        draw.text((x, y), c, font=fnt, fill=fill, anchor='ls')
        x += fnt.getlength(c) + tr
    return x - tr


def vtrack(draw, xc, y_top, s, fnt, fill, step):
    """竖排：每个字以 xc 居中，从 y_top 起逐字下排。返回结束 y"""
    y = y_top
    for c in s:
        if c in '·• ':
            draw.text((xc, y), '·', font=fnt, fill=fill, anchor='mt')
            y += step * 0.6
            continue
        draw.text((xc, y), c, font=fnt, fill=fill, anchor='mt')
        y += step
    return y


def vgrad(w, h, c0, c1):
    """垂直线性渐变 RGB/RGBA 图"""
    t = np.linspace(0, 1, h)[:, None]
    arr = np.zeros((h, w, 3), np.uint8)
    for i in range(3):
        arr[..., i] = (c0[i] + (c1[i] - c0[i]) * t).astype(np.uint8)
    return Image.fromarray(arr, 'RGB')


def dgrad(w, h, c0, c1, angle=45):
    """斜向线性渐变"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.deg2rad(angle)
    t = (xx / w * np.cos(a) + yy / h * np.sin(a))
    t = (t - t.min()) / (t.max() - t.min())
    arr = np.zeros((h, w, 3), np.uint8)
    for i in range(3):
        arr[..., i] = (c0[i] + (c1[i] - c0[i]) * t).astype(np.uint8)
    return Image.fromarray(arr, 'RGB')


def glow(base, xy, r, color, alpha=60, blur=None):
    """在 RGBA 底图上叠加一团径向光晕"""
    layer = Image.new('RGBA', base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x, y = xy
    d.ellipse([x - r, y - r, x + r, y + r], fill=(color[0], color[1], color[2], alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.5 if blur is None else blur))
    base.alpha_composite(layer)


def grain(img, amount=2.5, seed=3):
    """细颗粒噪点（只作用于 RGB，保持 alpha）"""
    a = np.array(img).astype(np.float32)
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amount, (a.shape[0], a.shape[1], 1)).astype(np.float32)
    a[..., :3] = np.clip(a[..., :3] + n, 0, 255)
    return Image.fromarray(a.astype(np.uint8), img.mode)


def load_rgba(path):
    return Image.open(path).convert('RGBA')


def place(base, im, x_mm, y_mm, w_mm=None, h_mm=None, alpha=255):
    """把 RGBA 图按毫米位置贴到底图（可指定宽或高，等比缩放）"""
    if w_mm is None and h_mm is None:
        r = im
    else:
        ow, oh = im.size
        if w_mm is not None and h_mm is None:
            nw = max(1, I(w_mm)); nh = max(1, int(round(oh * nw / ow)))
        elif h_mm is not None and w_mm is None:
            nh = max(1, I(h_mm)); nw = max(1, int(round(ow * nh / oh)))
        else:
            nw, nh = max(1, I(w_mm)), max(1, I(h_mm))
        r = im.resize((nw, nh), Image.LANCZOS)
    if alpha < 255:
        r = tint(r, alpha=alpha)
    base.alpha_composite(r, (I(x_mm), I(y_mm)))
    return r.size


def tint(im, color=None, alpha=None):
    """给 RGBA 图整体换色/调透明度（保留原有 alpha 形状）"""
    r, g, b, a = im.split()
    if color is not None:
        r = Image.new('L', im.size, color[0])
        g = Image.new('L', im.size, color[1])
        b = Image.new('L', im.size, color[2])
    if alpha is not None:
        a = a.point(lambda v: int(v * alpha / 255))
    return Image.merge('RGBA', (r, g, b, a))


def text_mask(size_wh, s, fnt, x, y, tr=0.0, anchor='ls'):
    """生成文字 alpha 蒙版（用于渐变填充文字）"""
    m = Image.new('L', size_wh, 0)
    d = ImageDraw.Draw(m)
    w = track_w(s, fnt, tr)
    if anchor[0] == 'm':
        x -= w / 2
    elif anchor[0] == 'r':
        x -= w
    for c in s:
        d.text((x, y), c, font=fnt, fill=255, anchor='ls')
        x += fnt.getlength(c) + tr
    return m


def fill_mask(base, mask, grad_img):
    """用渐变图通过蒙版填充 base（RGBA）"""
    layer = grad_img.convert('RGBA')
    layer.putalpha(mask)
    base.alpha_composite(layer)


def soft_shadow(size_wh, box, radius_mm=1.2, blur_mm=2.5, offset_mm=(0, 1.2), opacity=120):
    """生成圆角矩形卡片阴影层（RGBA）"""
    layer = Image.new('RGBA', size_wh, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    r = M(radius_mm)
    ox, oy = M(offset_mm[0]), M(offset_mm[1])
    d.rounded_rectangle([x0 + ox, y0 + oy, x1 + ox, y1 + oy], radius=r, fill=(0, 0, 0, opacity))
    return layer.filter(ImageFilter.GaussianBlur(M(blur_mm)))


def qr_placeholder(size_px, fg, label='二维码位', sub='QR CODE', line_alpha=150, border=True):
    """返回透明底的二维码占位框（RGBA）"""
    im = Image.new('RGBA', (size_px, size_px), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (fg[0], fg[1], fg[2], line_alpha)
    lw = max(2, int(size_px * 0.012))
    if border:
        # 细框
        d.rectangle([0, 0, size_px - 1, size_px - 1], outline=(fg[0], fg[1], fg[2], 70), width=lw)
        # 四角加粗
        cl = int(size_px * 0.18)
        for (cx0, cy0, cx1, cy1) in [(0, 0, cl, 0), (0, 0, 0, cl), (size_px - 1, 0, size_px - 1 - cl, 0),
                                     (size_px - 1, 0, size_px - 1, cl), (0, size_px - 1, cl, size_px - 1),
                                     (0, size_px - 1, 0, size_px - 1 - cl), (size_px - 1, size_px - 1, size_px - 1 - cl, size_px - 1),
                                     (size_px - 1, size_px - 1, size_px - 1, size_px - 1 - cl)]:
            d.line([cx0, cy0, cx1, cy1], fill=c, width=lw * 2)
    f1 = font('sans', 5.0, 'Regular')
    f2 = font('latins', 3.6)
    d.text((size_px / 2, size_px / 2 - M(0.8)), label, font=f1, fill=c, anchor='ms')
    d.text((size_px / 2, size_px / 2 + M(1.2)), sub, font=f2, fill=(fg[0], fg[1], fg[2], int(line_alpha * 0.7)), anchor='ms')
    return im


def save_card(img, path):
    """2× 画布 → 300dpi 成品（1063×638）"""
    out = img.convert('RGB').resize((int(round(CARD_W * 300 / 25.4)), int(round(CARD_H * 300 / 25.4))), Image.LANCZOS)
    out.save(path, dpi=(300, 300))
    return out
