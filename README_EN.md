# Bondtun 2.0 — Multi-Line Bandwidth Aggregation System

English | [中文](README.md)

Bondtun 2.0 is a system that **merges multiple network lines into a single higher-bandwidth connection**. Through scheduling algorithms, traffic is distributed across multiple lines to achieve bandwidth aggregation and load balancing. It comes with a self-contained Web admin panel (`panel.html`) for centrally managing multiple lines, real-time scheduling, bandwidth allocation, and monitoring.

> This repo contains **source code and tooling scripts only** — no real server addresses, accounts, passwords or runtime data. All configs are placeholders; replace them with your own environment.

## Core Concepts

- **Same-line grouping**: Multiple servers in the same data center sharing the same line share a bandwidth bottleneck; scheduling treats them as one pool without double-counting bandwidth.
- **Bandwidth pool budget**: Calculated as "max value within same-line group × 0.8" as the bottleneck pool budget, determining each task's allocated quota.
- **Task scheduling**: Each task allocates bandwidth by weight; unused quota from low-speed tasks automatically transfers to other tasks in the same pool.

## Core Components

| Component | File | Description |
|---|---|---|
| **Admin panel** | `panel.html` | Self-contained Web UI (vanilla JS); after login manages lines/tasks/scheduling, supports bandwidth cap adjustment and real-time logs |
| **Panel inline check** | `hub_inline_check.js` | Panel frontend logic (login, token, line/task list rendering) |
| **Line probing** | `servera_*.py` / `probe_*.py` | Detect connectivity, bandwidth, and latency of each line |
| **Scheduling tools** | `socks_*.py` / `direct_*.py` | Execute test commands through different lines to verify aggregation effect |
| **Ops scripts** | `nas_*.sh` / `cgi_*.sh` | Batch ops for NAS/routers and CGI channel testing |

## Directory Structure

```
bondtun2.0/
├── README.md / README_EN.md
├── panel.html                 # Web admin panel (main entry)
├── hub_inline_check.js        # Panel frontend logic
├── servera_*.py / servera_*.sh# Line node probing
├── socks_*.py                 # SOCKS5 tunnel testing tools
├── direct_*.py / ssh_*.py     # Direct connection testing tools
├── probe_*.py / probe_*.sh    # Chain probing
├── nas_*.sh                   # NAS ops scripts
├── cgi_*.sh                   # CGI channel testing
└── patch_*.py                 # Panel patch tools
```

## Prerequisites

1. You have two or more network lines (different data centers/ISPs/egress points).
2. Each line has SSH-reachable relay nodes.
3. All addresses, ports and accounts in the scripts are **placeholders** — replace them with your own before use; never commit real credentials to the repo.

## Quick Start (illustrative)

```bash
# 1. Open the admin panel (open in a browser, or serve it from your web server)
#    panel.html lets you view line list, set bandwidth caps, view scheduling dashboard

# 2. Probe connectivity of each line
python servera_probe.py --host line1.example.com
python servera_probe.py --host line2.example.com

# 3. Execute tests through different lines to verify aggregation effect
python socks_ssh.py --proxy socks5://user:pass@line1:port --host target "iperf3 -c target"
python socks_ssh.py --proxy socks5://user:pass@line2:port --host target "iperf3 -c target"
```

> For exact parameters of each script, refer to its `--help` or inline comments.

## Security Notes

- This repo contains **no** real IPs, ports, accounts, passwords or session tokens; all config examples are placeholders.
- Do not commit real credentials, runtime logs or device inventories to this repo.
- Use in compliance with local laws and regulations.
