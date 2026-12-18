# -*- coding: utf-8 -*-
"""抓取 zzzlsh 列表栏目（用户案例/视频/新闻/政策补贴等）的分页条目"""
import os, re, sys, json, time
from concurrent.futures import ThreadPoolExecutor
import requests

sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'F:\Claude\Design\zzzlsh_scrape'
RAW = os.path.join(ROOT, 'raw')
BASE = 'https://www.zzzlsh.com/'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
HDR = {'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'}

# slug -> 最多抓取页数（None = 全部）
LISTS = {
    'kehuanli': None,
    'shipinzhongxin': None,
    'zhengcebutie': None,
    'qiyedongtai': 5,
    'changjianwenti': 3,
    'weibaochangshi': 3,
    'peijianzhichi': 3,
    'fuwubangzhu': None,
}


def clean(s):
    s = re.sub(r'<br\s*/?>', '\n', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)
    for a, b in (('&nbsp;', ' '), ('&amp;', '&'), ('&ldquo;', '“'), ('&rdquo;', '”'), ('&#39;', "'"), ('&quot;', '"')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def parse_items(html, slug=''):
    out = []
    for m in re.finditer(r'<li>\s*<a href="([^"]+)"[^>]*title="([^"]*)"[^>]*>(.*?)</a>', html, re.S):
        href, ttl, rest = m.group(1), m.group(2), m.group(3)
        if slug and not re.search(r'/%s/\d+\.html' % re.escape(slug), href):
            continue
        date = ''
        md = re.search(r'(\d{4}-\d{2})</h1>[^<]*<font[^>]*>(\d{1,2})', rest)
        if md:
            date = '%s-%02d' % (md.group(1), int(md.group(2)))
        else:
            md = re.search(r'(\d{4}-\d{2}-\d{2})', rest)
            if md:
                date = md.group(1)
        img = re.search(r'<img[^>]+src="([^"]+)"', rest)
        summ = ''
        ms = re.search(r'<p[^>]*>(.*?)</p>', rest, re.S)
        if ms:
            summ = clean(ms.group(1))
        out.append({'url': href, 'title': clean(ttl), 'date': date, 'image': img.group(1) if img else '', 'summary': summ})
    if not out and slug:
        for m in re.finditer(r'<li[^>]*>\s*<a href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
            href, ttl = m.group(1), m.group(2)
            if re.search(r'/%s/\d+\.html' % re.escape(slug), href):
                out.append({'url': href, 'title': clean(ttl), 'date': '', 'image': '', 'summary': ''})
    return out


def get(url, cp):
    if os.path.exists(cp) and os.path.getsize(cp) > 500:
        return open(cp, encoding='utf-8', errors='ignore').read()
    for k in range(3):
        try:
            r = requests.get(url, headers=HDR, timeout=25)
            if r.status_code == 200:
                r.encoding = r.apparent_encoding or 'utf-8'
                with open(cp, 'w', encoding='utf-8') as f:
                    f.write(r.text)
                return r.text
        except Exception:
            pass
        time.sleep(1.5)
    return ''


def pages_from(html, slug):
    nums = [int(x) for x in re.findall(r'/%s/page/(\d+)' % re.escape(slug), html)]
    return max(nums) if nums else 1


def main():
    result = {}
    for slug, cap in LISTS.items():
        p1 = os.path.join(RAW, slug + '.html')
        html1 = get(BASE + slug + '/', p1)
        if not html1:
            print('skip', slug); continue
        npg = pages_from(html1, slug)
        if cap:
            npg = min(npg, cap)
        items = parse_items(html1, slug)
        pages = {1: len(items)}
        if npg > 1:
            def job(n):
                return n, get(BASE + slug + '/page/%d' % n, os.path.join(RAW, '%s_page%d.html' % (slug, n)))
            with ThreadPoolExecutor(max_workers=4) as ex:
                for n, h in ex.map(job, range(2, npg + 1)):
                    its = parse_items(h, slug) if h else []
                    pages[n] = len(its)
                    items.extend(its)
        # 去重
        seen = set(); ded = []
        for it in items:
            if it['url'] in seen:
                continue
            seen.add(it['url']); ded.append(it)
        result[slug] = {'total_pages': npg, 'pages': pages, 'count': len(ded), 'items': ded}
        print('%-16s pages=%s items=%d (first: %s)' % (slug, npg, len(ded), ded[0]['title'][:30] if ded else ''))
    with open(os.path.join(ROOT, 'lists.json'), 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print('lists.json written')


if __name__ == '__main__':
    main()
