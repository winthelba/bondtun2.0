![Bondtun 2.0 面板界面](docs/interface.svg)

# Bondtun 2.0 — 多线路带宽聚合系统

[English](README_EN.md) | 中文

Bondtun 2.0 是一套**将多条网络线路合并成一条更高带宽线路**的系统。通过调度算法将流量分散到多条线路上，实现带宽叠加与负载均衡。配套自包含的 Web 管理面板（`panel.html`），用于集中管理多条线路、实时调度、带宽分配与监控。

> 本仓库为**源码与工具脚本**，不含任何真实服务器地址、账号密码或运行数据；配置均为占位示例，请替换为你自己的环境。

## 核心概念

- **同线分组**：同一机房同一线路的多台服务器共享带宽瓶颈，调度时按一个池计算，不重复叠加。
- **带宽池预算**：按「同线分组内取最大值 × 0.8」作为瓶颈池预算，决定各任务分到的配额。
- **任务调度**：每个任务按权重分配带宽，低速任务用不完的配额会自动让给同池其它任务。

## 核心组件

| 组件 | 文件 | 说明 |
|---|---|---|
| **管理面板** | `panel.html` | 自包含 Web UI（原生 JS），登录后可管理线路/任务/调度，支持带宽上限调整与实时日志 |
| **面板内嵌检查** | `hub_inline_check.js` | 面板前端逻辑（登录、令牌、线路/任务列表渲染） |
| **线路探测** | `servera_*.py` / `probe_*.py` | 检测各线路的连通性、带宽、延迟 |
| **调度工具** | `socks_*.py` / `direct_*.py` | 通过不同线路执行测试命令，验证聚合效果 |
| **运维脚本** | `nas_*.sh` / `cgi_*.sh` | NAS/路由器的批量运维与 CGI 通道测试 |

## 目录结构

```
bondtun2.0/
├── README.md / README_EN.md
├── panel.html                 # Web 管理面板（主入口）
├── hub_inline_check.js        # 面板前端逻辑
├── servera_*.py / servera_*.sh# 线路节点探测
├── socks_*.py                 # SOCKS5 隧道测试工具
├── direct_*.py / ssh_*.py     # 直连测试工具
├── probe_*.py / probe_*.sh    # 链路探测
├── nas_*.sh                   # NAS 运维脚本
├── cgi_*.sh                   # CGI 通道测试
└── patch_*.py                 # 面板补丁工具
```

## 使用前提

1. 你有两条或以上的网络线路（不同机房/运营商/出口）。
2. 各线路有可 SSH 的中转节点。
3. 本仓库脚本中的地址、端口、账号均为**占位符**，请在使用前替换为你自己的环境，切勿把真实凭据提交到仓库。

## 快速上手（示意）

```bash
# 1. 打开管理面板（用浏览器打开，或挂到你的 Web 服务下）
#    panel.html 登录后可查看线路列表、设置带宽上限、查看调度看板

# 2. 探测各线路连通性
python servera_probe.py --host line1.example.com
python servera_probe.py --host line2.example.com

# 3. 通过不同线路执行测试，验证聚合效果
python socks_ssh.py --proxy socks5://user:pass@line1:port --host target "iperf3 -c target"
python socks_ssh.py --proxy socks5://user:pass@line2:port --host target "iperf3 -c target"
```

> 各脚本的具体参数以脚本内 `--help` 或源码注释为准。

## 安全说明

- 本仓库**不含**任何真实 IP、端口、账号、密码或会话令牌；配置示例均为占位值。
- 请不要把真实凭据、运行日志或设备清单提交到本仓库。
- 请在遵守当地法律法规的前提下使用。


---

## AI 辅助开发声明

本项目使用 AI 辅助开发（WorkBuddy / Claude）。AI 参与了代码编写、文档生成、调试辅助与部署流程。

**建议**：如果你希望理解或二次开发本项目，建议先使用 AI 工具（如 WorkBuddy、Claude、ChatGPT 等）学习相关概念与代码逻辑，理解后再部署到生产环境。AI 可以帮你：
- 解释代码工作原理
- 生成配置示例
- 排查部署问题
- 优化性能与安全性

请在使用 AI 辅助时遵守当地法律法规，并对项目代码进行充分测试后再上线。

