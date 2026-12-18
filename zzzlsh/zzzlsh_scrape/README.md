# zzzlsh.com 抓取数据说明（郑州中联收获机械有限公司）

抓取时间：2026-12-18　来源：https://www.zzzlsh.com/

## 文件

| 文件 | 说明 |
|---|---|
| `郑州中联收获_产品与公司资料.md` | 主报告：公司概况、产品体系、67 款产品详情、内容素材、素材索引 |
| `郑州中联收获_产品总览图.png` | 67 款产品主图拼成的总览图（按栏目分组，2060×4070） |
| `郑州中联收获_产品目录.csv` | 67 条产品一行一条（型号、关键参数、图片路径、详情页 URL） |
| `郑州中联收获_参数对照表_长表.csv` | 所有参数项拆成长表，便于透视/筛选 |
| `products.json` | 产品结构化数据（features / specs / spec_tables / gallery_local / body_local / model / key_specs） |
| `company.json` | 公司各栏目正文、段落、图片列表（4 个 500 栏目仅有 error） |
| `lists.json` | 用户案例 / 视频中心 / 政策补贴 / 新闻动态 等列表条目 |
| `assets_manifest.json` | 449 张已下载素材清单（含源 URL、角色、源产品） |
| `brand_colors.json` | logo / banner / 全站图片高频色 |
| `assets/` | 素材：products 产品主图、products_body 详情图、company 公司图与资质荣誉、site logo 与 banner |
| `raw/` | 原始 HTML 缓存 |

## 目录结构

```
zzzlsh_scrape/
├─ 郑州中联收获_产品与公司资料.md   ← 先看这个
├─ 郑州中联收获_产品目录.csv
├─ 郑州中联收获_参数对照表_长表.csv
├─ products.json  company.json  lists.json  assets_manifest.json  brand_colors.json
├─ assets/
│   ├─ site/        logo.png · banner_1~3.jpg
│   ├─ products/<栏目slug>/<编号>_g1.jpg …
│   ├─ products_body/<栏目slug>/<编号>_b1.jpg …
│   └─ company/<栏目>/…
└─ raw/            原始 HTML
```

## 统计

- 产品详情 67 个（玉米收割机 18、谷物收割机 23、花生收获机 17、玉米籽粒收获机 3、大豆收割机 2、产品展示 2、青饲料收获机 1、辣椒收获机 1）
- 有文字特点 67 款；有文字/表格参数 30 款
- 素材 449 张 / 149.4 MB（另有 32 张原站 404 未下载）
- 品牌色：中联红 #FF1800、橙 #F98202、黄 #F9E902

## 脚本（F:\Claude\Design\zzzlsh_tools\）

- `crawl_zzzlsh.py` — 读 sitemap → 抓产品详情 67 页 + 公司栏目 → 解析 products.json / company.json
- `crawl_lists.py` — 列表栏目分页抓取 → lists.json
- `fetch_assets.py` — 下载图片 → assets/ + assets_manifest.json + brand_colors.json
- `build_report.py` — 生成 md / csv / README（本文件）
- `make_contact_sheet.py` — 生成产品总览图 PNG
