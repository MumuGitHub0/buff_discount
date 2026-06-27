# -*- coding: utf-8 -*-
"""
数据抓取模块（数据抓取）
======================
从网易 BUFF 平台抓取饰品价格（含 Steam 售价人民币，源自 BUFF 的 goods_info.steam_price_cny）。

  - fetch_buff_prices(session_cookie, search_keyword): 查询 BUFF 在售价/求购价/steam售价(人民币)

价格范围筛选不在此模块执行——改由 processor 按 steam 售价过滤，以保证筛选基准统一。
"""
import requests
import time


def fetch_buff_prices(session_cookie, search_keyword):
    """Fetch BUFF prices for items matching the search keyword.

    Returns dict keyed by market_hash_name; each value contains name_cn, market_hash_name,
    sell_min_price, buy_max_price, steam_price_cny (人民币，源自 goods_info.steam_price_cny), etc.
    Returns None if session is invalid/expired.
    """
    buff_session = requests.Session()
    buff_session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Referer": "https://buff.163.com/market/csgo",
        "X-Requested-With": "XMLHttpRequest",
    })
    buff_session.cookies.set("session", session_cookie, domain=".buff.163.com")

    try:
        buff_session.get("https://buff.163.com/market/csgo", timeout=15)
        csrf_token = buff_session.cookies.get("csrf_token", "")
        if csrf_token:
            buff_session.headers["X-CSRFToken"] = csrf_token
    except Exception as e:
        print(f"WARNING: Failed to get CSRF token: {e}")

    buff_url = "https://buff.163.com/api/market/goods"
    buff_items = {}
    page_num = 1
    total_pages = 1
    retry_count = 0

    while page_num <= total_pages:
        params = {
            "game": "csgo",
            "page_num": page_num,
            "page_size": 80,
            "search": search_keyword,
        }

        try:
            resp = buff_session.get(buff_url, params=params, timeout=20)
            resp.encoding = 'utf-8'

            if resp.status_code == 429:
                print(f"  Page {page_num}: Rate limited (429), waiting 5s...")
                time.sleep(5)
                retry_count += 1
                if retry_count > 5:
                    page_num += 1
                    retry_count = 0
                continue

            if resp.status_code != 200 or not resp.text.strip():
                print(f"  Page {page_num}: Bad response (status={resp.status_code})")
                time.sleep(3)
                retry_count += 1
                if retry_count > 5:
                    page_num += 1
                    retry_count = 0
                continue

            data = resp.json()

            if data.get("code") != "OK":
                error_msg = data.get("error", "")
                print(f"  Page {page_num}: API error - {error_msg}")
                if "Login" in str(data.get("code", "")):
                    print("  ERROR: Session is invalid or expired!")
                    return None
                time.sleep(2)
                retry_count += 1
                if retry_count > 5:
                    page_num += 1
                    retry_count = 0
                continue

            items = data.get("data", {}).get("items", [])
            total_count = data.get("data", {}).get("total_count", 0)
            total_pages = data.get("data", {}).get("total_page", 1)

            if page_num == 1 and items:
                gi_keys = list(items[0].get("goods_info", {}).keys())
                print(f"  [debug] goods_info keys: {gi_keys}")

            found_this_page = 0
            for item in items:
                name = item.get("name", "")
                hash_name = item.get("market_hash_name", "")
                sell_min = float(item.get("sell_min_price", 0))
                buy_max = float(item.get("buy_max_price", 0))
                goods_info = item.get("goods_info") or {}
                steam_price_cny = float(goods_info.get("steam_price_cny") or 0)

                buff_items[hash_name] = {
                    "name_cn": name,
                    "market_hash_name": hash_name,
                    "sell_min_price": sell_min,
                    "buy_max_price": buy_max,
                    "steam_price_cny": steam_price_cny,
                    "sell_num": item.get("sell_num", 0),
                    "buy_num": item.get("buy_num", 0),
                    "goods_id": item.get("id", ""),
                }
                found_this_page += 1

            retry_count = 0
            print(f"  Page {page_num}/{total_pages}: {len(items)} items, {found_this_page} added. Total: {len(buff_items)}")

            page_num += 1
            time.sleep(1.5)

        except Exception as e:
            retry_count += 1
            print(f"  Page {page_num}: Error - {e}")
            time.sleep(3)
            if retry_count > 5:
                page_num += 1
                retry_count = 0

    return buff_items
