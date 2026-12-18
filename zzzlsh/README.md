# zzzlsh — 郑州中联收获机械有限公司 官网资料与名片工程

本目录是 [zzzlsh.com](https://www.zzzlsh.com/) 官网公开资料的抓取整理，以及基于该资料制作的销售名片设计工程。

- **数据来源**：https://www.zzzlsh.com/
- **整理日期**：2026-12-18
- **素材规模**：449 张图片 / 约 149 MB（另有 32 张原站已 404 未下载）
- **品牌色**：中联红 `#FF1800` · 橙 `#F98202` · 黄 `#F9E902`
- **产品**：67 款（玉米收割机、谷物收割机、花生收获机、玉米籽粒收获机、大豆收割机、青饲料收获机、辣椒收获机等）

## 目录结构

```
zzzlsh/
├─ README.md                本索引
├─ zzzlsh_scrape/           官网抓取资料（约 152 MB，566 个文件）
├─ zzzlsh_tools/            采集与整理脚本（5 个 Python 文件）
└─ zzzlsh_card/             名片设计工程（约 47 MB，51 个文件）
```

### 1. `zzzlsh_scrape/` — 官网抓取资料

从 sitemap 出发抓取的页面、结构化数据与全部图片素材。

| 路径 | 说明 |
|---|---|
| `郑州中联收获_产品与公司资料.md` | 主报告：公司概况、产品体系、67 款产品详情、素材索引（建议先看） |
| `郑州中联收获_产品目录.csv` | 67 款产品一行一条（型号、关键参数、图片路径、详情页 URL） |
| `郑州中联收获_参数对照表_长表.csv` | 全部参数项拆分成长表，便于透视 / 筛选 |
| `郑州中联收获_产品总览图.png` | 67 款产品主图拼成的总览图（2060×4070） |
| `products.json` | 产品结构化数据（features / specs / spec_tables / 图库 / 正文） |
| `company.json` | 公司各栏目正文、段落、图片列表 |
| `lists.json` | 用户案例 / 视频中心 / 政策补贴 / 新闻动态等列表条目 |
| `assets_manifest.json` | 449 张已下载素材清单（源 URL、角色、所属产品） |
| `brand_colors.json` | logo / banner / 全站图片高频色 |
| `assets/site/` | 官网 logo 与轮播 banner（4 张） |
| `assets/products/` | 产品主图，按栏目 slug 分目录（271 张） |
| `assets/products_body/` | 产品详情页正文配图（77 张） |
| `assets/company/` | 公司简介、资质荣誉、企业动态等栏目配图（97 张） |
| `raw/` | 原始 HTML 缓存（104 个页面：67 个产品详情页 `p_<slug>_<id>.html` + 37 个栏目列表 / 分页） |
| `home.html` / `p199.html` | 官网首页与一个额外产品页的原始 HTML（位于目录根） |

更多说明见 `zzzlsh_scrape/README.md`。

### 2. `zzzlsh_tools/` — 采集与整理脚本

| 文件 | 说明 |
|---|---|
| `crawl_zzzlsh.py` | 读 sitemap → 抓取 67 个产品详情页与公司栏目 → 解析 `products.json` / `company.json` |
| `crawl_lists.py` | 列表栏目分页抓取（用户案例 / 视频 / 新闻 / 政策补贴）→ `lists.json` |
| `fetch_assets.py` | 下载图片 → `assets/`，生成 `assets_manifest.json` 与 `brand_colors.json` |
| `build_report.py` | 生成 Markdown 资料、产品目录 CSV、参数长表 CSV 与抓取目录的 README |
| `make_contact_sheet.py` | 拼接 67 款产品主图，生成产品总览图 PNG |

> 脚本中的路径为采集时的原始绝对路径（`F:\Claude\Design\zzzlsh_*`），在本仓库内复跑前需按实际目录调整。

### 3. `zzzlsh_card/` — 名片设计工程

基于抓取资料制作的销售名片设计，成品尺寸 90 × 54 mm、300 dpi，定稿方案为「墨金 · 烫金」。方案 A 已重新排版：正面加入 4YZ-4B1 玉米收获机产品图，并新增作品集展示图与 `final/源文件说明.md`。

| 路径 | 说明 |
|---|---|
| `final/中联收获名片_墨金_正面.psd` / `_背面.psd` | 定稿分层 PSD（真文字层，正面含 4YZ-4B1 农机智能对象），同目录附同名 PNG |
| `final/中联收获名片_墨金_展示图.png` / `_展示图_农机场景版.png` | 作品集展示图（2400 × 1560）：正反面 + 配色 / 字体 / 源文件说明 |
| `final/源文件说明.md` | 定稿源文件说明：图层结构、改法、印刷工艺建议、重新生成脚本 |
| `product/harvester_4YZ-4B1.png` | 从官网产品图（页面 1387）抠出的农机透明底图（649 × 508） |
| `concepts/` | A / B / C 三套方案的概念图（正反面 PNG）、展示板 `board_A~C.png`、`board_A_final.png` 与 `overview_ABC.jpg` |
| `bg/` | 三套方案的背景图生成结果（`a_bg` / `b_bg` / `c_bg` + 生成日志） |
| `brand/` | 由官网 logo 派生的各色系 logo 变体（彩色 / 金色 / 白色）、字标与 Z 图形 |
| `_layers/` | 定稿 PSD 使用的图形层素材（背景、金色 logo、边框、二维码占位等） |
| `cardlib.py` | 名片绘制公共工具（毫米坐标、字体、字距、渐变、发光、二维码占位） |
| `brand_assets.py` | 从官网 logo 派生各色系 logo 变体 → `brand/` |
| `concepts.py` | 生成 A / B / C 三套概念图与展示板 → `concepts/` |
| `cutout_harvester.py` | 从官网白底产品图抠出 4YZ-4B1 农机 → `product/` |
| `build_final.py` | 生成定稿图形层 → 经 Photoshop（COM）合成真文字层 PSD → 导出 PNG → `final/` |
| `make_display.py` | 生成作品集展示图（干净版 / 农机场景版）→ `final/` |

