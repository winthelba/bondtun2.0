#!/usr/bin/env python3
"""rh_lucy_fix: 让 Lucy 面板经 Router Hub /r/ 反代时正确加载静态资源与 API，并禁止 HTML 缓存。"""
import sys, py_compile

PATH = "/opt/router-hub/app.py"
src = open(PATH, "r", encoding="utf-8").read()

if "rh_lucy_fix" in src:
    print("ALREADY_PATCHED")
    sys.exit(0)

orig = src

# 1) rewrite_body 白名单加入 lucy：把 HTML 里的 "/lucy/style.css" 改成代理前缀。
old = "    roots = r'(?:cgi-bin|luci-static|ubus|www)'"
new = "    roots = r'(?:cgi-bin|luci-static|ubus|www|lucy)'  # rh_lucy_fix"
if old not in src:
    print("ANCHOR_NOT_FOUND roots")
    sys.exit(3)
src = src.replace(old, new, 1)

# 2) 运行时补丁扩展到 Lucy 页面：app.js 是外部 JS，不能静态改写，
#    因此拦截 fetch/XHR，把 /cgi-bin/lucy 与 /lucy/ 自动加上代理前缀。
old = '    if "quickstart" in text.lower():'
new = '    if "quickstart" in text.lower() or "cgi-bin/lucy" in text.lower() or "/lucy/" in text.lower():  # rh_lucy_fix'
if old not in src:
    print("ANCHOR_NOT_FOUND quickstart_condition")
    sys.exit(3)
src = src.replace(old, new, 1)

# 3) 运行时补丁的 ROOTS 正则加 lucy（逐行替换，避开反斜杠转义）。
lines = src.splitlines(keepends=True)
found = False
for i, line in enumerate(lines):
    if "var ROOTS = " in line:
        if "lucy" not in line:
            lines[i] = line.replace("www|", "www|lucy|", 1)
        found = True
        break
if not found:
    print("ANCHOR_NOT_FOUND ROOTS")
    sys.exit(3)
src = "".join(lines)

# 4) 反代 HTML 禁止缓存：uhttpd 不发 Cache-Control，浏览器会按 /r/... URL
#    缓存旧版 HTML，导致修复后仍显示最旧界面。
old = '            out_headers["Content-Type"] = "text/html; charset=utf-8"'
insert = (
    old + "\n"
    '            # rh_lucy_fix: 禁止缓存反代 HTML，避免浏览器按 /r/... URL 缓存旧版页面\n'
    '            out_headers["Cache-Control"] = "no-cache, no-store, must-revalidate"\n'
    '            out_headers["Pragma"] = "no-cache"\n'
    '            out_headers["Expires"] = "0"\n'
)
if old not in src:
    print("ANCHOR_NOT_FOUND content_type")
    sys.exit(3)
src = src.replace(old, insert, 1)

open(PATH, "w", encoding="utf-8").write(src)

try:
    py_compile.compile(PATH, doraise=True)
    print("PATCH_OK syntax_ok")
except Exception as e:
    open(PATH, "w", encoding="utf-8").write(orig)
    print("SYNTAX_FAIL rolled_back: " + str(e))
    sys.exit(4)
