# -*- coding: utf-8 -*-
"""
数据可视化模块（数据可视化）
==========================
按折扣率降序输出 5 列数据：饰品名称 / 折扣率 / steam售价 / buff最低售价 / buff最高求购价。

支持四种输出格式（文件名动态生成，格式：年月日时分buff_discount.<ext>）：
  - json  : <时间戳>buff_discount.json
  - md    : <时间戳>buff_discount.md
  - csv   : <时间戳>buff_discount.csv（UTF-8 with BOM，兼容 Excel 中文）
  - html  : <时间戳>buff_discount.html（静态 table）
"""
import json
import csv
import os
from datetime import datetime


# (字段 key, 显示列名)
COLUMNS = [
    ("name_cn", "饰品名称"),
    ("discount_rate", "折扣率"),
    ("steam_price_cny", "steam售价(¥)"),
    ("buff_sell_price", "buff最低售价(¥)"),
    ("buff_buy_price", "buff最高求购价(¥)"),
]


def _fmt(key, val):
    if key == "discount_rate":
        return f"{val * 100:.2f}%"
    return val


def _md_escape(val):
    return str(val).replace("|", "\\|").replace("\n", " ")


def write_json(results, meta, path):
    data = {"meta": meta, "results": results}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


def write_markdown(results, meta, path):
    lines = ["# BUFF 饰品折扣率分析", ""]
    pr = meta.get("price_range", {}) or {}
    lines.extend([
        f"- 数据获取时间: {meta.get('fetch_time', '')}",
        f"- 饰品类型: {meta.get('item_type', '')}",
        f"- 折扣率公式: {meta.get('formula_label', '')}",
        f"- steam价格范围: {pr.get('min', '')} - {pr.get('max', '')}",
        f"- 排序方向: {meta.get('sort_order', '')}",
        f"- 输出数量: {meta.get('limit') or '全部'}",
        f"- 输出饰品: {meta.get('total', 0)} 个",
        "",
    ])
    lines.append("| " + " | ".join(_md_escape(label) for _, label in COLUMNS) + " |")
    lines.append("| " + " | ".join("---" for _ in COLUMNS) + " |")
    for r in results:
        row = [_md_escape(_fmt(key, r.get(key, ""))) for key, _ in COLUMNS]
        lines.append("| " + " | ".join(row) + " |")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return path


def write_csv(results, meta, path):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([label for _, label in COLUMNS])
        for r in results:
            writer.writerow([_fmt(key, r.get(key, "")) for key, _ in COLUMNS])
    return path


def write_html(results, meta, path):
    header_cells = "".join(f"<th>{label}</th>" for _, label in COLUMNS)
    body_rows = ""
    for r in results:
        cells = "".join(f"<td>{_fmt(key, r.get(key, ''))}</td>" for key, _ in COLUMNS)
        body_rows += f"<tr>{cells}</tr>"
    pr = meta.get("price_range", {}) or {}
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>BUFF 饰品折扣率分析</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Microsoft YaHei', sans-serif; background: #f5f6f8; color: #333; padding: 24px; }}
  h2 {{ margin: 0 0 12px; font-size: 20px; }}
  .meta {{ font-size: 13px; color: #666; margin-bottom: 16px; }}
  .meta span {{ display: inline-block; margin-right: 18px; }}
  table {{ border-collapse: collapse; width: 100%; background: #fff; font-size: 14px; box-shadow: 0 1px 6px rgba(0,0,0,0.06); }}
  th, td {{ border: 1px solid #e0e0e0; padding: 8px 12px; text-align: left; white-space: nowrap; }}
  th {{ background: #1a1a2e; color: #fff; font-weight: 600; }}
  tbody tr:nth-child(even) {{ background: #f8f8fa; }}
  td:nth-child(2) {{ font-weight: 600; }}
  td:nth-child(3), td:nth-child(4), td:nth-child(5) {{ font-variant-numeric: tabular-nums; }}
</style>
</head>
<body>
  <h2>BUFF 饰品折扣率分析</h2>
  <div class="meta">
    <span>数据获取: {meta.get('fetch_time', '')}</span>
    <span>饰品类型: {meta.get('item_type', '')}</span>
    <span>折扣率公式: {meta.get('formula_label', '')}</span>
    <span>steam价格范围: {pr.get('min', '')} - {pr.get('max', '')}</span>
    <span>排序: {meta.get('sort_order', '')}</span>
    <span>数量: {meta.get('limit') or '全部'}</span>
    <span>输出饰品: {meta.get('total', 0)}</span>
  </div>
  <table>
    <thead><tr>{header_cells}</tr></thead>
    <tbody>{body_rows}</tbody>
  </table>
</body>
</html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path


# 格式 -> 写入函数
FORMAT_WRITERS = {
    "json": write_json,
    "md": write_markdown,
    "csv": write_csv,
    "html": write_html,
}

VALID_FORMATS = list(FORMAT_WRITERS.keys())


def render(results, meta, formats, output_dir):
    """按 formats 列表分发输出，返回生成的文件路径列表。

    文件名动态生成，格式：年月日时分buff_discount.<ext>
    """
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d%H%M")
    paths = []
    for fmt in formats:
        fmt = fmt.strip().lower()
        if fmt not in FORMAT_WRITERS:
            continue
        fname = f"{timestamp}buff_discount.{fmt}"
        path = os.path.join(output_dir, fname)
        FORMAT_WRITERS[fmt](results, meta, path)
        paths.append(path)
    return paths
