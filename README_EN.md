# BUFF Skin Discount Analyzer

## Skill Description

This project implements a Skill named **"buff饰品折扣率分析"** (BUFF Skin Discount Analysis) — see [SKILL.md](SKILL.md) for details.

> A CS2/CSGO skin discount rate analysis tool. Queries the Steam price, BUFF lowest sell price, and BUFF highest buy price of skins from the NetEase BUFF platform, calculates the discount rate using a user-selected formula (default: BUFF lowest sell price / Steam price), allows the user to choose sorting rules (ascending/descending) and output quantity, and outputs visualization data (json / markdown / csv / static HTML, user-selectable). Suitable for cross-platform price comparison, arbitrage opportunity analysis, and discount monitoring. Triggered when users mention keywords such as BUFF price, Steam price, skin discount rate, weapon case discount, CS2 skin comparison, cross-platform price difference, etc.

Skill features:

- **Trigger keywords**: BUFF price, Steam price, skin discount rate, weapon case discount, CS2 skin comparison, cross-platform price difference, etc.
- **Interactive orchestration**: Guides the user through login method, price range, discount formula, output format, sort order, and output quantity via AskUserQuestion
- **Default formula**: BUFF lowest sell price / Steam price (`sell_min_over_steam`)
- **Default output format**: Static HTML (`html`)
- **Default sort order**: Descending (`desc`, discount from high to low)

## Overview

Queries Steam price (CNY), BUFF lowest sell price, and BUFF highest buy price for CS2/CSGO skins from the NetEase BUFF platform, calculates discount rates using selectable formulas, and supports sorting, truncation, and multi-format visualization output (json / markdown / csv / static HTML). Suitable for cross-platform price comparison, arbitrage opportunity analysis, and discount monitoring.

## Directory Structure

```
buff-skin-discount/
├── scripts/
│   ├── login.py        # BUFF login (Playwright semi-automated browser login) + standalone CLI
│   ├── fetcher.py      # Data fetching (BUFF, includes Steam price in CNY)
│   ├── processor.py    # Data processing (discount rate / filter / sort / truncate)
│   ├── visualizer.py   # Data visualization (multi-format output)
│   └── main.py         # Entry orchestration script
├── references/
│   └── buff_api.md     # BUFF API reference documentation
├── requirements.txt    # Python dependencies
└── SKILL.md            # Skill descriptor file
```

## Requirements

- Python 3.8+
- Dependencies: `requests`, `playwright`
- Playwright browser kernel: Chromium (must be installed on first run)

## Installation

```bash
pip install -r requirements.txt
playwright install chromium
```

## Authentication

BUFF's account-password and phone-verification-code interfaces are encrypted and verified to be invalid; direct HTTP login is not possible. This project uses **Playwright-driven manual browser login** to obtain the session cookie. Credentials are never transmitted externally or persisted to disk.

**Option A: Playwright Browser Login (Recommended)**

```bash
python scripts/login.py login
```

- The script opens a headed Chromium and navigates to the BUFF login page
- The user completes login in the browser (account / password / captcha / slider)
- The script polls for the `session` cookie and outputs JSON `{"success": true, "session": "..."}` on success

**Option B: Manual Session Fallback**

Use when browser login fails:

1. Log in to buff.163.com in a browser
2. F12 → Application → Cookies → `https://buff.163.com`
3. Find the cookie named `session` and copy its Value

> Both options ultimately pass the value to `main.py --session "<SESSION>"`.

## Usage

```bash
python scripts/main.py \
  --session "<SESSION>" \
  --type "<item_type>" \
  --min-price <min_steam_price> \
  --max-price <max_steam_price> \
  --formula <formula_key> \
  --sort <desc|asc> \
  --limit <N> \
  --formats <json,md,csv,html> \
  --output "<output_dir>"
```

### Parameter Reference

| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `--session` | Yes | - | BUFF session cookie value |
| `--type` | Yes | - | Item type or search keyword (e.g. Weapon Case, AK-47, Karambit) |
| `--min-price` | No | - | Minimum Steam price filter (CNY) |
| `--max-price` | No | - | Maximum Steam price filter (CNY) |
| `--formula` | No | `sell_min_over_steam` | Discount rate formula key |
| `--sort` | No | `desc` | Discount rate sort order: `desc` descending / `asc` ascending |
| `--limit` | No | `0` | Output count limit, `0` means unlimited |
| `--formats` | No | `html` | Output formats, comma-separated subset |
| `--output` | No | `.` | Output directory |

