---
name: buff饰品折扣率分析
description: >-
  CS2/CSGO 饰品折扣率分析工具。从网易BUFF平台查询饰品的Steam售价、BUFF最低售价、BUFF最高求购价，
  按用户选择的公式计算折扣率（默认 BUFF最低售价 / Steam售价），由用户选择排序规则（升/降序）与输出数量，输出可视化数据
  （json / markdown / csv / 静态HTML，由用户选择）。
  适用于跨平台饰品价格对比、套利空间分析、折扣监控等场景。
  当用户提到 BUFF价格、Steam价格、饰品折扣率、武器箱折扣、CS2饰品对比、跨平台价格差异等关键词时触发。
agent_created: true
---

# BUFF 饰品折扣率分析

## 概述

从网易 BUFF 平台查询 CS2/CSGO 饰品的三组价格（Steam售价、BUFF最低售价、BUFF最高求购价），
按用户选择的公式计算折扣率，按用户选择的排序规则（升/降序）与输出数量输出可视化数据（json / markdown / csv / 静态HTML）。

实现按功能划分为 5 个脚本（位于 `scripts/`）：
- `login.py` — buff登录（Playwright 浏览器半自动登录）+ 独立 CLI
- `fetcher.py` — 数据抓取（BUFF，含 steam 售价人民币，源自 `goods_info.steam_price_cny`）
- `processor.py` — 数据处理（折扣率 / 过滤 / 排序 / 截断）
- `visualizer.py` — 数据可视化（多格式输出）
- `main.py` — 入口编排

## 参数

### 1. 登录认证（必需）

本 Skill 采用 Playwright 驱动浏览器登录获取 session cookie。两种方式：

**方式A：Playwright 浏览器登录（推荐）**

询问用户是否启动浏览器登录，运行 `scripts/login.py login`：
```bash
<C:\Users\Admin\.workbuddy\binaries\python\envs\default\Scripts\python.exe> scripts/login.py login
```
- 脚本打开 headed Chromium 并跳转至 BUFF 登录页
- 告知用户："浏览器已打开，请在浏览器中完成登录（账号/密码/验证码/滑块）"
- 脚本轮询检测 `session` cookie，登录成功后输出 JSON `{"success": true, "session": "..."}`
- 解析 JSON：`success=true` → 取 `session` 值，进入 Step 7 以 `--session` 运行 main.py；`success=false` → 显示 error，改用方式B

**方式B：session 手动兜底（回落方案）**

浏览器登录失败（超时/异常/无桌面环境）时使用。引导用户手动获取 session cookie：
1. 浏览器登录 buff.163.com
2. F12 → Application → Cookies → `https://buff.163.com`
3. 找到名为 `session` 的 cookie，复制其 Value

运行 `main.py` 时传 `--session`。

> 两种方式最终都由 `main.py --session "<SESSION>"` 接收。

### 2. 饰品类型（必需）

BUFF 平台支持的饰品类型（中文关键词）：

| 类型关键词 | 说明 | 类型关键词 | 说明 |
|-----------|------|-----------|------|
| 武器箱 | Weapon Case | 匕首 | Knives |
| 步枪 | Rifles (AK-47, AWP等) | 手套 | Gloves |
| 手枪 | Pistols | 微型冲锋枪 | SMGs |
| 霰弹枪 | Shotguns | 机枪 | Machine Guns |
| 音乐盒 | Music Kit | 工具 | Tools (钥匙等) |
| 印花 | Stickers | 探员 | Agents |

也可直接输入具体饰品名称作为搜索关键词（如 "AK-47"、"蝴蝶刀"、"梦魇"）。通过 `--type` 传入。

### 3. steam价格范围（可选）

按 **steam售价** 筛选饰品的价格区间，格式 `min-max`（人民币），例如 `0.5-100` 表示 ¥0.5 ~ ¥100。
通过 `--min-price` 与 `--max-price` 传入。未指定则不限制。

> steam 售价取自 BUFF 商品接口的 `goods_info.steam_price_cny`（人民币单位），非 Steam Community Market。

### 4. 排序方向与输出数量（可选）

- `--sort desc|asc`：折扣率排序方向，`desc` 降序（默认），`asc` 升序。
- `--limit <N>`：输出数量上限，默认 `0` 表示不限。截断在排序之后执行，故配合 `--sort` 可取「折扣最高/最低前 N」。

## 执行流程

### Step 1: 询问登录方式

使用 AskUserQuestion 询问用户选择登录方式：
- Playwright 浏览器登录（推荐）
- session 手动兜底（回落）

### Step 2: 获取 session

- 浏览器登录：运行 `scripts/login.py login` → 告知用户在浏览器中完成登录 → 解析 JSON 取 `session`
- session 手动兜底：引导用户从浏览器 F12 复制 session cookie

