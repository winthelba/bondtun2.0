# Bondtun 2.0 — 内网穿透管理面板与运维工具集

[English](README_EN.md) | 中文

Bondtun 2.0 是一套围绕 **SSH 反向隧道 + SOCKS5 代理 + 路由器远程管理** 的运维工具集合，配套一个自包含的 Web 管理面板（`panel.html`）。用于集中管理多台 VPS 中转节点、多条 SOCKS5 入口、多台 OpenWrt 路由器与 NAS 设备，并支持通过隧道远程执行诊断、部署与排障脚本。

> 本仓库为**源码与工具脚本**，不含任何真实服务器地址、账号密码或运行数据；配置均为占位示例，请替换为你自己的环境。

## 核心组件

| 组件 | 文件 | 说明 |
|---|---|---|
| **管理面板** | `panel.html` | 自包含 Web UI（原生 JS），登录后可管理服务器/客户端/中转节点，支持程序下发与回滚 |
| **面板内嵌检查** | `hub_inline_check.js` | 面板前端逻辑（登录、令牌、客户端/服务器列表渲染） |
| **远端应用部署** | `hub_app_remote.py` | 通过 SSH 把服务端程序下发到中转节点并重启服务 |
| **SOCKS5 隧道执行器** | `socks_ssh.py` / `socks_http.py` / `socks_upload.py` | 在「只能经 SOCKS5 隧道到达」的主机上执行命令、跑 HTTP 请求、上传文件 |
| **直连 SSH 执行器** | `direct_ssh.py` / `direct_sftp.py` / `ssh_via.py` | 不经代理直连主机执行命令 / SFTP |
| **路由器 API** | `kwrt_api.py` / `luci_rpc.py` / `luci_login.py` | 经隧道访问路由器 127.0.0.1:80，调 RTunnel 插件 API / LuCI RPC 读取诊断 |
| **登录辅助** | `kwrt_login.py` / `probe_luci_login.py` / `probe_login2.py` | LuCI / CGI 登录与会话探测 |
| **NAS 运维** | `nas_*.sh` | NAS 的 DNS / NTP / 代理 / 包校验等批量运维脚本 |
| **节点探测** | `servera_*.py` / `servera_*.sh` / `probe_*.py` / `probe_*.sh` | 中转节点的端口映射、 socks、HTTPS、登录链路探测 |
| **CGI 模拟** | `cgi_*.sh` | 模拟/验证 LuCI CGI 通道行为 |
| **补丁工具** | `patch_hub_action.py` / `patch_hub_lucy.py` | 对面板/路由页面做行为补丁 |

## 目录结构

```
bondtun2.0/
├── README.md / README_EN.md
├── panel.html                 # Web 管理面板（主入口）
├── hub_inline_check.js        # 面板前端逻辑
├── hub_app_remote.py          # 远端程序下发
├── socks_*.py                 # SOCKS5 隧道执行器
├── direct_*.py / ssh_*.py     # 直连 SSH/SFTP 执行器
├── kwrt_*.py / luci_*.py      # 路由器 API / 登录
├── nas_*.sh                   # NAS 运维脚本
├── servera_*.py / servera_*.sh# 节点探测
├── probe_*.py / probe_*.sh    # 链路/登录探测
├── cgi_*.sh                   # CGI 通道模拟
└── patch_*.py                 # 面板补丁
```

## 使用前提

1. 你已有一台（或多台）可 SSH 的 VPS 作为中转节点。
2. 你有内网设备（OpenWrt 路由器 / NAS / Windows）需要远程管理。
3. 本仓库脚本中的地址、端口、账号均为**占位符**，请在使用前替换为你自己的环境，切勿把真实凭据提交到仓库。

## 快速上手（示意）

```bash
# 1. 打开管理面板（用浏览器打开，或挂到你的 Web 服务下）
#    panel.html 登录后可查看/管理服务器与客户端

# 2. 经 SOCKS5 隧道在远端主机执行命令
python socks_ssh.py --proxy socks5://user:pass@host:port --host target "<命令>"

# 3. 直连主机执行命令
python direct_ssh.py --host target --user root "<命令>"

# 4. 经隧道调路由器 RTunnel API 读诊断
python kwrt_api.py --proxy socks5://user:pass@host:port
```

> 各脚本的具体参数以脚本内 `--help` 或源码注释为准。

## 安全说明

- 本仓库**不含**任何真实 IP、端口、账号、密码或会话令牌；配置示例均为占位值。
- 请不要把真实凭据、运行日志或设备清单提交到本仓库。
- 请在遵守当地法律法规的前提下使用。
