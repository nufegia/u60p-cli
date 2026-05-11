# u60p-cli

Command-line tool for managing the **ZTE U60 Pro** mobile hotspot (随身 WiFi).  
Provides an AI-agent-friendly `--json` output mode.

> Powered by reverse-engineering the OpenWRT/ubus JSON-RPC API used by the stock web admin panel.

## Quick Start

```bash
pip install click httpx rich
chmod +x bin/u60p
./bin/u60p config --password "your-admin-password"
./bin/u60p status
```

Optionally install to PATH: `cp bin/u60p /usr/local/bin/`

## Commands

| Command | Description |
|---------|-------------|
| `u60p status` | Device overview: signal, network, data usage, clients |
| `u60p status --json` | Same as above, structured JSON for AI agents |
| `u60p clients` | List connected devices (hostname, IP, MAC) |
| `u60p clients --json` | JSON output |
| `u60p wifi show` | WiFi SSID, encryption, status per band |
| `u60p wifi show --json` | JSON output |
| `u60p usage` | Real-time speeds, session/monthly data totals |
| `u60p network` | Operator, signal bars, roaming, carrier aggregation |
| `u60p device info` | IMEI, IMSI, ICCID, firmware version |
| `u60p device reboot` | Restart the device (confirmation required) |
| `u60p config --password "xxx"` | Save credentials to `~/.config/u60p/config.json` |
| `u60p config --show` | Display current config |

## How It Works

The ZTE U60 Pro runs an OpenWRT-based system with a JSON-RPC 2.0 API at `/ubus/`.  
Authentication uses `SHA256(SHA256(password) + salt)`.  
The session token (`ubus_rpc_session`) is valid for 300 seconds and auto-refreshed on expiry.

API methods discovered (all under the `/ubus/` endpoint):

| Module | Method | Purpose |
|--------|--------|---------|
| `zwrt_web` | `web_login_info` / `web_login` | Authentication |
| `zte_nwinfo_api` | `nwinfo_get_netinfo` | Network type, signal, operator |
| `zwrt_data` | `get_wwandst` | Data usage statistics |
| `zwrt_zte_mdm.api` | `get_sim_info` | SIM, IMEI, battery |
| `zwrt_wlan` | `iface_report` / `report` | WiFi configuration and status |
| `zwrt_router.api` | `router_wireless_access_list` | Connected device list |
| `zwrt_router.api` | `router_get_user_list_num` | Device count |
| `zwrt_router.api` | `router_get_status` | WAN connection status |
| `zwrt_mc.device.manager` | `device_reset` | Reboot |

## Supported Devices

- ZTE U60 Pro (MU5250, UFI, firmware with `PASSWORD_ENCODE_SHA256=2`)
- Other ZTE mobile hotspots using the same `zwrt_web` ubus API may work with minor adjustments

## License

MIT