### Step 3: 询问 steam 价格范围

使用 AskUserQuestion 询问用户是否按 steam 售价筛选价格区间（可选）：
- 提供 min-max 格式（人民币），如 `0.5-100` 表示 ¥0.5 ~ ¥100
- 未指定则不限制

> steam 售价取自 BUFF 商品接口的 `goods_info.steam_price_cny`（人民币单位）。

### Step 4: 询问折扣率公式

使用 AskUserQuestion 询问用户选择折扣率公式（预设菜单，见下文「折扣率公式预设」），默认 `buff最低售价 / steam售价`。

### Step 5: 询问输出格式

使用 AskUserQuestion（多选）询问用户选择输出格式：json / markdown / csv / 静态HTML(table)。

### Step 6: 询问排序规则与输出数量

使用 AskUserQuestion 询问用户：
- 排序方向：降序（默认，折扣从高到低）/ 升序（折扣从低到高）
- 输出数量：默认不限，或指定前 N 条（配合排序可取「折扣最高/最低前 N」）

### Step 7: 运行 main.py

以 Step 2 获取的 session 作为认证参数，结合业务参数运行：
```bash
<C:\Users\Admin\.workbuddy\binaries\python\envs\default\Scripts\python.exe> scripts/main.py \
  --session "<SESSION>" \
  --type "<饰品类型>" \
  --min-price <最低steam价> \
  --max-price <最高steam价> \
  --formula <公式key> \
  --sort <desc|asc> \
  --limit <N> \
  --formats <json,md,csv,html 逗号分隔子集> \
  --output "<输出目录>"
```

脚本内部依次：① 抓取 BUFF（在售价/求购价/steam售价人民币）② 按所选公式算折扣率 ③ 按 steam 价格范围过滤 ④ 按排序方向（`--sort`）排序 ⑤ 按数量（`--limit`）截断 ⑥ 输出所选格式文件。

### Step 8: 展示结果

使用 `present_files` 展示生成的文件。

## 折扣率公式预设

通过 `--formula <key>` 传入，AskUserQuestion 询问时给出 label：

| key | 公式（label） | 说明 |
|-----|--------------|------|
| `sell_min_over_steam`（默认） | buff最低售价 / steam售价 | BUFF在售价相对Steam售价的折扣 |
| `buy_max_over_steam` | buff最高求购价 / steam售价 | BUFF求购价相对Steam售价的折扣 |
| `sell_min_over_buy_max` | buff最低售价 / buff最高求购价 | BUFF在售与求购价差比 |

## 输出格式

通过 `--formats` 传入逗号分隔子集（如 `json,html`），未指定默认 `html`：

| 格式 | 文件名 | 说明 |
|------|--------|------|
| json | <年月日时分>buff_discount.json | 含 meta 元信息 + results 数组 |
| md | <年月日时分>buff_discount.md | Markdown 表格 + 元信息头 |
| csv | <年月日时分>buff_discount.csv | UTF-8 with BOM，Excel 中文兼容 |
| html | <年月日时分>buff_discount.html | 静态 HTML table + 元信息头 |

## 输出字段

可视化数据按折扣率排序（默认降序，可由 `--sort` 切换升序），包含 5 列：

| 字段 | 列名 | 说明 |
|------|------|------|
| name_cn | 饰品名称 | 饰品中文名 |
| discount_rate | 折扣率 | 按所选公式计算 |
| steam_price_cny | steam售价(¥) | Steam 市场售价（人民币，源自 BUFF `goods_info.steam_price_cny`） |
| buff_sell_price | buff最低售价(¥) | BUFF 最低在售价（sell_min_price） |
| buff_buy_price | buff最高求购价(¥) | BUFF 最高求购价（buy_max_price） |

折扣率 > 100% 表示分子高于分母，存在对应套利/价差空间（语义随公式不同而不同）。

## 注意事项

- **Playwright 依赖**：登录需先 `pip install playwright`，再 `playwright install chromium`（下载约 150MB Chromium）；登录需 headed 桌面环境。
- **浏览器登录安全**：用户在本地浏览器内完成登录，凭证不经脚本/网络外发，不写入文件或日志，不在输出中回显。
- **BUFF API 限流**：频繁请求触发 429，脚本内置自动重试（间隔 3-5 秒）。
- **steam 售价来源**：取自 BUFF 商品接口的 `goods_info.steam_price_cny`（人民币），不再调用 Steam Community Market。
- **编码问题**：Windows 控制台默认 GBK，脚本已处理 UTF-8 输出。
- **CSRF Token**：BUFF API 需要 CSRF token，脚本自动从页面 cookie 获取。
- **sort_by 参数**：BUFF API 不支持 `sort_by=default`，会返回 "Invalid Argument"。
- **Session 有效期**：BUFF session cookie 有时效性，过期需重新登录。
