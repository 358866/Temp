# -*- coding: utf-8 -*-
"""方案 A「墨金 · 烫金」定稿：生成图形层素材 → Photoshop 合成真文字层 PSD（正 / 背）→ 导出 PNG"""
import os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r'F:\Claude\Design\psd-test')

from cardlib import (P, W, H, M, I, font, track_w, dgrad, glow, grain, load_rgba, place, tint,
                     qr_placeholder)
from concepts import GOLD, GOLD_L, GOLD_D, a_base, logo
from psd_composer import PSDComposer

HARV = os.path.join(HERE, 'product', 'harvester_4YZ-4B1.png')
OUT = os.path.join(HERE, 'final')
LAY = os.path.join(HERE, '_layers')
os.makedirs(OUT, exist_ok=True)
os.makedirs(LAY, exist_ok=True)

# 300dpi 成品尺寸（90×54mm）
CW, CH = 1063, 638
K = 300 / 25.4        # 1× 每毫米像素

# ---------------- 文案（作品集：匿名化占位） ----------------
NAME = '李 明'
TITLE = '销售经理'
TITLE_EN = 'SALES MANAGER'
MOBILE = '138 **** 5678'
TEL = '400-677-5699'
MAIL = 'sales@zzzlsh.com'
WEB = 'www.zzzlsh.com'
ADDR = '河南省荥阳市豫龙镇310国道北侧'
COMP = '郑州中联收获机械有限公司'
COMP_EN = 'ZHONGLIAN HARVEST'
SLOGAN = '为农业服务  为用户创造价值'


def down(im):
    """2× 画布 RGBA → 1× 1063×638 RGBA"""
    return im.resize((CW, CH), Image.LANCZOS)


def mm1(v):
    return v * K


def save_layer(im2x, filename):
    """2× RGBA 图层 → 1× 并裁到不透明内容 bbox。
    返回 {path, x, y, w, h}（x/y 为内容左上角在成品画布的位置）。
    必须裁 bbox：Photoshop 置入透明 PNG 后 layer.bounds 是内容 bbox 而不是画布。"""
    im1 = down(im2x)
    bb = im1.getbbox() or (0, 0, CW, CH)
    p = os.path.join(LAY, filename)
    im1.crop(bb).save(p)
    return {'path': p, 'x': bb[0], 'y': bb[1], 'w': bb[2] - bb[0], 'h': bb[3] - bb[1]}


# =====================================================================
# 1. 图形层
# =====================================================================
def render_graphics():
    g = {}

    # 背景：墨黑渐变 + 左上暖金柔光 + 细颗粒（不含线框）
    base = dgrad(W, H, (25, 26, 30), (7, 7, 9), 55).convert('RGBA')
    glow(base, (M(14), M(4)), M(46), GOLD, alpha=30, blur=M(24))
    base = grain(base, 2.0, seed=11)
    p = os.path.join(LAY, 'bg.png')
    down(base).convert('RGB').save(p)
    g['bg'] = {'path': p, 'x': 0, 'y': 0, 'w': CW, 'h': CH}

    # 双细金线框
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle([M(3.0), M(3.0), W - M(3.0), H - M(3.0)], outline=(GOLD[0], GOLD[1], GOLD[2], 105), width=max(1, I(0.20)))
    od.rectangle([M(4.1), M(4.1), W - M(4.1), H - M(4.1)], outline=(GOLD[0], GOLD[1], GOLD[2], 48), width=max(1, I(0.11)))
    g['frame'] = save_layer(ov, 'frame.png')

    # Z 暗纹
    zl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    z = load_rgba(os.path.join(HERE, 'brand', 'z_shape_white_sq.png'))
    z = tint(z, GOLD, alpha=17)
    place(zl, z, 49.5, 13.0, h_mm=33.0)
    g['z'] = save_layer(zl, 'z.png')

    # 正面的短金线
    ln = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ln)
    d.line([M(8.3), M(37.4), M(20.3), M(37.4)], fill=GOLD, width=max(1, I(0.15)))
    g['front_line'] = save_layer(ln, 'front_line.png')

    # 背面的分隔线
    ln2 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ln2)
    d.line([M(8.4), M(25.3), M(44.5), M(25.3)], fill=(GOLD[0], GOLD[1], GOLD[2], 150), width=max(1, I(0.13)))
    g['back_line'] = save_layer(ln2, 'back_line.png')

    # 金色 logo（2× 尺寸存，高清，本身已裁好）
    lg = logo('gold')
    lg = lg.resize((lg.width * 2, lg.height * 2), Image.LANCZOS)
    p = os.path.join(LAY, 'logo_gold.png')
    lg.save(p)
    g['logo'] = {'path': p, 'x': 0, 'y': 0, 'w': lg.width, 'h': lg.height}

    # 二维码占位
    q = qr_placeholder(I(17.5), GOLD_L, line_alpha=165)
    q1 = q.resize((int(round(17.5 * K)), int(round(17.5 * K))), Image.LANCZOS)
    p = os.path.join(LAY, 'qr_ph.png')
    q1.save(p)
    g['qr'] = {'path': p, 'x': 0, 'y': 0, 'w': q1.width, 'h': q1.height}
    return g


