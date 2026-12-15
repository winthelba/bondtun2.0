# Bondtun 2.0 — NAT Traversal Admin Panel & Ops Toolkit

English | [中文](README.md)

Bondtun 2.0 is an ops toolkit centered on **SSH reverse tunnels + SOCKS5 proxies + remote router management**, with a self-contained Web admin panel (`panel.html`). It centrally manages multiple VPS relay nodes, multiple SOCKS5 entry points, and a fleet of OpenWrt routers / NAS devices, and supports remote diagnostics, deployment and troubleshooting over the tunnels.

> This repo contains **source code and tooling scripts only** — no real server addresses, accounts, passwords or runtime data. All configs are placeholders; replace them with your own environment.

## Core Components

| Component | File | Description |
|---|---|---|
| **Admin panel** | `panel.html` | Self-contained Web UI (vanilla JS); after login manages servers/clients/relay nodes, supports program push & rollback |
| **Panel inline check** | `hub_inline_check.js` | Panel frontend logic (login, token, client/server list rendering) |
| **Remote app deploy** | `hub_app_remote.py` | Pushes the server-side program to relay nodes over SSH and restarts the service |
| **SOCKS5 tunnel executor** | `socks_ssh.py` / `socks_http.py` / `socks_upload.py` | Run commands, HTTP requests, file uploads on hosts reachable only via a SOCKS5 tunnel |
| **Direct SSH executor** | `direct_ssh.py` / `direct_sftp.py` / `ssh_via.py` | Direct (no proxy) command execution / SFTP |
| **Router API** | `kwrt_api.py` / `luci_rpc.py` / `luci_login.py` | Access router 127.0.0.1:80 through the tunnel; call the RTunnel plugin API / LuCI RPC for diagnostics |
| **Login helpers** | `kwrt_login.py` / `probe_luci_login.py` / `probe_login2.py` | LuCI / CGI login and session probing |
| **NAS ops** | `nas_*.sh` | Batch NAS ops: DNS / NTP / proxy / package verification |
| **Node probing** | `servera_*.py` / `servera_*.sh` / `probe_*.py` / `probe_*.sh` | Relay-node port mapping, SOCKS, HTTPS, login-chain probing |
| **CGI simulation** | `cgi_*.sh` | Simulate/verify LuCI CGI channel behavior |
| **Patch tools** | `patch_hub_action.py` / `patch_hub_lucy.py` | Behavior patches for the panel / router pages |

## Directory Structure

```
bondtun2.0/
├── README.md / README_EN.md
├── panel.html                 # Web admin panel (main entry)
├── hub_inline_check.js        # Panel frontend logic
├── hub_app_remote.py          # Remote program push
├── socks_*.py                 # SOCKS5 tunnel executors
├── direct_*.py / ssh_*.py     # Direct SSH/SFTP executors
├── kwrt_*.py / luci_*.py      # Router API / login
├── nas_*.sh                   # NAS ops scripts
├── servera_*.py / servera_*.sh# Node probing
├── probe_*.py / probe_*.sh    # Chain/login probing
├── cgi_*.sh                   # CGI channel simulation
└── patch_*.py                 # Panel patches
```

## Prerequisites

1. You have one (or more) SSH-reachable VPS as relay nodes.
2. You have internal devices (OpenWrt routers / NAS / Windows) to manage remotely.
3. All addresses, ports and accounts in the scripts are **placeholders** — replace them with your own before use; never commit real credentials to the repo.

## Quick Start (illustrative)

```bash
# 1. Open the admin panel (open in a browser, or serve it from your web server)
#    panel.html lets you view/manage servers and clients after login

# 2. Run a command on a remote host via a SOCKS5 tunnel
python socks_ssh.py --proxy socks5://user:pass@host:port --host target "<command>"

# 3. Run a command on a host directly
python direct_ssh.py --host target --user root "<command>"

# 4. Call the router RTunnel API through the tunnel for diagnostics
python kwrt_api.py --proxy socks5://user:pass@host:port
```

> For exact parameters of each script, refer to its `--help` or inline comments.

## Security Notes

- This repo contains **no** real IPs, ports, accounts, passwords or session tokens; all config examples are placeholders.
- Do not commit real credentials, runtime logs or device inventories to this repo.
- Use in compliance with local laws and regulations.
