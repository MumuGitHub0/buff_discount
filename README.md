# BUFF 饰品折扣率分析

## Skill 描述

本项目实现了一个名为 **「buff饰品折扣率分析」** 的 Skill（详见 [SKILL.md](SKILL.md)）。

> CS2/CSGO 饰品折扣率分析工具。从网易 BUFF 平台查询饰品的 Steam 售价、BUFF 最低售价、BUFF 最高求购价，按用户选择的公式计算折扣率（默认 BUFF最低售价 / Steam售价），由用户选择排序规则（升/降序）与输出数量，输出可视化数据（json / markdown / csv / 静态HTML，由用户选择）。适用于跨平台饰品价格对比、套利空间分析、折扣监控等场景。当用户提到 BUFF价格、Steam价格、饰品折扣率、武器箱折扣、CS2饰品对比、跨平台价格差异等关键词时触发。

Skill 特性：

- **触发关键词**：BUFF价格、Steam价格、饰品折扣率、武器箱折扣、CS2饰品对比、跨平台价格差异等
- **交互式编排**：通过 AskUserQuestion 引导用户选择登录方式、价格范围、折扣率公式、输出格式、排序规则与输出数量
- **默认公式**：BUFF最低售价 / Steam售价（`sell_min_over_steam`）
- **默认输出格式**：静态 HTML（`html`）
- **默认排序**：降序（`desc`，折扣从高到低）

## 项目简介

从网易 BUFF 平台查询 CS2/CSGO 饰品的 Steam 售价、BUFF 最低售价、BUFF 最高求购价，按所选公式计算折扣率，支持排序、截断与多格式可视化输出（json / markdown / csv / 静态 HTML）。适用于跨平台饰品价格对比、套利空间分析、折扣监控等场景。

## 目录结构

```
buff-skin-discount/
├── scripts/
│   ├── login.py        # BUFF 登录（Playwright 浏览器半自动登录）+ 独立 CLI
│   ├── fetcher.py      # 数据抓取（BUFF，含 steam 售价人民币）
│   ├── processor.py    # 数据处理（折扣率 / 过滤 / 排序 / 截断）
│   ├── visualizer.py   # 数据可视化（多格式输出）
│   └── main.py         # 入口编排脚本
├── references/
│   └── buff_api.md     # BUFF API 参考文档
├── requirements.txt    # Python 依赖
└── SKILL.md            # Skill 描述文件
```

## 环境要求

- Python 3.8+
- 依赖：`requests`、`playwright`
- Playwright 浏览器内核：Chromium（首次需安装）

## 安装

```bash
pip install -r requirements.txt
playwright install chromium
```

## 登录认证

BUFF 的账户密码、手机号验证码接口存在加密且经验证无效，无法通过 HTTP 请求直接登录。本项目采用 **Playwright 驱动浏览器手动登录** 方式获取 session cookie，凭证不外发、不落盘。

**方式 A：Playwright 浏览器登录（推荐）**

```bash
python scripts/login.py login
```

- 脚本打开 headed Chromium 并跳转至 BUFF 登录页
- 用户在浏览器中完成登录（账号 / 密码 / 验证码 / 滑块）
- 脚本轮询检测 `session` cookie，成功后输出 JSON `{"success": true, "session": "..."}`

**方式 B：session 手动兜底（回落方案）**

浏览器登录失败时使用：

1. 浏览器登录 buff.163.com
2. F12 → Application → Cookies → `https://buff.163.com`
3. 找到名为 `session` 的 cookie，复制其 Value

> 两种方式最终都由 `main.py --session "<SESSION>"` 接收。

## 使用方式

```bash
python scripts/main.py \
  --session "<SESSION>" \
  --type "<饰品类型>" \
  --min-price <最低steam价> \
  --max-price <最高steam价> \
  --formula <公式key> \
  --sort <desc|asc> \
  --limit <N> \
  --formats <json,md,csv,html> \
  --output "<输出目录>"
```

### 参数说明

| 参数 | 必需 | 默认 | 说明 |
|------|------|------|------|
| `--session` | 是 | - | BUFF session cookie 值 |
| `--type` | 是 | - | 饰品类型或搜索关键词（如 武器箱、AK-47、蝴蝶刀） |
| `--min-price` | 否 | - | steam 最低价格筛选（人民币） |
| `--max-price` | 否 | - | steam 最高价格筛选（人民币） |
| `--formula` | 否 | `sell_min_over_steam` | 折扣率公式 key |
| `--sort` | 否 | `desc` | 折扣率排序方向：`desc` 降序 / `asc` 升序 |
| `--limit` | 否 | `0` | 输出数量上限，`0` 表示不限 |
| `--formats` | 否 | `html` | 输出格式，逗号分隔子集 |
| `--output` | 否 | `.` | 输出目录 |

