# -*- coding: utf-8 -*-
"""生成 zzzlsh.com 数据报告：Markdown 资料 + 产品目录 CSV + 参数长表 CSV + README"""
import os, re, sys, csv, json
from collections import OrderedDict, defaultdict

sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'F:\Claude\Design\zzzlsh_scrape'
OUT_MD = os.path.join(ROOT, '郑州中联收获_产品与公司资料.md')
OUT_CSV = os.path.join(ROOT, '郑州中联收获_产品目录.csv')
OUT_SPEC = os.path.join(ROOT, '郑州中联收获_参数对照表_长表.csv')
OUT_README = os.path.join(ROOT, 'README.md')

products = json.load(open(os.path.join(ROOT, 'products.json'), encoding='utf-8'))
company = json.load(open(os.path.join(ROOT, 'company.json'), encoding='utf-8'))
lists = json.load(open(os.path.join(ROOT, 'lists.json'), encoding='utf-8'))
manifest = json.load(open(os.path.join(ROOT, 'assets_manifest.json'), encoding='utf-8'))
brand = json.load(open(os.path.join(ROOT, 'brand_colors.json'), encoding='utf-8'))


# ---------------- 型号提取 ----------------
NAMED = ['H6PRO', 'H6Super', 'H6Max', 'H6', 'AF100', 'AT100', 'AT120', 'AT12K']


def model_of(name):
    n = name.replace(' ', '').replace('\u3000', '')
    m = re.search(r'(4[A-Z]{2,4}-?[0-9][0-9A-Za-z\.]*(?:\(G4\))?)', n, re.I)
    if m:
        return m.group(1).upper() if m.group(1)[-3:].upper() == '(G4)' else m.group(1)
    for k in NAMED:
        if k.lower() in n.lower():
            return k
    m = re.search(r'新疆\s*(9|10)', n)
    if m:
        return '新疆' + m.group(1)
    return ''


def norm_label(s):
    return (s.replace(' ', '').replace('　', '')
            .replace('（', '(').replace('）', ')')
            .replace('×', 'x').replace('X', 'x'))


KEY_MAP = [
    ('power', ('功率', '马力', '发动机动力')),
    ('rpm', ('转速',)),
    ('feed', ('喂入量',)),
    ('width', ('割台宽度', '作业幅宽', '作业宽幅', '割幅', '捡拾幅宽', '工作幅宽')),
    ('rows', ('收获行数', '行数')),
    ('rate', ('生产率', '工作效率', '纯工作效率', '效率')),
    ('weight', ('整机质量', '整机重量', '重量', '质量')),
    ('size', ('外形尺寸',)),
]


def key_specs(p):
    out = {k: [] for k, _ in KEY_MAP}
    for s in p['specs']:
        lab = norm_label(s['label'])
        for k, kws in KEY_MAP:
            if any(w in lab for w in kws):
                if s['value'] not in out[k]:
                    out[k].append(s['value'])
                break
    # 从 spec_tables 补（竖排表已被拆进 specs；横排表取值行）
    for t in p['spec_tables']:
        hdr = [norm_label(x) for x in t['header']]
        for row in t['rows']:
            for j, h in enumerate(hdr):
                if j < len(row) and row[j]:
                    for k, kws in KEY_MAP:
                        if any(w in h for w in kws):
                            if row[j] not in out[k]:
                                out[k].append(row[j])
                            break
    return {k: ' / '.join(v) for k, v in out.items()}


for p in products:
    p['model'] = model_of(p['name'])
    p['key_specs'] = key_specs(p)
    p['variant'] = ''
    if '秸秆回收型' in p['name']:
        p['variant'] = '秸秆回收型'

# ---------------- 本地图片映射 ----------------
local_main = defaultdict(list)
local_body = defaultdict(list)
for m in manifest:
    if 'file' not in m:
        continue
    if m['role'] == 'product_main':
        local_main[int(m['src'])].append(m['file'])
    elif m['role'] == 'product_body':
        local_body[int(m['src'])].append(m['file'])
for p in products:
    p['gallery_local'] = sorted(local_main.get(p['id'], []))
    p['body_local'] = sorted(local_body.get(p['id'], []))

