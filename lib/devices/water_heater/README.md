# Electric Tank Water Heater (`water_heater` - `0xE2`)

## MQTT Topics
- **State topic:** `<topic_prefix>/water_heater/<unit_id>/state` *(retained JSON)*
- **Command topics:** `<topic_prefix>/water_heater/<unit_id>/<command>/set`

## State Payload Example
```json
{
  "unit_id": "6C2224Z7BN",
  "appliance_id": "123456789012345",
  "type": "water_heater",
  "model": "10004",
  "name": "Water Heater",
  "power": "ON",
  "current_temperature": 54.0,
  "target_temperature": 55.0,
  "heating": "OFF",
  "keep_warm": "ON",
  "variable_heating": "OFF",
  "whole_tank_heating": "ON",
  "sterilization": "OFF",
  "eplus": "OFF",
  "sleep": "OFF",
  "heating_time_remaining": 0,
  "error_code": 0,
  "timestamp": "2026-12-07T09:01:46Z"
}
```

## Set Commands

| Command Topic Suffix | Allowed Values | Notes |
| :--- | :--- | :--- |
| `power/set` | `ON`, `OFF` | Turns water heater on or off |
| `target/set` | `30.0` - `75.0` | Target water temperature in °C |
| `variable_heating/set` | `ON`, `OFF` | Variable power heating mode |
| `whole_tank_heating/set` | `ON`, `OFF` | Full-tank heating mode |
| `sterilization/set` | `ON`, `OFF` | High-temperature sterilization cycle |
| `eplus/set` | `ON`, `OFF` | E+ energy-saving mode |
| `sleep/set` | `ON`, `OFF` | Sleep mode |
