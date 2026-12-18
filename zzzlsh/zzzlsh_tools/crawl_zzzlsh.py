# -*- coding: utf-8 -*-
"""
郑州中联收获机械有限公司 官网爬虫（第一段：抓页面 + 解析结构化数据）
数据：F:\\Claude\\Design\\zzzlsh_scrape\\
"""
import os, re, sys, json, time, threading
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, urlparse
import requests

sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'F:\Claude\Design\zzzlsh_scrape'
RAW = os.path.join(ROOT, 'raw')
os.makedirs(RAW, exist_ok=True)

BASE = 'https://www.zzzlsh.com/'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
HDR = {'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'}

# 产品栏目 slug → 中文名（来自首页导航 + 详情页面包屑核对）
SLUG_CAT = {
    'yumishouhuoji': '玉米收割机',
    'huashengshouhuoji': '花生收获机',
    'guwushougeji': '谷物收割机',
    'dadoushougeji': '大豆收割机',
    'yumiziliji': '玉米籽粒收获机',
    'qingzhuji': '青饲料收获机',
    'lajiaoshouhuoji': '辣椒收获机',
    'product display': '产品展示',
}

COMPANY_PAGES = [
    ('gongsijianjie', '企业简介'),
    ('qiyewenhua', '企业文化'),
    ('qiyezizhi', '企业资质'),
    ('gongsirongyu', '企业荣誉'),
    ('lianxiwomen', '联系我们'),
    ('zaixianguanchang', '在线观企'),
    ('chanpinVR', '产品VR'),
    ('gongchangVR', '工厂VR'),
    ('fazhanlicheng', '发展历程'),
    ('zuzhijiegou', '组织结构'),
    ('dongshichangzhici', '董事长致辞'),
    ('kehufuwu', '用户服务'),
    ('kehuanli', '用户案例'),
    ('shipinzhongxin', '视频中心'),
    ('qiyedongtai', '新闻动态'),
    ('changjianwenti', '常见问题'),
    ('weibaochangshi', '维保常识'),
    ('peijianzhichi', '配件支持'),
    ('fuwubangzhu', '服务支持'),
    ('zhengcebutie', '政策补贴'),
]

_lock = threading.Lock()


def norm_path(p):
    """规整路径里的空格：只去掉紧贴 / 的空格，保留 'product display' 这种词内空格"""
    p = p.strip()
    p = re.sub(r'\s*/\s*', '/', p)
    return p


def canon_url(u):
    u = u.strip()
    pr = urlparse(u)
    path = norm_path(pr.path)
    return 'https://www.zzzlsh.com' + quote(path, safe='/-_.~')


def fetch(url, cache_path, tries=3, timeout=25):
    """带缓存 GET。返回 (status, text)"""
    if os.path.exists(cache_path) and os.path.getsize(cache_path) > 500:
        return 200, open(cache_path, encoding='utf-8', errors='ignore').read()
    last = None
    for k in range(tries):
        try:
            r = requests.get(url, headers=HDR, timeout=timeout)
            if r.status_code == 200:
                r.encoding = r.apparent_encoding or 'utf-8'
                txt = r.text
                with _lock:
                    with open(cache_path, 'w', encoding='utf-8') as f:
                        f.write(txt)
                return 200, txt
            last = 'HTTP %s' % r.status_code
            if r.status_code == 404:
                break
        except Exception as e:  # noqa
            last = repr(e)
        time.sleep(1.2 * (k + 1))
    return 0, last or 'failed'


