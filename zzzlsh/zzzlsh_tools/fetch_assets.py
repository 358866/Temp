# -*- coding: utf-8 -*-
"""
下载 zzzlsh.com 素材（产品主图/详情图/公司资质荣誉图/首页 logo 与轮播）并提炼品牌色
"""
import os, re, sys, json, time, threading
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse, unquote
import requests

sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'F:\Claude\Design\zzzlsh_scrape'
ASSETS = os.path.join(ROOT, 'assets')
raw = open(os.path.join(ROOT, 'home.html'), encoding='utf-8').read() if os.path.exists(os.path.join(ROOT, 'home.html')) else ''
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
HDR = {'User-Agent': UA, 'Referer': 'https://www.zzzlsh.com/'}

_lock = threading.Lock()
manifest = []


def absu(u):
    u = u.strip()
    if u.startswith('//'):
        u = 'https:' + u
    if u.startswith('http'):
        return u
    if u.startswith('www.'):
        return 'https://' + u
    return 'https://www.zzzlsh.com' + ('/' if not u.startswith('/') else '') + u


def dest_for(url, folder, stem):
    ext = os.path.splitext(urlparse(url).path)[1].lower()
    if ext not in ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'):
        ext = '.jpg'
    d = os.path.join(ASSETS, folder)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, stem + ext)


def download(job):
    url, folder, stem, role, src = job
    fp = dest_for(url, folder, stem)
    if os.path.exists(fp) and os.path.getsize(fp) > 300:
        return {'url': url, 'file': os.path.relpath(fp, ROOT).replace('\\', '/'), 'bytes': os.path.getsize(fp), 'role': role, 'src': src, 'cached': True}
    for k in range(3):
        try:
            r = requests.get(url, headers=HDR, timeout=40)
            if r.status_code == 200 and len(r.content) > 300:
                with open(fp, 'wb') as f:
                    f.write(r.content)
                return {'url': url, 'file': os.path.relpath(fp, ROOT).replace('\\', '/'), 'bytes': len(r.content), 'role': role, 'src': src, 'cached': False}
            last = 'HTTP %s' % r.status_code
        except Exception as e:  # noqa
            last = repr(e)
        time.sleep(1.5)
    return {'url': url, 'error': last, 'role': role, 'src': src}


def main():
    products = json.load(open(os.path.join(ROOT, 'products.json'), encoding='utf-8'))
    company = json.load(open(os.path.join(ROOT, 'company.json'), encoding='utf-8'))

    jobs = []
    seen = set()

    def add(url, folder, stem, role, src):
        if not url or 'captcha' in url or 'noimg' in url:
            return
        key = (url, folder)
        if key in seen:
            return
        seen.add(key)
        jobs.append((absu(url), folder, stem, role, src))

    for p in products:
        base = '%d' % p['id']
        for i, u in enumerate(p['gallery'], 1):
            add(u, 'products/%s' % p['slug'].replace(' ', '_'), base + '_g%d' % i, 'product_main', '%d' % p['id'])
        for i, u in enumerate(p['body_images'], 1):
            add(u, 'products_body/%s' % p['slug'].replace(' ', '_'), base + '_b%d' % i, 'product_body', '%d' % p['id'])

    for slug, c in company.items():
        if slug.startswith('_'):
            continue
        for i, u in enumerate(c.get('images', []), 1):
            if '/uploads/' not in u and 'zzzlsh.cn' not in u:
                continue
            role = 'cert' if slug == 'qiyezizhi' else ('honor' if slug == 'gongsirongyu' else 'company')
            add(u, 'company/%s' % slug, '%s_%d' % (slug, i), role, slug)
        # 列表缩略图
        for i, it in enumerate(c.get('items', []), 1):
            if it.get('image'):
                add(it['image'], 'company/%s' % slug, '%s_item%d' % (slug, i), 'company_thumb', slug)

    # 首页 logo + banner
    home = open(os.path.join(ROOT, 'home.html'), encoding='utf-8').read()
    for i, m in enumerate(re.finditer(r'<img[^>]+src="(/uploads/[^"]+)"', home)):
        u = m.group(1)
        if i == 0:
            add(u, 'site', 'logo', 'logo', 'home')
    for i, u in enumerate(re.findall(r'class="[^"]*banner[^"]*"[^>]*>\s*<img[^>]+src="([^"]+)"', home)):
        add(u, 'site', 'banner_%d' % (i + 1), 'banner', 'home')
    # 兜底：20260303 那几张轮播
    for i, u in enumerate(re.findall(r'/uploads/image/20260303/[a-z0-9]+\.(?:jpg|png)', home)):
        add(u, 'site', 'banner_%d' % (i + 1), 'banner_home', 'home')

    print('download jobs:', len(jobs))
    done = [0]

    def run(j):
        r = download(j)
        with _lock:
            done[0] += 1
            manifest.append(r)
            if done[0] % 30 == 0:
                print('  %d/%d' % (done[0], len(jobs)))
        return r

    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(run, jobs))

    ok = [m for m in manifest if 'file' in m]
    bad = [m for m in manifest if 'file' not in m]
    print('downloaded ok:', len(ok), 'failed:', len(bad), 'total bytes:', sum(m['bytes'] for m in ok))
    for b in bad[:20]:
        print('  FAIL', b['url'], b.get('error'))

    with open(os.path.join(ROOT, 'assets_manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)

    # ---------- 品牌色提炼 ----------
    try:
        from PIL import Image
        from collections import Counter

        def top_colors(fp, n=8):
            im = Image.open(fp).convert('RGB')
            im.thumbnail((220, 220))
            cnt = Counter()
            for (r, g, b) in im.getdata():
                key = (r // 16 * 16 + 8, g // 16 * 16 + 8, b // 16 * 16 + 8)
                cnt[key] += 1
            return ['#%02X%02X%02X' % k for k, _ in cnt.most_common(n)]

        logo = [m for m in ok if m['role'] == 'logo']
        banners = [m for m in ok if m['role'] in ('banner', 'banner_home')]
        out = {'logo': None, 'banners': {}, 'all_uploads_frequent': []}
        if logo:
            out['logo'] = {'file': logo[0]['file'], 'top': top_colors(os.path.join(ROOT, logo[0]['file']), 10)}
        for b in banners:
            out['banners'][b['file']] = top_colors(os.path.join(ROOT, b['file']), 8)
        # 全站高频色（排除接近白/黑）
        cnt = Counter()
        for m in ok:
            if m['role'] not in ('product_main', 'banner', 'banner_home', 'logo'):
                continue
            try:
                im = Image.open(os.path.join(ROOT, m['file'])).convert('RGB')
                im.thumbnail((120, 120))
                for (r, g, b) in im.getdata():
                    if max(r, g, b) > 240 and min(r, g, b) > 230:
                        continue
                    if max(r, g, b) < 25:
                        continue
                    cnt[(r // 16 * 16 + 8, g // 16 * 16 + 8, b // 16 * 16 + 8)] += 1
            except Exception:
                pass
        out['all_uploads_frequent'] = [('#%02X%02X%02X' % k, v) for k, v in cnt.most_common(25)]
        with open(os.path.join(ROOT, 'brand_colors.json'), 'w', encoding='utf-8') as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        print('brand colors:', out.get('logo'))
    except Exception as e:  # noqa
        print('brand color extraction failed:', e)


if __name__ == '__main__':
    main()
