# Smart Fan (`fan` - `0xFA`)

## MQTT Topics
- **State topic:** `<topic_prefix>/fan/<unit_id>/state` *(retained JSON)*
- **Command topics:** `<topic_prefix>/fan/<unit_id>/<command>/set`

## State Payload Example
```json
{
  "unit_id": "6C2224Z7BN",
  "appliance_id": "123456789012345",
  "type": "fan",
  "model": "10001",
  "name": "Bedroom Fan",
  "power": "ON",
  "mode": "normal",
  "fan_speed": 2,
  "oscillate": "ON",
  "child_lock": "OFF",
  "display": "ON",
  "humidify": "OFF",
  "anion": "OFF",
  "error_code": 0,
  "timestamp": "2026-12-07T09:01:46Z"
}
```

## Set Commands

| Command Topic Suffix | Allowed Values | Notes |
| :--- | :--- | :--- |
| `power/set` | `ON`, `OFF` | Turns fan on or off |
| `mode/set` | `normal`, `natural`, `sleep`, `comfort`, `silent` | Operating breeze profile |
| `fan/set` | `auto`, `low`, `medium`, `high`, or `0` - `100` | Named presets map to `0`, `1`, `2`, `3` |
| `oscillate/set` | `ON`, `OFF` | Enables or disables horizontal oscillation |
| `child_lock/set` | `ON`, `OFF` | Locks physical control buttons |
| `display/set` | `ON`, `OFF` | Turns LED display on or off |
| `humidify/set` | `ON`, `OFF` | Misting / humidify feature (on supported models) |
| `anion/set` | `ON`, `OFF` | Ionizer feature (on supported models) |
