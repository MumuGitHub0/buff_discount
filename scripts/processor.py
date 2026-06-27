# -*- coding: utf-8 -*-
"""
数据处理模块（数据处理）
======================
依据用户选择的公式计算折扣率（steam 售价取自 BUFF 的 goods_info.steam_price_cny），
按 steam 价格范围过滤，按折扣率排序（升/降序），并按数量截断。

公式以 key 传递，FORMULAS 字典映射到 (分子字段, 分母字段)，避免解析自由表达式。
"""
from operator import itemgetter


# 预设折扣率公式表
FORMULAS = {
    "sell_min_over_steam": {
        "label": "buff最低售价 / steam售价",
        "numerator": "buff_sell_price",
        "denominator": "steam_price_cny",
    },
    "buy_max_over_steam": {
        "label": "buff最高求购价 / steam售价",
        "numerator": "buff_buy_price",
        "denominator": "steam_price_cny",
    },
    "sell_min_over_buy_max": {
        "label": "buff最低售价 / buff最高求购价",
        "numerator": "buff_sell_price",
        "denominator": "buff_buy_price",
    },
}

DEFAULT_FORMULA = "sell_min_over_steam"


def process(buff_items, formula_key=None, min_price=None, max_price=None, sort_order="desc", limit=0):
    """按公式计算折扣率，按 steam 价格过滤，按折扣率排序，按数量截断。

    steam 售价直接取自 buff_item["steam_price_cny"]（由 fetcher 从 BUFF goods_info 提取）。

    Returns:
        results: list of dict，每条含 name_cn/market_hash_name/steam_price_cny/
                 buff_sell_price/buff_buy_price/discount_rate/formula
    """
    if formula_key not in FORMULAS:
        formula_key = DEFAULT_FORMULA
    formula = FORMULAS[formula_key]
    num_field = formula["numerator"]
    den_field = formula["denominator"]

    results = []

    for hash_name, buff_item in buff_items.items():
        steam_price = buff_item.get("steam_price_cny")
        if not steam_price or steam_price <= 0:
            continue

        buff_sell = buff_item["sell_min_price"]
        buff_buy = buff_item["buy_max_price"]

        field_values = {
            "buff_sell_price": buff_sell,
            "buff_buy_price": buff_buy,
            "steam_price_cny": steam_price,
        }

        num = field_values[num_field]
        den = field_values[den_field]
        if den <= 0:
            continue

        discount_rate = num / den

        # 按 steam 价格范围过滤
        if min_price is not None and steam_price < min_price:
            continue
        if max_price is not None and steam_price > max_price:
            continue

        results.append({
            "name_cn": buff_item["name_cn"],
            "market_hash_name": hash_name,
            "steam_price_cny": round(steam_price, 2),
            "buff_sell_price": round(buff_sell, 2),
            "buff_buy_price": round(buff_buy, 2),
            "discount_rate": round(discount_rate, 4),
            "formula": formula_key,
        })

    results.sort(key=itemgetter("discount_rate"), reverse=(sort_order == "desc"))
    if limit and limit > 0:
        results = results[:limit]
    return results
