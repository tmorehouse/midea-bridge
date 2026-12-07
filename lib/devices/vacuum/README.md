# Robot Vacuum (`vacuum` - `0xB8`)

## MQTT Topics
- **State topic:** `<topic_prefix>/vacuum/<unit_id>/state` *(retained JSON)*
- **Command topics:** `<topic_prefix>/vacuum/<unit_id>/<command>/set`

## State Payload Example
```json
{
  "unit_id": "6C2224Z7BN",
  "appliance_id": "123456789012345",
  "type": "vacuum",
  "model": "10006",
  "name": "Robot Vacuum",
  "power": "OFF",
  "work_status": "charging_on_dock",
  "clean_mode": "auto",
  "fan_level": "normal",
  "water_level": "low",
  "battery": 100,
  "area": 34,
  "work_time": 28,
  "error": "no",
  "timestamp": "2026-12-07T09:01:46Z"
}
```

## Set Commands

| Command Topic Suffix | Allowed Values | Notes |
| :--- | :--- | :--- |
| `power/set` | `ON`, `OFF` | `ON` starts `auto` cleaning; `OFF` sets `clean_mode` to `none` |
| `clean_mode/set` | `auto`, `arc`, `edge`, `random`, `area`, `emphases`, `screw`, `bed`, `wide_screw`, `zone_index`, `zone_rect`, `path`, `none` | Cleaning pattern / mode |
| `fan_level/set` | `off`, `soft`, `low`, `normal`, `high`, `super` | Vacuum suction power |
| `water_level/set` | `off`, `low`, `normal`, `high` | Electronic mop water tank flow rate (on combo mop models) |
