# Dehumidifier (`dehum` - `0xA1`)

## MQTT Topics
- **State topic:** `<topic_prefix>/dehum/<unit_id>/state` *(retained JSON)*
- **Command topics:** `<topic_prefix>/dehum/<unit_id>/<command>/set`

## State Payload Example
```json
{
  "unit_id": "6C2224Z7BN",
  "appliance_id": "123456789012345",
  "type": "dehum",
  "model": "11011",
  "name": "Dehumidifier",
  "power": "ON",
  "turbo": "OFF",
  "mode": "manual",
  "mode_manual": "ON",
  "mode_continuous": "OFF",
  "mode_auto": "OFF",
  "humidity": 52,
  "target": 50,
  "temperature": 21.5,
  "tank_full": "OFF",
  "filter_clean": "OFF",
  "timestamp": "2026-12-07T09:01:46Z"
}
```

## Set Commands

| Command | Allowed Values | Notes |
| :--- | :--- | :--- |
| `power/set` | `ON`, `OFF` | Turns unit on or off |
| `turbo/set` | `ON`, `OFF` | Sets fan speed to `high` (`ON`) or `low` (`OFF`) |
| `target/set` | `35` - `85` (e.g., `50` or `50%`) | Clamped to `35` - `85` and rounded to nearest `5` |
| `mode/set` | `manual`, `continuous`, `auto` | Sets operating mode directly |
| `mode_manual/set` | `ON` | Switches operating mode to `manual` |
| `mode_continuous/set` | `ON`, `OFF` | `ON` sets `continuous`; `OFF` returns to `manual` |
| `mode_auto/set` | `ON`, `OFF` | `ON` sets `auto`; `OFF` returns to `manual` |