# =====================================================================
# 2. 文字层规格（按 300dpi 成品坐标，单位 mm）
# =====================================================================
PS_FONT = {
    ('serif', 'Medium'): 'NotoSerifSC-Medium',
    ('serif', 'Bold'): 'NotoSerifSC-Bold',
    ('serif', 'Black'): 'NotoSerifSC-Black',
    ('serif', 'Regular'): 'NotoSerifSC-Regular',
    ('sans', 'Regular'): 'NotoSansSC-Regular',
    ('sans', 'Medium'): 'NotoSansSC-Medium',
    ('sans', 'Light'): 'NotoSansSC-Light',
    ('sans', 'Bold'): 'NotoSansSC-Bold',
    ('latin', None): 'NotoSerif-Regular',
}


def left_x(text, kind, pt, weight, tr_mm, x_mm, anchor):
    f = font(kind, pt, weight)
    w_mm = track_w(text, f, M(tr_mm)) / P
    if anchor == 'r':
        return x_mm - w_mm
    if anchor == 'm':
        return x_mm - w_mm / 2
    return x_mm


def T(name, text, kind, pt, weight, color, tr_mm, x_mm, baseline_mm, anchor='l'):
    return dict(name=name, text=text, kind=kind, pt=pt, weight=weight, color=color, tr=tr_mm,
                x=left_x(text, kind, pt, weight, tr_mm, x_mm, anchor), y=baseline_mm)


def front_texts():
    return [
        T('英文·EST.1995', 'EST. 1995', 'latin', 5.4, None, GOLD, 0.42, 81.6, 8.9, 'r'),
        T('标语·为农业服务', '为农业服务', 'serif', 10.6, 'Medium', GOLD_L, 0.32, 8.3, 27.2),
        T('标语·为用户创造价值', '为用户创造价值', 'serif', 10.6, 'Medium', GOLD_L, 0.32, 8.3, 33.6),
        T('公司名', COMP, 'sans', 5.9, 'Regular', GOLD, 0.30, 8.3, 41.2),
        T('英文·品牌', COMP_EN, 'latin', 4.8, None, GOLD_D, 0.40, 8.3, 45.0),
        T('产品·机型说明', '4YZ-4B1 玉米收获机', 'sans', 5.0, 'Light', (186, 160, 104), 0.16, 85.0, 15.2, 'r'),
    ]


