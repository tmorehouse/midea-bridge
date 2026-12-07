# Heat Pump Water Heater (`heat_pump_wh` - `0xCD`)

## MQTT Topics
- **State topic:** `<topic_prefix>/heat_pump_wh/<unit_id>/state` *(retained JSON)*
- **Command topics:** `<topic_prefix>/heat_pump_wh/<unit_id>/<command>/set`

## State Payload Example
```json
{
  "unit_id": "6C2224Z7BN",
  "appliance_id": "123456789012345",
  "type": "heat_pump_wh",
  "model": "10005",
  "name": "Heat Pump Water Heater",
  "power": "ON",
  "mode": "energy_save",
  "current_temperature": 51.0,
  "target_temperature": 52.0,
  "outdoor_temperature": 14.5,
  "heat": "ON",
  "elec_heat": "OFF",
  "sterilize": "OFF",
  "disinfect": "OFF",
  "vacation_mode": "OFF",
  "error_code": 0,
  "timestamp": "2026-12-07T09:01:46Z"
}
```

## Set Commands

| Command Topic Suffix | Allowed Values | Notes |
| :--- | :--- | :--- |
| `power/set` | `ON`, `OFF` | Turns heat pump water heater on or off |
| `mode/set` | `energy_save`, `standard`, `dual`, `smart`, `vacation`, `hybrid`, `e_heater`, `heat_pump`, `boost`, `silent` | Available modes depend on model |
| `target/set` | `35.0` - `65.0` | Target water temperature in °C |
| `sterilize/set` | `ON`, `OFF` | Sterilization cycle |
| `disinfect/set` | `ON`, `OFF` | Disinfection cycle |
| `vacation_mode/set` | `ON`, `OFF` | Vacation setback mode |
