#!/usr/bin/env python3
"""在 app.py 的 rewrite_body 里，为 LuCI 登录表单的裸根 action="/" 加代理前缀。"""
import re, sys

path = "/opt/router-hub/app.py"
src = open(path, "r", encoding="utf-8").read()

anchor = "    text = text.replace(token, prefix)\n\n    # 5) 注入 base 标签"
if anchor not in src:
    print("ANCHOR_NOT_FOUND")
    sys.exit(3)

# 幂等：若已打过补丁直接退出
if "action_root_fix" in src:
    print("ALREADY_PATCHED")
    sys.exit(0)

insert = (
    "    # 4b) action_root_fix: LuCI 登录表单是 <form method=\"post\" action=\"/\">，\n"
    "    #     \"/\" 是裸根绝对路径；注入的 <base href=\"<prefix>/\"> 按 HTML 规范\n"
    "    #     对绝对路径无效，浏览器会把 POST 发到本站根 \"/\" → aiohttp 只允许\n"
    "    #     GET/HEAD → 405 Method Not Allowed（用户输完密码即报 405 的根因）。\n"
    "    #     这里只精确改写 <form ... action=\"/\">，不碰 JS 里的引号+斜杠拼接。\n"
    "    def _form_action(m):\n"
    "        return m.group(1) + prefix + '/' + m.group(3)\n"
    "    text = re.sub(r'(<form\\b[^>]*\\baction\\s*=\\s*)([\"\\'])(/)([\"\\'])',\n"
    "                  lambda m: m.group(1) + m.group(2) + prefix + '/' + m.group(4),\n"
    "                  text, flags=re.I)\n"
    "\n"
)

new = src.replace(anchor, insert + anchor, 1)
open(path, "w", encoding="utf-8").write(new)

# 语法自检
import py_compile
try:
    py_compile.compile(path, doraise=True)
    print("PATCH_OK syntax_ok")
except Exception as e:
    # 回滚
    open(path, "w", encoding="utf-8").write(src)
    print("SYNTAX_FAIL rolled_back: " + str(e))
    sys.exit(4)
