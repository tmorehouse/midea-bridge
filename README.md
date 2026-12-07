# Midea Local-to-MQTT Bridge

A lightweight, modular Python daemon that bridges Midea (and Midea OEM brands such as MrCool, Danby, Frigidaire, Toshiba, Comfee, and Carrier) local LAN appliances to an MQTT broker - with **zero cloud dependency during normal operation**.

## Features
- **Local LAN polling & control:** Uses `midea-local` over your local network for fast, reliable state updates and commands.
- **Local-first credential caching:** Only logs into the Midea SmartHome cloud when a brand-new appliance (without cached `token`/`key` in `devices.json`) is discovered on your LAN - preventing mobile app session logouts and login alerts.
- **Plugin architecture (`lib/devices/`):** Dynamically discovers and registers device handlers on startup, populating `capabilities` automatically on `<topic_prefix>/bridge`.
- **Built-in periodic & on-demand discovery:** Automatically rescans on `discover_interval` (e.g., `7d`) with UDP retry/backoff, and supports on-demand discovery via `<topic_prefix>/bridge/discover/set` (`ON`).
- **Compact Modified Base32 `unit_id`:** Encodes Midea's numeric appliance IDs into short 10-character Crockford-style IDs (`2-9`, `A-Z` excluding `I`, `L`, `O`, `0`, `1`).

## Supported Appliance Plugins (`lib/devices/`)

| Device Type | Raw Hex | Plugin & Documentation | Description |
| :--- | :--- | :--- | :--- |
| `dehum` | `0xA1` | [`lib/devices/dehum/`](lib/devices/dehum/README.md) | Dehumidifier |
| `ac` | `0xAC` | [`lib/devices/ac/`](lib/devices/ac/README.md) | Air Conditioner / Mini-Split Heat Pump |
| `fan` | `0xFA` | [`lib/devices/fan/`](lib/devices/fan/README.md) | Smart Fan |
| `humidifier` | `0xFD` | [`lib/devices/humidifier/`](lib/devices/humidifier/README.md) | Humidifier |
| `air_purifier` | `0xFC` | [`lib/devices/air_purifier/`](lib/devices/air_purifier/README.md) | Air Purifier |
| `water_heater` | `0xE2` | [`lib/devices/water_heater/`](lib/devices/water_heater/README.md) | Electric Tank Water Heater |
| `heat_pump_wh` | `0xCD` | [`lib/devices/heat_pump_wh/`](lib/devices/heat_pump_wh/README.md) | Heat Pump Water Heater |
| `vacuum` | `0xB8` | [`lib/devices/vacuum/`](lib/devices/vacuum/README.md) | Robot Vacuum |

## Installation

1. **Clone and create a virtual environment:**
   ```bash
   git clone https://github.com/tmorehouse/midea-bridge.git
   cd midea-bridge
   python3 -m venv venv
   ./venv/bin/pip install -r requirements.txt
   ```

2. **Configure credentials & intervals:**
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

## CLI Usage
Both entrypoints accept `-c` / `--config` (defaulting to `./midea_bridge.config`):
```bash
./venv/bin/python midea_bridge.py -c /path/to/midea_bridge.config
./venv/bin/python update_devices.py -c /path/to/midea_bridge.config
```

## MQTT Topics

### Bridge Status & Discovery
- **`<topic_prefix>/bridge`** *(retained JSON)*:
  ```json
  {
    "status": "online",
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
Drop a new `.py` file (or subpackage `lib/devices/<type>/__init__.py` with its own `README.md`) into `lib/devices/` containing a subclass of `BaseDeviceHandler` with `DEVICE_TYPE` and `RAW_TYPE` defined. Any method named `cmd_<subtopic>(self, dev, cmd)` automatically registers `<topic_prefix>/<type>/<unit_id>/<subtopic>/set` on startup.

## Disclaimer
This is an independent, community-developed project and is **not affiliated with, endorsed by, sponsored by, or associated with Midea Group** or any of its subsidiaries or OEM brands (including MrCool, Danby, Frigidaire, Toshiba, Comfee, or Carrier). All product and brand names are trademarks of their respective owners.