### 饰品类型示例

| 类型关键词 | 说明 | 类型关键词 | 说明 |
|-----------|------|-----------|------|
| 武器箱 | Weapon Case | 匕首 | Knives |
| 步枪 | Rifles (AK-47, AWP 等) | 手套 | Gloves |
| 手枪 | Pistols | 微型冲锋枪 | SMGs |
| 霰弹枪 | Shotguns | 机枪 | Machine Guns |
| 音乐盒 | Music Kit | 工具 | Tools (钥匙等) |
| 印花 | Stickers | 探员 | Agents |

也可直接输入具体饰品名称作为搜索关键词（如 "AK-47"、"蝴蝶刀"、"梦魇"）。

## 折扣率公式预设

通过 `--formula <key>` 指定：

| key | 公式 | 说明 |
|-----|------|------|
| `sell_min_over_steam`（默认） | buff最低售价 / steam售价 | BUFF 在售价相对 Steam 售价的折扣 |
| `buy_max_over_steam` | buff最高求购价 / steam售价 | BUFF 求购价相对 Steam 售价的折扣 |
| `sell_min_over_buy_max` | buff最低售价 / buff最高求购价 | BUFF 在售与求购价差比 |

折扣率 > 100% 表示分子高于分母，存在对应套利 / 价差空间（语义随公式不同而不同）。

## 输出格式

通过 `--formats` 传入逗号分隔子集（如 `json,html`），未指定默认 `html`：

| 格式 | 文件名 | 说明 |
|------|--------|------|
| json | `<年月日时分>buff_discount.json` | 含 meta 元信息 + results 数组 |
| md | `<年月日时分>buff_discount.md` | Markdown 表格 + 元信息头 |
| csv | `<年月日时分>buff_discount.csv` | UTF-8 with BOM，Excel 中文兼容 |
| html | `<年月日时分>buff_discount.html` | 静态 HTML table + 元信息头 |

### 输出字段

可视化数据按折扣率排序（默认降序，可由 `--sort` 切换升序），包含 5 列：

| 字段 | 列名 | 说明 |
|------|------|------|
| name_cn | 饰品名称 | 饰品中文名 |
| discount_rate | 折扣率 | 按所选公式计算 |
| steam_price_cny | steam售价(¥) | 源自 BUFF `goods_info.steam_price_cny` |
| buff_sell_price | buff最低售价(¥) | BUFF 最低在售价（sell_min_price） |
| buff_buy_price | buff最高求购价(¥) | BUFF 最高求购价（buy_max_price） |

## 示例

获取武器箱折扣最高的前 20 条，输出 HTML 与 JSON：

```bash
python scripts/main.py \
  --session "1-abcdef-1234567890" \
  --type "武器箱" \
  --formula sell_min_over_steam \
  --sort desc \
  --limit 20 \
  --formats html,json \
  --output "./output"
```

筛选 ¥0.5 ~ ¥100 区间内的步枪，折扣从低到高排序：

```bash
python scripts/main.py \
  --session "1-abcdef-1234567890" \
  --type "步枪" \
  --min-price 0.5 \
  --max-price 100 \
  --sort asc \
  --formats md
```

## 处理流程

脚本内部依次执行：

1. **抓取**：调用 BUFF 接口获取在售价 / 求购价 / steam 售价（人民币）
2. **计算**：按所选公式计算折扣率
3. **过滤**：按 steam 价格范围筛选
4. **排序**：按折扣率升 / 降序排列
5. **截断**：按 `--limit` 取前 N 条（截断在排序之后执行）
6. **输出**：渲染为所选格式文件

## 注意事项

- **Steam 售价来源**：必须使用 BUFF 接口返回的人民币单位（`goods_info.steam_price_cny`），禁止从 Steam Market API 抓取。
- **Playwright 依赖**：登录需先 `pip install playwright`，再 `playwright install chromium`（下载约 150MB Chromium）；登录需 headed 桌面环境。
- **浏览器登录安全**：用户在本地浏览器内完成登录，凭证不经脚本 / 网络外发，不写入文件或日志，不在输出中回显。
- **BUFF API 限流**：频繁请求触发 429，脚本内置自动重试（间隔 3-5 秒）。
- **CSRF Token**：BUFF API 需要 CSRF token，脚本自动从页面 cookie 获取。
- **Session 有效期**：BUFF session cookie 有时效性，过期需重新登录。
- **编码问题**：Windows 控制台默认 GBK，脚本已处理 UTF-8 输出。
- **Markdown 输出**：所有单元格内容转义 `|` 为 `\|`，防止表格格式异常。

## 许可证

本项目仅供学习与个人使用，请遵守 BUFF 平台相关服务条款。
