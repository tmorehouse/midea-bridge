# Humidifier (`humidifier` - `0xFD`)

## MQTT Topics
- **State topic:** `<topic_prefix>/humidifier/<unit_id>/state` *(retained JSON)*
- **Command topics:** `<topic_prefix>/humidifier/<unit_id>/<command>/set`

## State Payload Example
```json
{
  "unit_id": "6C2224Z7BN",
  "appliance_id": "123456789012345",
  "type": "humidifier",
  "model": "10002",
  "name": "Nursery Humidifier",
  "power": "ON",
  "mode": "auto",
  "fan_speed": "medium",
  "humidity": 44,
  "target": 50,
  "temperature": 21.0,
  "tank_empty": "OFF",
  "display": "ON",
  "disinfect": "OFF",
  "timestamp": "2026-12-07T09:01:46Z"
}
```

## Set Commands

| Command Topic Suffix | Allowed Values | Notes |
| :--- | :--- | :--- |
| `power/set` | `ON`, `OFF` | Turns humidifier on or off |
| `mode/set` | `manual`, `auto`, `continuous`, `living_room`, `bed_room`, `kitchen`, `sleep` | Available modes vary by model |
| `fan/set` | `lowest`, `low`, `medium`, `high`, `auto`, `off` | Mist output / fan level |
| `target/set` | `35` - `85` (e.g., `50` or `50%`) | Clamped to `35` - `85` and rounded to nearest `5` |
| `display/set` | `ON`, `OFF` | Turns display panel on or off |
| `disinfect/set` | `ON`, `OFF` | Enables UV/disinfection mode (on supported models) |
