# -*- coding: utf-8 -*-
"""
BUFF 登录模块（Playwright 浏览器登录）
=====================================
BUFF 的账户密码 / 短信验证码 HTTP 登录接口已失效，且登录存在客户端加密，无法用
requests 直接复刻。本模块改用 Playwright 驱动自带 Chromium 的「半自动登录」方案：

  1. 打开 buff.163.com 登录页
  2. 用户在浏览器中自行完成登录（账号 / 密码 / 验证码 / 滑块，页面自身 JS 处理加密）
  3. 脚本轮询检测 session cookie，登录成功后输出 JSON

Playwright 采用惰性导入，未安装时 `login.py --help` 仍可用。

用法:
  login.py login [--timeout <秒>] [--headless]

输出统一为 JSON：
  {"success": true, "session": "<session_cookie_value>"}
  {"success": false, "error": "<错误信息>"}
"""
import json
import sys
import time
import argparse

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

LOGIN_URL = "https://buff.163.com/account/login"
POLL_TIMEOUT = 180  # 用户完成登录的等待秒数


def login_with_browser(headless=False, timeout=POLL_TIMEOUT):
    """Playwright 驱动 Chromium 半自动登录，返回 {success, session} 或 {success, error}。"""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return {
            "success": False,
            "error": "未安装 Playwright。请先运行: pip install playwright && playwright install chromium",
        }

    browser = None
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context(locale="zh-CN")
            page = context.new_page()

            try:
                page.goto(LOGIN_URL, wait_until="domcontentloaded", timeout=30000)
            except Exception:
                return {"success": False, "error": "打开登录页超时，请检查网络连接"}

            print("浏览器已打开 BUFF 登录页，请在浏览器中完成登录，登录成功后将自动获取 session...",
                  file=sys.stderr)

            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                # 检测 session cookie
                for c in context.cookies():
                    if c.get("name") == "session" and c.get("value"):
                        return {"success": True, "session": c["value"]}
                # 若已跳转离开登录页，再扫一次 cookies（部分情况下 cookie 在跳转后才写入）
                try:
                    if "account/login" not in page.url and "buff.163.com" in page.url:
                        for c in context.cookies():
                            if c.get("name") == "session" and c.get("value"):
                                return {"success": True, "session": c["value"]}
                except Exception:
                    pass
                page.wait_for_timeout(1000)

            return {"success": False, "error": f"登录超时（{timeout}s 内未检测到 session cookie）"}
    except Exception as e:
        return {"success": False, "error": f"浏览器登录异常: {e}"}
    finally:
        if browser:
            try:
                browser.close()
            except Exception:
                pass


def main():
    parser = argparse.ArgumentParser(description="BUFF 登录工具 (Playwright 浏览器登录)")
    subparsers = parser.add_subparsers(dest="command", help="登录方式")

    login_parser = subparsers.add_parser("login", help="Playwright 浏览器登录获取 session")
    login_parser.add_argument("--timeout", type=int, default=POLL_TIMEOUT,
                              help=f"等待登录超时秒数 (默认 {POLL_TIMEOUT})")
    login_parser.add_argument("--headless", action="store_true",
                              help="无头模式（不推荐，登录需用户交互）")

    args = parser.parse_args()

    if args.command == "login":
        result = login_with_browser(args.headless, args.timeout)
        print(json.dumps(result, ensure_ascii=False))
    else:
        parser.print_help()
        print(json.dumps({"success": False, "error": "请指定子命令: login"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