def back_texts():
    t = []
    t.append(T('网址·右上', WEB, 'latin', 5.2, None, GOLD_D, 0.30, 81.6, 8.9, 'r'))
    name_spec = T('姓名', NAME, 'serif', 22, 'Bold', (244, 239, 226), 0.50, 8.4, 21.6)
    t.append(name_spec)
    f_name = font('serif', 22, 'Bold')
    name_w_mm = track_w(NAME, f_name, M(0.50)) / P
    xe = 8.4 + name_w_mm
    t.append(T('职务·中文', TITLE, 'sans', 7.2, 'Medium', GOLD_L, 0.24, xe + 2.8, 19.1))
    t.append(T('职务·英文', TITLE_EN, 'latin', 5.0, None, GOLD_D, 0.40, xe + 2.8, 22.3))
    rows = [('手机', MOBILE, 'latin', 9.2, None, (236, 230, 216), 0.06, 29.7),
            ('电话', TEL, 'latin', 9.2, None, (236, 230, 216), 0.06, 34.0),
            ('邮箱', MAIL, 'latin', 7.6, None, (236, 230, 216), 0.06, 38.4),
            ('网址', WEB, 'latin', 7.6, None, (236, 230, 216), 0.06, 42.6),
            ('地址', ADDR, 'sans', 6.4, 'Regular', (226, 219, 205), 0.10, 47.05)]
    for lab, val, k, pt, wt, col, tr, y in rows:
        t.append(T('标签·' + lab, lab, 'sans', 5.4, 'Light', (172, 146, 96), 0.26, 8.4, y))
        t.append(T('内容·' + lab, val, k, pt, wt, col, tr, 19.6, y))
    t.append(T('二维码·说明', '扫码加微信', 'sans', 5.2, 'Light', (172, 146, 96), 0.22, 73.05, 47.4, 'm'))
    return t


# =====================================================================
# 3. Photoshop 合成
# =====================================================================
def build_psd(side, g, texts, out_psd, out_png):
    if side == 'front':
        imgs = [
            ('背景·墨黑渐变', g['bg']['path'], 0, 0, CW),
            ('线框·双细金线', g['frame']['path'], g['frame']['x'], g['frame']['y'], g['frame']['w']),
            ('logo·金色', g['logo']['path'], mm1(7.2), mm1(5.3), mm1(22.5)),
            ('装饰线·短金线', g['front_line']['path'], g['front_line']['x'], g['front_line']['y'], g['front_line']['w']),
            ('产品·4YZ-4B1玉米收获机', HARV, mm1(45.0), mm1(17.3), mm1(40.0)),
        ]
    else:
        imgs = [
            ('背景·墨黑渐变', g['bg']['path'], 0, 0, CW),
            ('线框·双细金线', g['frame']['path'], g['frame']['x'], g['frame']['y'], g['frame']['w']),
            ('logo·金色', g['logo']['path'], mm1(7.2), mm1(5.5), mm1(15.5)),
            ('分隔线', g['back_line']['path'], g['back_line']['x'], g['back_line']['y'], g['back_line']['w']),
            ('二维码位', g['qr']['path'], mm1(64.3), mm1(26.4), mm1(17.5)),
        ]

    with PSDComposer(CW, CH, dpi=300, name='中联收获名片-墨金-' + ('正面' if side == 'front' else '背面'), fill=(10, 11, 13)) as c:
        PS = c.ps
        try:
            for i in range(1, c.doc.artLayers.Count + 1):
                lay = c.doc.artLayers.Item(i)
                if lay.name == '背景':
                    lay.name = '底·纯黑'
                    break
        except Exception as e:  # noqa
            print('rename bg failed:', e)
        for name, path, x, y, w in imgs:
            c.add_image(name, path, x=float(x), y=float(y), width=float(w))

        PS.app.preferences.rulerUnits = PS.Units.Pixels
        for t in texts:
            tr = int(round(t['tr'] * 2.8346 / t['pt'] * 1000))
            c.add_text(t['name'], t['text'], x=float(mm1(t['x'])), y=float(mm1(t['y'])),
                       size=float(t['pt']), color=tuple(int(v) for v in t['color']),
                       font=PS_FONT[(t['kind'], t['weight'])], tracking=tr)
        c.save(out_psd)

    from photoshop import Session
    with Session() as ps:
        doc = ps.app.open(out_psd)
        opts = ps.PNGSaveOptions()
        doc.saveAs(out_png, opts, True)
        doc.close(2)
    print('PSD:', out_psd)
    print('PNG:', out_png)


def main():
    g = render_graphics()
    for k, v in g.items():
        print('layer', k, v)
    build_psd('front', g, front_texts(), os.path.join(OUT, '中联收获名片_墨金_正面.psd'),
              os.path.join(OUT, '中联收获名片_墨金_正面.png'))
    build_psd('back', g, back_texts(), os.path.join(OUT, '中联收获名片_墨金_背面.psd'),
              os.path.join(OUT, '中联收获名片_墨金_背面.png'))


if __name__ == '__main__':
    main()
