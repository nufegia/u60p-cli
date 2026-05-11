---
name: u60p-cli
description: Manage ZTE U60 Pro mobile hotspot. Use when user asks about WiFi status, connected devices, data usage, network signal, or rebooting the router. Covers checking who is on the network, viewing data consumption, and device management.
---

# u60p-cli — ZTE U60 Pro mobile hotspot manager

## Requirements

The CLI must be installed and configured before use:

```bash
# One-time setup
./install.sh
u60p-cli config --password "your-admin-password"
```

The router is at `192.168.0.1` by default. Config lives at `~/.config/u60p-cli/config.json`.

CLI commands serialize router management sessions with a local lock at `~/.config/u60p-cli/session.lock`. Multiple agents on the same Mac/user can call `u60p-cli` at the same time; their router logins will be queued instead of racing.

## Commands

### Status overview

```bash
u60p-cli status             # Human-readable dashboard
u60p-cli status --json      # AI agent: parse JSON
```

JSON fields:
- `network`: `network_type`, `signalbar` (0-5), `network_provider_fullname`, `rmcc`, `rmnc`, `simcard_roam`
- `usage`: `real_rx_speed`, `real_tx_speed` (bytes/sec), `month_rx_bytes`, `month_tx_bytes`, `month_time`
- `sim`: `modem_main_state`, `sim_iccid`, `sim_imsi`, `bat_percent`
- `client_count`: `wireless_num`, `lan_num`
- `wlan`: `wifi_onoff`, `main2g_ssid`, `main5g_ssid`

### Connected devices

```bash
u60p-cli clients            # Human-readable table
u60p-cli clients --json     # AI agent: structured device list
```

JSON output: `{"devices": [{"hostname": "...", "mac": "...", "ip": "...", "interface": "2.4G|5G", "access_time": "..."}]}`

Use cases:
- Check who is on the network: `u60p-cli clients`
- Find a specific device: `u60p-cli clients --json | python3 -c "import sys,json; [print(d['hostname'], d['ip']) for d in json.load(sys.stdin)['devices']]"`

### WiFi configuration

```bash
u60p-cli wifi show          # All bands: SSID, encryption, status
u60p-cli wifi show --json   # Structured WiFi config
```

JSON output: `{"ifaces": [{"section_name": "main_2g|main_5g|guest_2g|guest_5g|backhaul_*", "ssid": "...", "encryption": "none|psk2+ccmp|sae-mixed|sae", "disabled": "0|1", "hidden": "0|1", "maxassoc": "32"}]}`

### Data usage

```bash
u60p-cli usage              # Real-time speed + monthly totals
u60p-cli usage --json       # Raw byte counts
```

JSON fields: `real_rx_speed`, `real_tx_speed` (B/s), `real_rx_bytes`, `real_tx_bytes` (session), `month_rx_bytes`, `month_tx_bytes`, `real_time`, `month_time` (seconds).

### Network signal

```bash
u60p-cli network            # Operator, signal, roaming
u60p-cli network --json     # Structured network info
```

JSON: combines `network` (signal/operator) and `sim` (modem state) objects.

### Device info

```bash
u60p-cli device info        # IMEI, IMSI, ICCID, version
u60p-cli device info --json # Full SIM/modem details
```

### Device reboot

```bash
u60p-cli device reboot      # Prompts for confirmation
```

### Version

```bash
u60p-cli version            # Show CLI version
u60p-cli --version          # Show CLI version
```

## Common patterns for AI agents

Check connectivity:
```bash
u60p-cli status --json | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['network']['signalbar'], 'bars,', d['network']['network_type'])"
```

Find who is on the network:
```bash
u60p-cli clients --json
```

Check data usage (monthly):
```bash
u60p-cli usage --json | python3 -c "import sys,json; d=json.load(sys.stdin); print(f\"DL: {int(d['month_rx_bytes'])/1e9:.2f}GB, UL: {int(d['month_tx_bytes'])/1e9:.2f}GB\")"
```

Restart the router:
```bash
echo "yes" | u60p-cli device reboot
```

## Error handling

- If the command fails with `UsageError: Password not configured`, run `u60p-cli config --password "xxx"`
- If login fails with a message mentioning overlapping management sessions, wait and retry; it may be a router-side session collision or lockout, not necessarily a wrong password.
- If the router is unreachable, check that you are connected to the WiFi hotspot network
- Session tokens auto-refresh on expiry (300s). The client handles this transparently.
