# BUFF API 参考文档

## 基础信息

- **Base URL**: `https://buff.163.com`
- **认证方式**: Cookie 中的 `session` 字段 + CSRF token
- **Game 参数**: `csgo` (CS2/CSGO 通用)

---

## 登录

本 Skill 内置 `login.py` 登录模块，采用 Playwright 浏览器半自动登录。

### Playwright 浏览器登录

驱动自带 Chromium 半自动登录：

1. 打开 `https://buff.163.com/account/login`
2. 用户在浏览器中自行完成登录（账号 / 密码 / 验证码 / 滑块，页面自身 JS 处理加密）
3. 脚本轮询 `context.cookies()`，检测到 `session` cookie 即视为登录成功
4. 输出 JSON `{"success": true, "session": "..."}`

> 不预填凭证，用户全程手动登录；核心 session 抓取逻辑不依赖任何 DOM 选择器。

### 登录工具使用

```bash
# Playwright 浏览器登录（用户在浏览器中完成登录，脚本自动捕获 session）
python login.py login [--timeout <秒>] [--headless]
```

所有命令输出标准 JSON: `{"success": true/false, "session": "...", "error": "..."}`

### 安全注意事项

- 用户在本地浏览器内完成登录，凭证不经脚本/网络外发
- 不写入任何日志或文件
- 不在控制台输出中回显明文密码

---

## 商品查询 API

- **Base URL**: `https://buff.163.com/api/market/goods`

## 请求参数

| 参数 | 必需 | 说明 |
|------|------|------|
| game | 是 | 游戏类型，固定为 `csgo` |
| page_num | 是 | 页码，从 1 开始 |
| page_size | 否 | 每页数量，默认 80，最大 80 |
| search | 否 | 搜索关键词（中文），如 "武器箱"、"AK-47" |

### 不支持的参数

- `sort_by=default` — 会返回 `{"code": "Invalid Argument", "error": "Not a valid choice"}`
- `sort_by=price` — 可用但不会过滤武器箱类型
- `category` — 部分值可用但行为不稳定

## 响应结构

```json
{
  "code": "OK",
  "error": "",
  "data": {
    "total_count": 470,
    "total_page": 6,
    "items": [
      {
        "appid": 730,
        "game": "csgo",
        "id": 12345,
        "name": "千瓦武器箱",
        "market_hash_name": "Kilowatt Case",
        "steam_market_url": "https://steamcommunity.com/market/listings/730/Kilowatt%20Case",
        "sell_reference_price": "1.16",
        "sell_min_price": "1.16",
        "buy_max_price": "1.1",
        "sell_num": 38583,
        "buy_num": 10953,
        "transacted_num": 123456,
        "goods_info": { ... },
        "quick_price": "1.16",
        "market_min_price": "1.1",
        "short_name": "千瓦",
        ...
      }
    ]
  }
}
```

## 关键字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| name | string | 饰品中文名 |
| market_hash_name | string | Steam 市场英文名（跨平台匹配键） |
| sell_min_price | string | BUFF 最低在售价（人民币） |
| buy_max_price | string | BUFF 最高求购价（人民币） |
| sell_num | int | BUFF 在售数量 |
| buy_num | int | BUFF 求购数量 |
| steam_market_url | string | Steam 市场链接 |
| goods_info | object | 饰品详细信息（品质、标签等） |
| goods_info.steam_price_cny | string | Steam 市场售价（人民币，本 Skill 折扣率计算所用 steam 售价） |
| goods_info.steam_price | string | Steam 市场售价（美元，仅供参考） |

## 认证流程

1. 设置 `session` cookie: `session.cookies.set("session", SESSION_VALUE, domain=".buff.163.com")`
2. 访问 BUFF 主页获取 `csrf_token` cookie
3. 在后续 API 请求头中添加:
   - `X-CSRFToken: <csrf_token>`
   - `X-Requested-With: XMLHttpRequest`
   - `Referer: https://buff.163.com/market/csgo`

## 限流处理

- HTTP 429 表示请求过于频繁
- 建议请求间隔 1-2 秒
- 遇到 429 时等待 5 秒后重试，最多重试 5 次

## 常见错误

| 错误码 | 原因 | 解决方案 |
|--------|------|---------|
| Login Required | session 无效或过期 | 重新获取 session cookie |
| Invalid Argument | 参数值不被接受 | 检查 sort_by、category 等参数 |
| HTTP 429 | 请求频率过高 | 增加请求间隔，自动重试 |

> 注：steam 售价直接取自本接口返回的 `goods_info.steam_price_cny`（人民币），本 Skill 不再调用 Steam Community Market API。
