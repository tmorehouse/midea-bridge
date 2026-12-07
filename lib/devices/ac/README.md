# Air Conditioner / Mini-Split Heat Pump (`ac` - `0xAC`)

## MQTT Topics
- **State topic:** `<topic_prefix>/ac/<unit_id>/state` *(retained JSON)*
- **Command topics:** `<topic_prefix>/ac/<unit_id>/<command>/set`

## State Payload Example
```json
{
  "unit_id": "6C2224Z7BN",
  "appliance_id": "123456789012345",
  "type": "ac",
  "model": "10200",
  "name": "Living Room Mini Split",
  "power": "ON",
  "mode": "heat",
  "target_temperature": 21.5,
  "indoor_temperature": 20.5,
  "outdoor_temperature": -4.0,
  "fan_speed": "auto",
  "swing_vertical": "OFF",
  "swing_horizontal": "OFF",
  "eco_mode": "OFF",
  "boost_mode": "OFF",
  "sleep_mode": "OFF",
  "aux_heating": "OFF",
  "error_code": 0,
  "timestamp": "2026-12-07T09:01:46Z"
}
```

## Set Commands

| Command Topic Suffix | Allowed Values | Notes |
| :--- | :--- | :--- |
| `power/set` | `ON`, `OFF` | Turns unit on or off |
| `mode/set` | `auto`, `cool`, `dry`, `heat`, `fan_only`, `off` | Powers on automatically for active modes; `off` powers off |
| `target/set` | `16.0` - `30.0` (e.g., `21` or `21.5`) | Temperature in °C, rounded to nearest `0.5` |
| `fan/set` | `auto`, `silent`, `low`, `medium`, `high`, `turbo`, or `1` - `100` | Named presets map to `102`, `20`, `40`, `60`, `80`, `100` |
| `swing_v/set` | `ON`, `OFF` | Vertical louver swing |
| `swing_h/set` | `ON`, `OFF` | Horizontal louver swing |
| `eco/set` | `ON`, `OFF` | Eco energy-saving mode |
| `boost/set` | `ON`, `OFF` | Boost / turbo heating or cooling |
