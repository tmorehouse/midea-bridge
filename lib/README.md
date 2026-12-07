# Internal Library (`lib/`)

Core modules shared by `midea_bridge.py` and `update_devices.py`:

- **`config.py`**: Loads `midea_bridge.config` (stripping `#` and `;` inline comments), resolves relative paths, parses human-readable durations (`s`, `m`, `h`, `d`, `w`), and defines `VERSION`.
- **`device_discovery.py`**: Discovers Midea appliances on the local LAN via UDP broadcast (with configurable retries and exponential backoff), encodes appliance IDs into 10-character Modified Base32 `unit_id` values, caches `token`/`key` credentials locally in `devices.json`, and fetches missing cloud keys only when brand-new appliances appear.
- **`devices/`**: Self-contained device handler plugins (see [`lib/devices/README.md`](devices/README.md)).
