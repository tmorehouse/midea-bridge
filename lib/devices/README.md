# Device Plugins (`lib/devices/`)

Each supported Midea appliance type lives in its own subpackage (`lib/devices/<type>/__init__.py`) alongside its MQTT topic documentation (`lib/devices/<type>/README.md`).

## How Auto-Discovery Works
On startup, `lib/devices/__init__.py` scans all modules and subpackages in `lib/devices/` and registers any subclass of `BaseDeviceHandler` (defined in `base.py`) that sets `DEVICE_TYPE` and `RAW_TYPE`:

- **`HANDLERS`**: Maps `DEVICE_TYPE` (e.g., `"dehum"`) to the handler instance.
- **`HANDLERS_BY_RAW_TYPE`**: Maps the Midea hex device byte (e.g., `0xA1`) to the handler instance for LAN discovery.
- **`CAPABILITIES`**: Populates the `capabilities` object published on `<topic_prefix>/bridge`.

## Writing a New Device Handler
1. Create `lib/devices/<type>/__init__.py` subclassing `BaseDeviceHandler` from `..base`:
   - Set `DEVICE_TYPE = "<type>"` and `RAW_TYPE = 0xXX`.
   - Implement `build_state(self, unit, attrs)` returning a dict (starting from `self.base_state(unit, attrs)`), or `None` if core attributes are not yet populated.
   - Define `async def cmd_<subtopic>(self, dev, cmd)` methods for each writable attribute (`cmd_power` is already inherited from `BaseDeviceHandler`). Any `cmd_<subtopic>` method automatically subscribes to `<topic_prefix>/<type>/<unit_id>/<subtopic>/set`.
2. Add `lib/devices/<type>/README.md` documenting its state payload and `/set` commands, and add a row to the table in the root `README.md`.
