# -*- coding: utf-8 -*-
"""从官网 logo 派生名片设计所需的各色系 logo 变体（金色/白色/单色）"""
import os, sys
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')

SRC = r'F:\Claude\Design\zzzlsh_scrape\assets\site\logo.png'
OUT = r'F:\Claude\Design\zzzlsh_card\brand'
os.makedirs(OUT, exist_ok=True)

im = Image.open(SRC).convert('RGBA')
a = np.array(im).astype(np.float32)
H, W = a.shape[:2]
r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]

# 区域划分：方块图标 x<=172，文字区 x>172
mark_zone = np.zeros((H, W), bool)
mark_zone[:, :172] = True

# 白色 Z：高亮度低饱和
mx = a[..., :3].max(axis=2)
mn = a[..., :3].min(axis=2)
sat = (mx - mn) / np.maximum(mx, 1)
is_white = (mx > 215) & (sat < 0.12) & (al > 40) & mark_zone
is_mark = mark_zone & (al > 20) & (~is_white)
is_text = (~mark_zone) & (al > 20)

lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0


def out(name, arr):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, name))
    print('saved', name)


# ---------- 1. 原始 ----------
im.save(os.path.join(OUT, 'logo_color.png'))

# ---------- 2. 白色版：图标 = 白圆 + 镂空 Z；文字 = 白 ----------
arr = np.zeros_like(a)
arr[is_mark, :3] = [255, 255, 255]
arr[is_mark, 3] = 255
arr[is_text, :3] = [255, 255, 255]
arr[is_text, 3] = 255
out('logo_white.png', arr)

# ---------- 3. 金色版 ----------
def ramp(t, c0, c1):
    return c0 + (c1 - c0) * t


# 图标：亮度 → 香槟金渐变（暗部深金 → 亮部浅金），Z 用最亮的奶金
lo = np.array([150, 110, 46], np.float32)
hi = np.array([244, 224, 172], np.float32)
arr = np.zeros_like(a)
# 图标主体（橙色圆）：把 lum 归一到 0.45~0.95
t = np.clip((lum - 0.35) / 0.55, 0, 1)
for c in range(3):
    arr[..., c][is_mark] = ramp(t, lo[c], hi[c])[is_mark]
arr[..., 3][is_mark] = 255
arr[..., :3][is_white] = [252, 240, 210]
arr[..., 3][is_white] = 255

# 文字：竖向渐变金
ys, xs = np.where(is_text)
ymin, ymax = ys.min(), ys.max()
tt = np.clip((ys - ymin) / max(1, (ymax - ymin)), 0, 1)
tex_lo = np.array([186, 148, 78], np.float32)
tex_hi = np.array([236, 208, 152], np.float32)
for c in range(3):
    arr[..., c][is_text] = ramp(tt, tex_lo[c], tex_hi[c])
arr[..., 3][is_text] = 255
out('logo_gold.png', arr)

# ---------- 4. 拆件：mark（原色/白/金）、wordmark（gold / white） ----------
bbox_mark = (int(np.where(mark_zone.any(axis=1))[0].min()), int(np.where(al[:, :172] > 20)[1].min()),
             int(np.where(al[:, :172] > 20)[1].max()) + 1, int(np.where(mark_zone.any(axis=1))[0].max()) + 1)
ys2, xs2 = np.where((al > 20) & mark_zone)
y0, y1, x0, x1 = ys2.min(), ys2.max() + 1, xs2.min(), xs2.max() + 1
print('mark bbox', x0, y0, x1, y1)

Image.open(os.path.join(OUT, 'logo_color.png')).crop((x0, y0, x1, y1)).save(os.path.join(OUT, 'mark_color.png'))
Image.open(os.path.join(OUT, 'logo_white.png')).crop((x0, y0, x1, y1)).save(os.path.join(OUT, 'mark_white.png'))
Image.open(os.path.join(OUT, 'logo_gold.png')).crop((x0, y0, x1, y1)).save(os.path.join(OUT, 'mark_gold.png'))

ys3, xs3 = np.where(is_text)
ty0, ty1, tx0, tx1 = ys3.min(), ys3.max() + 1, xs3.min(), xs3.max() + 1
print('wordmark bbox', tx0, ty0, tx1, ty1)
Image.open(os.path.join(OUT, 'logo_color.png')).crop((tx0, ty0, tx1, ty1)).save(os.path.join(OUT, 'wordmark_color.png'))
Image.open(os.path.join(OUT, 'logo_white.png')).crop((tx0, ty0, tx1, ty1)).save(os.path.join(OUT, 'wordmark_white.png'))
Image.open(os.path.join(OUT, 'logo_gold.png')).crop((tx0, ty0, tx1, ty1)).save(os.path.join(OUT, 'wordmark_gold.png'))

# ---------- 5. Z 图形单独抠出（白色 Z 的 alpha 蒙版，方便做水印/印章） ----------
z = np.zeros_like(a)
z[..., :3] = [255, 255, 255]
z[..., 3][is_white] = 255
zimg = Image.fromarray(z.astype(np.uint8), 'RGBA')
zimg.save(os.path.join(OUT, 'z_shape_white.png'))
zz = zimg.crop((x0, y0, x1, y1))
zz.save(os.path.join(OUT, 'z_shape_white_sq.png'))
print('done ->', OUT)
