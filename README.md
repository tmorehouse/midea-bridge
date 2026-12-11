# Midea Local-to-MQTT Bridge

A lightweight, modular Python daemon that bridges Midea (and Midea OEM brands such as MrCool, Danby, Frigidaire, Toshiba, Comfee, and Carrier) local LAN appliances to an MQTT broker - with **zero cloud dependency during normal operation**.

## Features
- **Local LAN polling & control:** Uses `midea-local` over your local network for fast, reliable state updates and commands.
- **Local-first credential caching:** Only logs into the Midea SmartHome cloud when a brand-new appliance (without cached `token`/`key` in `devices.json`) is discovered on your LAN - preventing mobile app session logouts and login alerts.
- **Plugin architecture ([`lib/devices/`](lib/devices/README.md)):** Dynamically discovers and registers device handlers on startup, populating `capabilities` automatically on `<topic_prefix>/bridge`.
- **Built-in periodic & on-demand discovery:** Automatically rescans on `discover_interval` (e.g., `7d`) with UDP retry/backoff, and supports on-demand discovery via `<topic_prefix>/bridge/discover/set` (`ON`).
- **Compact Modified Base32 `unit_id`:** Encodes Midea's numeric appliance IDs into short 10-character Crockford-style IDs (`2-9`, `A-Z` excluding `I`, `L`, `O`, `0`, `1`).

## Supported Appliance Plugins (`lib/devices/`)

| Device Type | Raw Hex | Plugin & Documentation | Status | Description |
| :--- | :--- | :--- | :--- | :--- |
| `dehum` | `0xA1` | [`lib/devices/dehum/`](lib/devices/dehum/README.md) | Tested | Dehumidifier |
| `ac` | `0xAC` | [`lib/devices/ac/`](lib/devices/ac/README.md) | Untested | Air Conditioner / Mini-Split Heat Pump |
| `fan` | `0xFA` | [`lib/devices/fan/`](lib/devices/fan/README.md) | Untested | Smart Fan |
| `humidifier` | `0xFD` | [`lib/devices/humidifier/`](lib/devices/humidifier/README.md) | Tested | Humidifier |
| `air_purifier` | `0xFC` | [`lib/devices/air_purifier/`](lib/devices/air_purifier/README.md) | Untested | Air Purifier |
| `water_heater` | `0xE2` | [`lib/devices/water_heater/`](lib/devices/water_heater/README.md) | Untested | Electric Tank Water Heater |
| `heat_pump_wh` | `0xCD` | [`lib/devices/heat_pump_wh/`](lib/devices/heat_pump_wh/README.md) | Untested | Heat Pump Water Heater |
| `vacuum` | `0xB8` | [`lib/devices/vacuum/`](lib/devices/vacuum/README.md) | Untested | Robot Vacuum |

> **Note:** Only `dehum` (`0xA1`) and `humidifier` (`0xFD`) have been tested against live hardware so far. The remaining handlers were built from `midea-local` device definitions and are ready for real-world testing - pull requests and field reports are welcome.

## Installation

1. **Clone and create a virtual environment:**
   ```bash
   git clone https://github.com/tmorehouse/midea-mqtt-bridge.git
   cd midea-mqtt-bridge
   python3 -m venv venv
   ./venv/bin/pip install -r requirements.txt
   ```