json.dump(products, open(os.path.join(ROOT, 'products.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------------- 公司段落清洗 ----------------
BOILER = {'企业简介', '企业文化', '企业VR', '产品VR', '企业资质', '玉米收割机', '花生收获机', '谷物收割机',
          '大豆收割机', '玉米籽粒收获机', '服务支持', '维保常识', '配件支持', '问题解答', '政策补贴',
          '在线咨询', '微信客服', '官方抖音号', '官方快手号', '在线留言', '联系我们', '网站首页', '产品展示'}


def body_paras(slug, limit_marker=True):
    c = company.get(slug) or {}
    out = []
    for x in c.get('paragraphs', []):
        if limit_marker and x in BOILER and len(out) >= 2:
            break
        if x:
            out.append(x)
    return out


def write_csv(path, rows, header):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow(r)


# ---------------- 产品目录 CSV ----------------
csv_rows = []
for p in products:
    ks = p['key_specs']
    csv_rows.append([
        p['category'], p['id'], p['model'], p['name'],
        ks.get('power', ''), ks.get('rpm', ''), ks.get('feed', ''),
        ks.get('width', ''), ks.get('rows', ''), ks.get('rate', ''),
        ks.get('weight', ''), ks.get('size', ''),
        len(p['features']), len(p['specs']) + sum(len(t['rows']) for t in p['spec_tables']),
        ';'.join(p['gallery_local']), ';'.join(p['body_local']), p['url'],
    ])
write_csv(OUT_CSV, csv_rows, ['栏目', '编号', '型号', '产品名称', '发动机功率', '发动机转速', '喂入量', '割台宽度/作业幅宽',
                              '收获行数', '生产率', '整机质量', '外形尺寸', '特点条数', '参数条数', '主图文件', '详情图文件', '详情页URL'])

# ---------------- 参数长表 CSV ----------------
spec_rows = []
for p in products:
    for s in p['specs']:
        spec_rows.append([p['category'], p['id'], p['model'], p['name'], s['label'], s['value']])
    for t in p['spec_tables']:
        hdr = t['header']
        for row in t['rows']:
            model_cell = row[0] if row else ''
            for j, h in enumerate(hdr[1:], 1):
                if j < len(row) and row[j]:
                    spec_rows.append([p['category'], p['id'], p['model'] or model_cell, p['name'],
                                      '%s[%s]' % (h, model_cell), row[j]])
write_csv(OUT_SPEC, spec_rows, ['栏目', '编号', '型号', '产品名称', '参数项', '参数值'])

# ---------------- Markdown 报告 ----------------
L = []
A = L.append

A('# 郑州中联收获机械有限公司 · 产品与公司资料汇编')
A('')
A('> 数据来源：官网 https://www.zzzlsh.com/ （sitemap 1364 条 URL 中提取）  ')
A('> 抓取整理：2026-12-18 ｜ 产品详情页 67 个（全部成功）｜ 公司栏目 16 个（4 个站点自身 500）｜ 素材 449 张（约 149 MB）')
A('')

# 一、公司
A('## 一、公司概况')
A('')
A('| 项目 | 内容 |')
A('|---|---|')
A('| 公司名称 | 郑州中联收获机械有限公司（品牌：中联收获） |')
A('| 官网 | https://www.zzzlsh.com/ |')
A('| 地址 | 河南省荥阳市豫龙镇310国道北侧（邮编 450121） |')
A('| 销售部电话 | 400-677-5699 / 0371-64970799 / 0371-55051958 |')
A('| 市场部电话 | 0371-68153118 / 15638228832 |')
A('| 售后服务 | 400-667-5526 / 0371-64972686 / 0371-64966711 |')
A('| 邮箱 | sales@zzzlsh.com |')
A('| 创建时间 | 1995 年（30 年造机历史） |')
A('| 厂区规模 | 总占地面积 150000+ ㎡，员工 500 余人 |')
A('| 累计交付 | 20 余万台收获机械及农机具 |')
A('| 产品线 | 七大系列、100 多种型号；畅销全国 16 个省市自治区，出口东南亚、西亚、非洲 |')
A('| 年主营业务收入 | 约 5 亿元 |')
A('| 品牌色（取自官网 logo） | 中联红 #FF1800 ｜ 橙 #F98202 ｜ 黄 #F9E902 |')
A('')
A('### 1.1 企业简介（官网原文）')
A('')
for x in body_paras('gongsijianjie'):
    A('> ' + x)
    A('')
A('### 1.2 企业文化')
A('')
for x in body_paras('qiyewenhua'):
    A('- ' + x)
A('')
A('### 1.3 资质与荣誉')
A('')
A('- 认定称号：国家高新技术企业、河南省专精特新中小企业、河南省科技型中小企业、河南省服务型制造示范企业、河南省质量兴企科技创新示范企业、郑州市专精特新企业、郑州市现代农业科技型龙头企业、郑州市农业产业化经营重点龙头企业、郑州市电子商务重点示范企业、郑州市优秀民营企业')
A('- 研发平台：河南省收获机械装备工程技术研究中心、郑州市小麦联合收割机械工程技术研究中心、郑州市企业技术中心')
A('- 知识产权：申请专利 200 余项（其中发明专利 7 项）；与中国农业大学共同承担国家“十一五”863 高技术研究发展计划项目')
A('- 企业资质图片：`assets/company/qiyezizhi/`（%d 张） ｜ 企业荣誉图片：`assets/company/gongsirongyu/`（%d 张，其余 30 张原链指向已失效的旧域名 zzzlsh.cn，404）' % (
    len([m for m in manifest if m.get('role') == 'cert' and 'file' in m]),
    len([m for m in manifest if m.get('role') == 'honor' and 'file' in m])))
A('')
A('### 1.4 联系方式（联系我们页原文）')
A('')
for x in body_paras('lianxiwomen'):
    A('- ' + x)
A('')
A('### 1.5 用户服务 / 投诉渠道')
A('')
for x in body_paras('fuwubangzhu'):
    A('- ' + x)
A('')

# 二、产品体系
A('## 二、产品体系总览')
A('')
A('| 栏目 | 产品数 | 型号一览 |')
A('|---|---|---|')
cats = OrderedDict()
for p in products:
    cats.setdefault(p['category'], []).append(p)
for c, ps in cats.items():
    models = '、'.join(OrderedDict.fromkeys(x['model'] or x['name'][:10] for x in ps))
    A('| %s | %d | %s |' % (c, len(ps), models))
A('| **合计** | **%d** |  |' % len(products))
A('')
A('> 注：“产品展示”栏目的 2 款（4YZ-4WA，编号 1083 / 1385）与“玉米收割机”栏目下的同型号产品为同一机型的不同年份页面。')
A('')

# 二 分系列清单
A('## 三、分系列产品清单')
A('')
for c, ps in cats.items():
    A('### %s（%d 款）' % (c, len(ps)))
    A('')
    A('| 编号 | 型号 | 产品名称 | 发动机功率 | 生产率 | 质量 | 主图 |')
    A('|---|---|---|---|---|---|---|')
    for p in ps:
        ks = p['key_specs']
        img = ('`%s`' % p['gallery_local'][0]) if p['gallery_local'] else '—'
        A('| [%d](%s) | %s | %s | %s | %s | %s | %s |' % (
            p['id'], p['url'], p['model'] or '—', p['name'], ks.get('power', '—') or '—',
            ks.get('rate', '—') or '—', ks.get('weight', '—') or '—', img))
    A('')

# 三 全部产品详情
A('## 四、全部产品详情（%d 款）' % len(products))
A('')
for c, ps in cats.items():
    A('### %s' % c)
    A('')
    for p in ps:
        title = p['name']
        A('#### %s · %s' % (p['model'] or '(未标型号)', title))
        A('')
        A('- 编号：%d ｜ 栏目：%s ｜ 详情页：<%s>' % (p['id'], p['category'], p['url']))
        if p['gallery_local']:
            A('- 主图（%d 张）：%s' % (len(p['gallery_local']), '、'.join('`%s`' % x for x in p['gallery_local'])))
        else:
            A('- 主图：未下载成功')
        if p['body_local']:
            A('- 详情图（%d 张）：%s' % (len(p['body_local']), '、'.join('`%s`' % x for x in p['body_local'])))
        if p['tags']:
            A('- 相关标签：%s' % ' / '.join(p['tags']))
        if p['videos']:
            A('- 视频：%s' % ' '.join(p['videos']))
        A('')
        if p['features']:
            A('**产品特点**')
            A('')
            for i, ft in enumerate(p['features'], 1):
                A('%d. %s' % (i, ft))
            A('')
        if p['specs']:
            A('**技术参数（文字）**')
            A('')
            A('| 参数 | 值 |')
            A('|---|---|')
            for s in p['specs']:
                A('| %s | %s |' % (s['label'].replace('|', '/'), s['value'].replace('|', '/')))
            A('')
        for ti, t in enumerate(p['spec_tables'], 1):
            A('**技术参数表 %d**' % ti)
            A('')
            hdr = [h.replace('|', '/') for h in t['header']]
            A('| ' + ' | '.join(hdr) + ' |')
            A('|' + '---|' * len(hdr))
            for row in t['rows']:
                cells = [(row[j] if j < len(row) else '').replace('|', '/') for j in range(len(hdr))]
                A('| ' + ' | '.join(cells) + ' |')
            A('')
        if p['notes']:
            A('**备注**：%s' % '；'.join(x[:160] for x in p['notes'][:6]))
            A('')
        if not p['features'] and not p['specs'] and not p['spec_tables']:
            A('*（该产品详情页仅含图片/短描述，无结构化文字。）*')
            A('')
    A('')

# 四 内容素材
A('## 五、内容素材（列表栏目）')
A('')
LIST_NAMES = {'kehuanli': '用户案例', 'shipinzhongxin': '视频中心', 'zhengcebutie': '政策补贴', 'qiyedongtai': '新闻动态',
              'changjianwenti': '常见问题', 'weibaochangshi': '维保常识', 'peijianzhichi': '配件支持', 'fuwubangzhu': '服务支持'}
for slug, nm in LIST_NAMES.items():
    d = lists.get(slug)
    if not d:
        continue
    A('### %s（抓取 %d 条 / 共 %d 页）' % (nm, d['count'], d['total_pages']))
    A('')
    if not d['items']:
        A('*该栏目为静态页，无列表条目，正文见 company.json。*')
        A('')
        continue
    for it in d['items'][:30]:
        A('- %s[%s] %s' % (('`%s` ' % it['date']) if it.get('date') else '', it['title'], it['url']))
    if d['count'] > 30:
        A('- …… 其余 %d 条见 `lists.json`' % (d['count'] - 30))
    A('')

# 五 素材
A('## 六、素材索引')
A('')
A('| 目录 | 内容 | 数量 |')
A('|---|---|---|')
roles = defaultdict(int)
for m in manifest:
    if 'file' in m:
        roles[m['role']] += 1
A('| `assets/products/<栏目>/` | 产品主图（详情页大图） | %d |' % roles['product_main'])
A('| `assets/products_body/<栏目>/` | 产品详情页正文内嵌图 | %d |' % roles['product_body'])
A('| `assets/company/qiyezizhi/` | 企业资质证书图 | %d |' % roles['cert'])
A('| `assets/company/gongsirongyu/` | 企业荣誉图 | %d |' % roles['honor'])
A('| `assets/company/<栏目>/` | 其他公司栏目配图 | %d |' % roles['company'])
A('| `assets/site/` | logo、首页轮播 banner | %d |' % (roles['logo'] + roles['banner'] + roles['banner_home']))
A('')
A('- 完整文件清单（含源 URL、字节数、角色）：`assets_manifest.json`')
A('- 品牌色分析：`brand_colors.json`')
A('- 页面原始 HTML 缓存：`raw/`（产品 `p_<栏目>_<编号>.html`，公司 `c` 栏目名 `.html`，列表分页 `<slug>_pageN.html`）')
A('')
A('## 七、数据说明与已知缺失')
A('')
A('- **站点自身 500 的栏目**：`fazhanlicheng`（发展历程）、`zuzhijiegou`（组织结构）、`dongshichangzhici`（董事长致辞）、`zaixianguanchang`（在线观企）返回 ThinkPHP System Error，内容不可得；产品栏目列表页也返回 500，故产品清单来自 sitemap 与详情页面包屑。')
A('- **旧域名 zzzlsh.cn 的图片已失效**：企业荣誉 30 张、资质 1 张 404（见 `assets_manifest.json` 中无 file 字段的条目）。')
A('- **无文字参数的机型**：部分页面参数为图片（`products_body` 内），或仅描述性文字；统计：%d 款有文字参数（含表格），其余 %d 款仅特点描述/图片。' % (
    sum(1 for p in products if p['specs'] or p['spec_tables']), sum(1 for p in products if not p['specs'] and not p['spec_tables'])))
A('- **新闻/常见问题等列表**只抓取前若干页（`lists.json` 中 total_pages 为站点页数）。')
A('')

with open(OUT_MD, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L))

# ---------------- README ----------------
R = []
R.append('# zzzlsh.com 抓取数据说明（郑州中联收获机械有限公司）')
R.append('')
R.append('抓取时间：2026-12-18　来源：https://www.zzzlsh.com/')
R.append('')
R.append('## 文件')
R.append('')
R.append('| 文件 | 说明 |')
R.append('|---|---|')
R.append('| `郑州中联收获_产品与公司资料.md` | 主报告：公司概况、产品体系、67 款产品详情、内容素材、素材索引 |')
R.append('| `郑州中联收获_产品总览图.png` | 67 款产品主图拼成的总览图（按栏目分组，2060×4070） |')
R.append('| `郑州中联收获_产品目录.csv` | 67 条产品一行一条（型号、关键参数、图片路径、详情页 URL） |')
R.append('| `郑州中联收获_参数对照表_长表.csv` | 所有参数项拆成长表，便于透视/筛选 |')
R.append('| `products.json` | 产品结构化数据（features / specs / spec_tables / gallery_local / body_local / model / key_specs） |')
R.append('| `company.json` | 公司各栏目正文、段落、图片列表（4 个 500 栏目仅有 error） |')
R.append('| `lists.json` | 用户案例 / 视频中心 / 政策补贴 / 新闻动态 等列表条目 |')
R.append('| `assets_manifest.json` | 449 张已下载素材清单（含源 URL、角色、源产品） |')
R.append('| `brand_colors.json` | logo / banner / 全站图片高频色 |')
R.append('| `assets/` | 素材：products 产品主图、products_body 详情图、company 公司图与资质荣誉、site logo 与 banner |')
R.append('| `raw/` | 原始 HTML 缓存 |')
R.append('')
R.append('## 目录结构')
R.append('')
R.append('```')
R.append('zzzlsh_scrape/')
R.append('├─ 郑州中联收获_产品与公司资料.md   ← 先看这个')
R.append('├─ 郑州中联收获_产品目录.csv')
R.append('├─ 郑州中联收获_参数对照表_长表.csv')
R.append('├─ products.json  company.json  lists.json  assets_manifest.json  brand_colors.json')
R.append('├─ assets/')
R.append('│   ├─ site/        logo.png · banner_1~3.jpg')
R.append('│   ├─ products/<栏目slug>/<编号>_g1.jpg …')
R.append('│   ├─ products_body/<栏目slug>/<编号>_b1.jpg …')
R.append('│   └─ company/<栏目>/…')
R.append('└─ raw/            原始 HTML')
R.append('```')
R.append('')
R.append('## 统计')
R.append('')
R.append('- 产品详情 67 个（玉米收割机 18、谷物收割机 23、花生收获机 17、玉米籽粒收获机 3、大豆收割机 2、产品展示 2、青饲料收获机 1、辣椒收获机 1）')
R.append('- 有文字特点 67 款；有文字/表格参数 %d 款' % sum(1 for p in products if p['specs'] or p['spec_tables']))
R.append('- 素材 %d 张 / %.1f MB（另有 32 张原站 404 未下载）' % (len([m for m in manifest if 'file' in m]),
                                                         sum(m['bytes'] for m in manifest if 'file' in m) / 1e6))
R.append('- 品牌色：中联红 #FF1800、橙 #F98202、黄 #F9E902')
R.append('')
R.append('## 脚本（F:\\Claude\\Design\\zzzlsh_tools\\）')
R.append('')
R.append('- `crawl_zzzlsh.py` — 读 sitemap → 抓产品详情 67 页 + 公司栏目 → 解析 products.json / company.json')
R.append('- `crawl_lists.py` — 列表栏目分页抓取 → lists.json')
R.append('- `fetch_assets.py` — 下载图片 → assets/ + assets_manifest.json + brand_colors.json')
R.append('- `build_report.py` — 生成 md / csv / README（本文件）')
R.append('- `make_contact_sheet.py` — 生成产品总览图 PNG')
R.append('')

with open(OUT_README, 'w', encoding='utf-8') as f:
    f.write('\n'.join(R))

print('written:')
for x in (OUT_MD, OUT_CSV, OUT_SPEC, OUT_README):
    print('  %s  (%.1f KB)' % (x, os.path.getsize(x) / 1024))