### Item Type Examples

| Keyword | Description | Keyword | Description |
|---------|-------------|---------|-------------|
| 武器箱 | Weapon Case | 匕首 | Knives |
| 步枪 | Rifles (AK-47, AWP, etc.) | 手套 | Gloves |
| 手枪 | Pistols | 微型冲锋枪 | SMGs |
| 霰弹枪 | Shotguns | 机枪 | Machine Guns |
| 音乐盒 | Music Kit | 工具 | Tools (keys, etc.) |
| 印花 | Stickers | 探员 | Agents |

You can also enter a specific item name directly as a search keyword (e.g. "AK-47", "蝴蝶刀", "梦魇").

## Discount Rate Formula Presets

Specified via `--formula <key>`:

| key | Formula | Description |
|-----|---------|-------------|
| `sell_min_over_steam` (default) | BUFF lowest sell price / Steam price | Discount of BUFF sell price relative to Steam price |
| `buy_max_over_steam` | BUFF highest buy price / Steam price | Discount of BUFF buy price relative to Steam price |
| `sell_min_over_buy_max` | BUFF lowest sell price / BUFF highest buy price | Spread ratio between BUFF sell and buy prices |

A discount rate > 100% means the numerator exceeds the denominator, indicating a corresponding arbitrage / spread opportunity (semantics depend on the chosen formula).

## Output Formats

Passed via `--formats` as a comma-separated subset (e.g. `json,html`); defaults to `html` if omitted:

| Format | Filename | Description |
|--------|----------|-------------|
| json | `<YYYYMMDDHHMM>buff_discount.json` | Contains meta info + results array |
| md | `<YYYYMMDDHHMM>buff_discount.md` | Markdown table + meta header |
| csv | `<YYYYMMDDHHMM>buff_discount.csv` | UTF-8 with BOM, Excel-compatible for Chinese |
| html | `<YYYYMMDDHHMM>buff_discount.html` | Static HTML table + meta header |

### Output Fields

Visualization data is sorted by discount rate (descending by default, switchable to ascending via `--sort`), containing 5 columns:

| Field | Column | Description |
|-------|--------|-------------|
| name_cn | Item Name | Item Chinese name |
| discount_rate | Discount Rate | Calculated by the chosen formula |
| steam_price_cny | Steam Price (¥) | Sourced from BUFF `goods_info.steam_price_cny` |
| buff_sell_price | BUFF Lowest Sell (¥) | BUFF lowest sell price (sell_min_price) |
| buff_buy_price | BUFF Highest Buy (¥) | BUFF highest buy price (buy_max_price) |

## Examples

Get the top 20 weapon cases by discount, output HTML and JSON:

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

Filter rifles in the ¥0.5 ~ ¥100 range, sorted ascending by discount:

```bash
python scripts/main.py \
  --session "1-abcdef-1234567890" \
  --type "步枪" \
  --min-price 0.5 \
  --max-price 100 \
  --sort asc \
  --formats md
```

## Processing Flow

The script executes the following steps in order:

1. **Fetch**: Call the BUFF API to get sell price / buy price / Steam price (CNY)
2. **Calculate**: Compute discount rate using the chosen formula
3. **Filter**: Filter by Steam price range
4. **Sort**: Sort by discount rate ascending / descending
5. **Truncate**: Take the top N entries via `--limit` (truncation is applied after sorting)
6. **Output**: Render to the selected format files

## Notes

- **Steam Price Source**: Must use the CNY value returned by the BUFF interface (`goods_info.steam_price_cny`); fetching from the Steam Market API is prohibited.
- **Playwright Dependency**: Login requires `pip install playwright` followed by `playwright install chromium` (downloads ~150MB Chromium); login requires a headed desktop environment.
- **Browser Login Security**: Users complete login in the local browser; credentials are not transmitted externally by the script, not written to files or logs, and not echoed in output.
- **BUFF API Rate Limiting**: Frequent requests trigger HTTP 429; the script has built-in automatic retry (3-5 second intervals).
- **CSRF Token**: The BUFF API requires a CSRF token, which the script automatically retrieves from the page cookies.
- **Session Validity**: The BUFF session cookie has a limited lifetime; re-login is required after expiration.
- **Encoding Issues**: The Windows console defaults to GBK; the script handles UTF-8 output.
- **Markdown Output**: All cell content escapes `|` as `\|` to prevent table formatting issues.

## License

This project is for learning and personal use only. Please comply with the BUFF platform's terms of service.