ENT = {'&nbsp;': ' ', '&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'", '&ldquo;': '“', '&rdquo;': '”'}


def clean(s):
    if not s:
        return ''
    s = re.sub(r'<script.*?</script>', '', s, flags=re.S | re.I)
    s = re.sub(r'<style.*?</style>', '', s, flags=re.S | re.I)
    s = re.sub(r'<br\s*/?>', '\n', s, flags=re.I)
    s = re.sub(r'</p\s*>|</li\s*>|</div\s*>|</h\d\s*>', '\n', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)
    for a, b in ENT.items():
        s = s.replace(a, b)
    s = s.replace('\u3000', ' ').replace('\xa0', ' ').replace('\u200b', '')
    s = re.sub(r'[ \t\r]+', ' ', s)
    s = re.sub(r'\n\s*\n+', '\n', s)
    return s.strip()


def one_line(s):
    return re.sub(r'\s+', ' ', s or '').strip()


def parse_sitemap():
    t = open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read()
    return [u.strip() for u in re.findall(r'<loc>(.*?)</loc>', t)]


def collect_product_urls(sitemap):
    out = {}
    for u in sitemap:
        m = re.match(r'https?://www\.zzzlsh\.com/(.+?)/(\d+)\.html', u.strip())
        if not m:
            continue
        slug = m.group(1).strip()
        if slug in SLUG_CAT:
            out[(slug, int(m.group(2)))] = canon_url(u)
    return out


def parse_product(html, url, slug, pid):
    t = html
    mt = re.search(r'<title>(.*?)</title>', t, re.S)
    title = one_line(clean(mt.group(1))) if mt else ''
    mh = re.search(r'<h3 class="tit protit">(.*?)</h3>', t, re.S)
    name = one_line(clean(mh.group(1))) if mh else title

    # 面包屑
    crumbs = []
    mb = re.search(r'<div class="zynav">(.*?)</div>', t, re.S)
    if mb:
        crumbs = [one_line(clean(x)) for x in re.findall(r'<a[^>]*>(.*?)</a>', mb.group(1), re.S)]
        crumbs = [c for c in crumbs if c]
    cat_from_crumb = crumbs[-1] if crumbs else ''

    # 详情正文
    content_html = ''
    i = t.find('<div class="content clearfix">')
    if i >= 0:
        j = t.find('<div class="pro_tag', i)
        if j < 0:
            j = t.find('<div class="show_pages', i)
        content_html = t[i:j if j > 0 else i + 60000]

    # ---- 顺序遍历正文块：p / h1-6 / table ----
    blocks = re.finditer(r'<(p|h[1-6]|table)\b[^>]*>(.*?)</\1\s*>', content_html, re.S | re.I)

    HEAD_SPEC = ('参数', '规格')
    HEAD_SKIP = ('视频展示', '产品图片展示', '图片展示', '视频')
    features, specs, notes, headings, tables = [], [], [], [], []
    section = 'features'
    for m in blocks:
        tag = m.group(1).lower()
        inner = m.group(2)
        if tag == 'table':
            rows = []
            for tr in re.findall(r'<tr\b[^>]*>(.*?)</tr>', inner, re.S | re.I):
                cells = [one_line(clean(c)) for c in re.findall(r'<t[dh]\b[^>]*>(.*?)</t[dh]>', tr, re.S | re.I)]
                if any(cells):
                    rows.append(cells)
            if rows:
                tables.append(rows)
            continue
        txt = one_line(clean(inner))
        if not txt:
            continue
        txt = txt.replace('**', '').strip()
        is_bold_para = tag == 'p' and re.fullmatch(r'<(strong|b)\b[^>]*>.*?</\1\s*>', inner.strip(), re.S | re.I) is not None
        is_num = re.match(r'^(?:\d+\s*[\.、\)）]|[（(]\d+[）)]|[①-⑩]|[-•·●▪]\s*\S)', txt) is not None
        is_heading = tag != 'p' or is_bold_para or (len(txt) <= 18 and not is_num and (txt.rstrip('：:') in
                     ('产品特点', '产品特点描述', '产品优势', '性能优势', '产品配置优势', '产品配置', '产品配置参数',
                      '产品参数', '产品技术参数', '技术参数', '性能参数', '产品介绍', '产品说明', '主要特点', '配置特点',
                      '配置优势', '主要技术参数', '技术规格', '产品技术规格', '产品用途', '产品特点及参数', '产品亮点')))
        if is_heading:
            h = txt.rstrip('：:').strip()
            headings.append(h)
            if h in HEAD_SKIP:
                section = 'skip'
            elif any(k in h for k in HEAD_SPEC):
                section = 'specs'
            else:
                section = 'features'
            continue
        if section == 'skip':
            continue
        if section == 'specs':
            if is_num:
                txt2 = re.sub(r'^\s*(?:\d+\s*[\.、\)）]|[（(]\d+[）)]|[①-⑩]|[-•·●▪])\s*', '', txt).strip()
                if txt2:
                    features.append(txt2)
                continue
            mm = re.match(r'^([^：:]{1,26})[：:]\s*(.+)$', txt)
            if mm:
                lab = mm.group(1).strip().lstrip('•·●▪- ').strip()
                specs.append({'label': lab, 'value': mm.group(2).strip()})
            else:
                notes.append(txt)
        else:
            txt2 = re.sub(r'^\s*(?:\d+\s*[\.、\)）]|[（(]\d+[）)]|[①-⑩]|[-•·●▪])\s*', '', txt).strip()
            if txt2:
                features.append(txt2)

    # 表格 → 规格表（首行做表头；两列竖排表当键值对）
    spec_tables = []
    for rows in tables:
        ncol = max(len(r) for r in rows)
        if ncol <= 2 and len(rows) >= 2:
            # 竖排键值表
            kv = []
            for r in rows:
                if len(r) >= 2:
                    kv.append({'label': r[0], 'value': r[1]})
            if kv and not any(k['label'] in ('项 目', '项目', '参数', '名称') for k in kv[:1]):
                for k in kv:
                    if k['label'] and k['value']:
                        k['label'] = k['label'].lstrip('•·●▪- ').strip()
                        specs.append(k)
                continue
        spec_tables.append({'header': rows[0], 'rows': rows[1:]})

    # 视频
    videos = [u for u in re.findall(r"""<iframe[^>]+src=['"]([^'"]+)['"]""", content_html)]

    # 详情图（正文内嵌图）
    body_imgs = re.findall(r'<img[^>]+src="([^"]+)"', content_html)

    # 产品主图（jqzoom 放大图 + 预览缩略）
    gallery = []
    block = t
    ip = t.find('<div class="pro_pic')
    if ip >= 0:
        ie = t.find('<div class="pro_text', ip)
        block = t[ip:ie if ie > 0 else ip + 20000]
    for m in re.finditer(r'<img[^>]+>', block):
        tag = m.group(0)
        if 'jqzoom' in tag:
            src = re.search(r'src="([^"]+)"', tag)
            if src and src.group(1) not in gallery:
                gallery.append(src.group(1))

    # 相关标签
    tags = []
    mtag = re.search(r'<div class="pro_tag[^"]*">(.*?)</div>', t, re.S)
    if mtag:
        tags = [one_line(clean(x)) for x in re.findall(r'<a[^>]*>(.*?)</a>', mtag.group(1), re.S)]
        tags = [x for x in tags if x]

    # 简介（短文本块）
    intro = ''
    mi = re.search(r'<div class="text clearfix">(.*?)<a ', t, re.S)
    if mi:
        intro = one_line(clean(mi.group(1)))

    return {
        'id': pid,
        'slug': slug.strip(),
        'category': SLUG_CAT.get(slug, cat_from_crumb or ''),
        'category_breadcrumb': crumbs,
        'name': name,
        'title': title,
        'url': url,
        'intro': intro,
        'features': features,
        'specs': specs,
        'spec_tables': spec_tables,
        'headings': headings,
        'videos': videos,
        'notes': notes,
        'tags': tags,
        'gallery': gallery,
        'body_images': body_imgs,
    }


def parse_company(html, url, slug, label):
    t = html
    mt = re.search(r'<title>(.*?)</title>', t, re.S)
    title = one_line(clean(mt.group(1))) if mt else ''
    crumbs = []
    mb = re.search(r'<div class="zynav">(.*?)</div>', t, re.S)
    if mb:
        crumbs = [one_line(clean(x)) for x in re.findall(r'<a[^>]*>(.*?)</a>', mb.group(1), re.S)]
        crumbs = [c for c in crumbs if c]

    # 正文区域
    body = ''
    i = t.find('class="nr"')
    if i >= 0:
        j = t.find('class="footer', i)
        if j < 0:
            j = len(t)
        body = t[i:j]

    # 列表页（文章/案例/视频列表）抓条目
    items = []
    for m in re.finditer(r'<li>.*?<a href="([^"]+)"[^>]*title="([^"]*)"(.*?)</li>', body, re.S):
        href, ttl, rest = m.group(1), m.group(2), m.group(3)
        date = re.search(r'(\d{4}-\d{2}-\d{2})', rest)
        img = re.search(r'<img[^>]+src="([^"]+)"', rest)
        items.append({'url': href, 'title': one_line(ttl), 'date': date.group(1) if date else '',
                      'image': img.group(1) if img else ''})

    paras = [one_line(clean(p)) for p in re.findall(r'<p[^>]*>(.*?)</p>', body, re.S)]
    paras = [p for p in paras if p]
    text = clean(body)
    imgs = [u for u in re.findall(r'<img[^>]+src="([^"]+)"', body) if 'captcha' not in u and 'noimg' not in u]

    return {
        'slug': slug,
        'label': label,
        'url': url,
        'title': title,
        'breadcrumb': crumbs,
        'paragraphs': paras,
        'text': text,
        'items': items,
        'images': imgs,
    }


def main():
    sitemap = parse_sitemap()
    prods = collect_product_urls(sitemap)
    print('sitemap urls:', len(sitemap), 'product detail urls:', len(prods))

    jobs = []
    for (slug, pid), url in sorted(prods.items()):
        key = 'p_%s_%d' % (slug.replace(' ', '_'), pid)
        jobs.append((key, url))
    comp_jobs = [(slug, BASE + slug + '/') for slug, _ in COMPANY_PAGES]
    total = len(jobs) + len(comp_jobs)
    done = [0]

    def run(job):
        key, url = job
        cp = os.path.join(RAW, key.replace('/', '_') + '.html')
        st, txt = fetch(url, cp)
        with _lock:
            done[0] += 1
            if done[0] % 10 == 0 or st != 200:
                print('  [%d/%d] %s -> %s' % (done[0], total, key, st))
        return key, st, txt

    with ThreadPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(run, jobs + comp_jobs))

    ok_map = {}
    for (key, url), (k, st, txt) in zip(jobs + comp_jobs, res):
        ok_map[k] = (st, txt)

    # ---- 产品 ----
    products = []
    bad = []
    for (slug, pid), url in sorted(prods.items()):
        key = 'p_%s_%d' % (slug.replace(' ', '_'), pid)
        st, txt = ok_map[key]
        if st != 200:
            bad.append((key, url, txt))
            continue
        p = parse_product(txt, url, slug, pid)
        products.append(p)

    # 按栏目排序（沿用 SLUG_CAT 顺序），栏目内按 id
    order = list(SLUG_CAT.keys())
    products.sort(key=lambda p: (order.index(p['slug']) if p['slug'] in order else 99, p['id']))

    with open(os.path.join(ROOT, 'products.json'), 'w', encoding='utf-8') as f:
        json.dump(products, f, ensure_ascii=False, indent=1)

    print('\nproducts parsed:', len(products), 'failed:', len(bad))
    for b in bad:
        print('  FAIL', b)
    # 概览
    from collections import Counter
    cc = Counter(p['category'] for p in products)
    print('by category:', dict(cc))
    n_spec = sum(1 for p in products if p['specs'])
    n_feat = sum(1 for p in products if p['features'])
    n_gal = sum(1 for p in products if p['gallery'])
    print('with specs:', n_spec, ' with features:', n_feat, ' with gallery:', n_gal)
    for p in products[:3]:
        print('-', p['category'], '|', p['name'], '| feat', len(p['features']), '| specs', len(p['specs']), '| img', p['gallery'][:1])

    # ---- 公司 ----
    company = {}
    for slug, label in COMPANY_PAGES:
        st, txt = ok_map[slug]
        if st != 200:
            company[slug] = {'slug': slug, 'label': label, 'url': BASE + slug + '/', 'error': txt}
            continue
        c = parse_company(txt, BASE + slug + '/', slug, label)
        company[slug] = c
        print('company:', slug, label, 'paras', len(c['paragraphs']), 'items', len(c['items']), 'imgs', len(c['images']))

    company['_site'] = {'base': BASE, 'name': '郑州中联收获机械有限公司'}
    with open(os.path.join(ROOT, 'company.json'), 'w', encoding='utf-8') as f:
        json.dump(company, f, ensure_ascii=False, indent=1)
    print('company.json written')


if __name__ == '__main__':
    main()
