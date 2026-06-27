# -*- coding: utf-8 -*-
"""
BUFF 饰品折扣率分析 — 入口脚本
=============================
编排流程：认证 → 抓取(BUFF，含 steam 售价) → 处理(算折扣率/过滤/排序/截断) → 可视化(输出多格式)。

用法:
  # 先用 login.py（Playwright 浏览器登录）获取 session
  python login.py login

  # 再以 --session 运行
  python main.py --session <SESSION> --type <类型> [--min-price <MIN>] [--max-price <MAX>] [--formula <KEY>] [--sort desc|asc] [--limit <N>] [--formats json,html] [--output <DIR>]
"""
import sys
import os
import argparse
from datetime import datetime

_script_dir = os.path.dirname(os.path.abspath(__file__))
if _script_dir not in sys.path:
    sys.path.insert(0, _script_dir)

from fetcher import fetch_buff_prices
from processor import process, FORMULAS, DEFAULT_FORMULA
from visualizer import render, VALID_FORMATS

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')


def resolve_session(args):
    """解析认证信息，返回 session cookie。

    登录由 scripts/login.py（Playwright 浏览器登录）独立完成，本脚本仅消费 --session。
    """
    if args.session:
        return args.session
    print("ERROR: 缺少 session。请先运行: python scripts/login.py login 获取 session（浏览器登录），或手动从浏览器 F12 复制 session cookie，再以 --session 传入。")
    return None


def main():
    parser = argparse.ArgumentParser(description="BUFF饰品折扣率分析")

    auth_group = parser.add_argument_group("认证方式")
    auth_group.add_argument("--session", default=None, help="BUFF session cookie 值（由 login.py 获取或手动复制）")

    parser.add_argument("--type", required=True, help="饰品类型/搜索关键词 (如: 武器箱, AK-47, 蝴蝶刀)")
    parser.add_argument("--min-price", type=float, default=None, help="steam最低价格筛选 (人民币)")
    parser.add_argument("--max-price", type=float, default=None, help="steam最高价格筛选 (人民币)")
    parser.add_argument("--formula", default=DEFAULT_FORMULA, choices=list(FORMULAS.keys()),
                        help=f"折扣率公式 (默认 {DEFAULT_FORMULA})")
    parser.add_argument("--sort", default="desc", choices=["desc", "asc"],
                        help="折扣率排序方向: desc=降序(默认), asc=升序")
    parser.add_argument("--limit", type=int, default=0,
                        help="输出数量上限 (0=不限, 默认 0)")
    parser.add_argument("--formats", default="html", help="输出格式，逗号分隔 (json,md,csv,html; 默认 html)")
    parser.add_argument("--output", default=".", help="输出目录")

    args = parser.parse_args()

    session = resolve_session(args)
    if not session:
        sys.exit(1)

    # 解析输出格式
    formats = [f.strip().lower() for f in args.formats.split(",") if f.strip()]
    formats = [f for f in formats if f in VALID_FORMATS]
    if not formats:
        formats = ["html"]

    formula_key = args.formula if args.formula in FORMULAS else DEFAULT_FORMULA
    formula_label = FORMULAS[formula_key]["label"]

    search_type = args.type
    fetch_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ===== Step 1: Fetch BUFF prices (含 steam 售价) =====
    print("=" * 70)
    print(f"STEP 1: Fetching BUFF prices for '{search_type}'...")
    print("=" * 70)
    buff_items = fetch_buff_prices(session, search_type)
    if buff_items is None:
        print("\nERROR: BUFF session is invalid. Please provide a valid session cookie.")
        sys.exit(1)
    print(f"\nTotal BUFF items: {len(buff_items)}")

    # ===== Step 2: Process =====
    print("\n" + "=" * 70)
    print(f"STEP 2: Processing (formula={formula_label}, sort={args.sort}, limit={args.limit if args.limit > 0 else 'all'})...")
    print("=" * 70)
    results = process(buff_items, formula_key, args.min_price, args.max_price, args.sort, args.limit)
    print(f"Result items: {len(results)}")

    # ===== Step 3: Console preview =====
    print("\n" + "=" * 100)
    print(f"RESULTS (sorted by discount rate {args.sort.upper()}) — formula: {formula_label}")
    print("=" * 100)
    print(f"\n{'#':<4} {'名称':<24} {'Steam(¥)':<10} {'BUFF最低':<10} {'BUFF求购':<10} {'折扣率':<10}")
    print("-" * 80)
    for i, r in enumerate(results):
        print(f"{i+1:<4} {r['name_cn']:<24} {r['steam_price_cny']:<10.2f} "
              f"{r['buff_sell_price']:<10.2f} {r['buff_buy_price']:<10.2f} {r['discount_rate']:<10.2%}")

    # ===== Step 4: Render =====
    meta = {
        "fetch_time": fetch_time,
        "item_type": search_type,
        "formula": formula_key,
        "formula_label": formula_label,
        "price_range": {"min": args.min_price, "max": args.max_price},
        "sort_order": args.sort,
        "limit": args.limit if args.limit > 0 else None,
        "total": len(results),
    }
    output_dir = args.output
    paths = render(results, meta, formats, output_dir)

    print(f"\nGenerated files:")
    for p in paths:
        print(f"  - {p}")

    print(f"\n{'=' * 70}")
    print("Summary:")
    print(f"  BUFF items:   {len(buff_items)}")
    print(f"  Results:      {len(results)}")
    print(f"  Formula:      {formula_label}")
    print(f"  Sort:         {args.sort}")
    print(f"  Limit:        {args.limit if args.limit > 0 else 'all'}")
    print(f"  Formats:      {', '.join(formats)}")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    main()