2. **Configure credentials & intervals** *(see [Tips](#tips) regarding Midea SmartHome account sharing)*:
   ```bash
   cp midea_bridge.config.example midea_bridge.config
   chmod 600 midea_bridge.config
   nano midea_bridge.config
   ```

3. **Run initial discovery (optional - the daemon also auto-discovers on first start):**
   ```bash
   ./venv/bin/python update_devices.py
   ```

4. **Install as a `systemd` service:**
   ```bash
   sudo cp midea-bridge.service.example /etc/systemd/system/midea-bridge.service
   sudo systemctl daemon-reload
   sudo systemctl enable --now midea-bridge.service
   ```

## Configuration

All settings live in `midea_bridge.config` (copied from `midea_bridge.config.example`). Comments starting with `#` or `;` are supported both on their own line and inline.

### `[mqtt]`

| Option | Default | Description |
| :--- | :--- | :--- |
| `broker` | `127.0.0.1` | Hostname or IP address of your MQTT broker |
| `port` | `1883` | MQTT broker port |
| `username` | `""` | MQTT username (leave blank if broker allows anonymous access) |
| `password` | `""` | MQTT password |
| `topic_prefix` | `midea` | Base MQTT topic prefix for bridge and device topics |

### `[midea]`

| Option | Default | Description |
| :--- | :--- | :--- |
| `account` | `""` | Midea SmartHome account email (optional if left blank - cached device IPs still refresh on `discover_interval` and `discover/set`; only required when discovering brand-new devices without cached keys) |
| `password` | `""` | Midea SmartHome account password (optional if prompted via `update_devices.py`) |
| `purge_days` | `365` | Days before an appliance not seen during discovery is removed from `devices.json` |
| `discover_retries` | `3` | Number of UDP broadcast attempts when 0 supported appliances respond (`1` = no retries) |
| `discover_retry_delay` | `5` | Initial retry delay in seconds (minimum `2`), doubling on each retry |

### `[bridge]`

| Option | Default | Description |
| :--- | :--- | :--- |
| `devices_file` | `./devices.json` | Path to the local device cache file |
| `poll_interval` | `30` | How often to poll appliances over LAN (minimum `5s`; cannot be `0`) |
| `heartbeat_interval` | `900` | Maximum interval between state publishes even if unchanged (`0` = publish on change only) |
| `discover_interval` | `7d` | Automatic periodic LAN discovery interval (`0` = disable automatic scans) |

**Duration format:** `poll_interval`, `heartbeat_interval`, and `discover_interval` accept plain integers as **seconds** (e.g., `30`, `900`) or an integer followed by a unit suffix: `s` (seconds), `m` (minutes), `h` (hours), `d` (days), or `w` (weeks).

## CLI Usage

Both entrypoints accept `-c` / `--config` (defaulting to `./midea_bridge.config`), and `update_devices.py` also accepts `-u` / `--user` and `-p` / `--pass` so you do not need to store Midea SmartHome credentials in `midea_bridge.config`:
```bash
./venv/bin/python midea_bridge.py -c /path/to/midea_bridge.config
./venv/bin/python update_devices.py -c /path/to/midea_bridge.config

# Supply email on CLI and enter password securely at prompt (omitted from shell history and ps):
./venv/bin/python update_devices.py -u your_email@example.com
```

## MQTT Topics

### Bridge Status & Discovery
- **`<topic_prefix>/bridge`** *(retained JSON)*:
  ```json
  {
    "status": "online",
    "version": "0.1.4",
    "discover": "OFF",
    "capabilities": {
      "ac": true,
      "air_purifier": true,
      "dehum": true,
      "fan": true,
      "heat_pump_wh": true,
      "humidifier": true,
      "vacuum": true,
      "water_heater": true
    },
    "devices": [
      {
        "unit_id": "6C2224Z7BN",
        "appliance_id": "123456789012345",
        "type": "dehum",
        "model": "11011",
        "name": "Dehumidifier",
        "first_discovered": "2026-12-04T07:50:11Z",
        "last_confirmed": "2026-12-07T07:06:29Z"
      }
    ],
    "timestamp": "2026-12-07T09:01:46Z"
  }
  ```
- **`<topic_prefix>/bridge/discover/set`**: Publish `ON` to trigger an immediate LAN discovery scan. While scanning, `discover` reports `"ON"` (ignoring duplicate `ON` commands and snapping premature `OFF` commands back to `"ON"`) until the scan completes and reloads `devices.json`.

### Device State & Commands
- **State topic:** `<topic_prefix>/<type>/<unit_id>/state` *(retained JSON)*
- **Command topics:** `<topic_prefix>/<type>/<unit_id>/<attribute>/set`
  - **All devices:** `power/set` (`ON` / `OFF`)
  - **`dehum`:** `turbo/set` (`ON`/`OFF`), `target/set` (`35` - `85`), `mode_manual/set` (`ON`), `mode_continuous/set` (`ON`/`OFF`), `mode_auto/set` (`ON`/`OFF`)
  - **`ac`:** `mode/set` (`auto`/`cool`/`dry`/`heat`/`fan_only`/`off`), `target/set` (`16.0` - `30.0`), `fan/set` (`auto`/`silent`/`low`/`medium`/`high`/`turbo`), `swing_v/set`, `swing_h/set`, `eco/set`, `boost/set`
  - **`fan`:** `mode/set`, `fan/set`, `oscillate/set`, `child_lock/set`, `display/set`, `humidify/set`, `anion/set`
  - **`humidifier`:** `mode/set`, `fan/set`, `target/set` (`35` - `85`), `display/set`, `disinfect/set`
  - **`air_purifier`:** `mode/set`, `fan/set`, `anion/set`, `standby/set`, `child_lock/set`, `display/set`
  - **`water_heater`:** `target/set` (`30` - `75`), `variable_heating/set`, `whole_tank_heating/set`, `sterilization/set`, `eplus/set`, `sleep/set`
  - **`heat_pump_wh`:** `mode/set`, `target/set` (`35` - `65`), `sterilize/set`, `disinfect/set`, `vacation_mode/set`
  - **`vacuum`:** `clean_mode/set`, `fan_level/set`, `water_level/set`

## Adding a New Device Plugin
Add a `.py` file or subpackage into [`lib/devices/`](lib/devices/README.md) using a subclass of `BaseDeviceHandler`. Methods named `cmd_<subtopic>(self, dev, cmd)` automatically register topic paths on startup. See [`lib/devices/README.md`](lib/devices/README.md) and [`lib/README.md`](lib/README.md) for complete details.

## Tips

### Avoiding Midea SmartHome App Login Alerts
- The Midea SmartHome mobile app only allows one active mobile/API session per account and will notify you (or log out your phone) whenever a new cloud login occurs.
- Although this bridge caches device `token` and `key` values locally in `devices.json` so cloud login only happens when a brand-new appliance is discovered, the cleanest setup is to create a **second Midea SmartHome account** (using a separate email address) for the bridge and share your home/devices with that account in the SmartHome app.

### Adding OEM Brands (MrCool, Danby, Frigidaire, Toshiba, Comfee, Carrier)
- Many OEM Wi-Fi appliances use Midea Wi-Fi modules and protocols under the hood. Pair them directly inside the **Midea SmartHome** app rather than the OEM-branded app so they appear under your SmartHome account for automatic LAN key retrieval.

### DHCP IP Reservations (Recommended)
- Because `midea_bridge.py` connects directly to each appliance's cached IP address in `devices.json`, an appliance whose DHCP lease changes IP (e.g., after a router reboot) will stop responding until the next scheduled `discover_interval` scan, a manual `ON` publish to `<topic_prefix>/bridge/discover/set`, or running `update_devices.py`.
- Assigning static DHCP IP reservations for your Midea appliances in your router prevents IP drift (note that scheduled `discover_interval` scans and `discover/set` still refresh changed IPs for cached devices even if `[midea]` `account` and `password` are left blank).

## Disclaimer
This is an independent, community-developed project and is **not affiliated with, endorsed by, sponsored by, or associated with Midea Group** or any of its subsidiaries or OEM brands (including MrCool, Danby, Frigidaire, Toshiba, Comfee, or Carrier). All product and brand names are trademarks of their respective owners.
