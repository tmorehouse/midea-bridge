# Air Purifier (`air_purifier` - `0xFC`)

## MQTT Topics
- **State topic:** `<topic_prefix>/air_purifier/<unit_id>/state` *(retained JSON)*
- **Command topics:** `<topic_prefix>/air_purifier/<unit_id>/<command>/set`

## State Payload Example
```json
{
  "unit_id": "6C2224Z7BN",
  "appliance_id": "123456789012345",
  "type": "air_purifier",
  "model": "10003",
  "name": "Office Air Purifier",
  "power": "ON",
  "mode": "auto",
  "fan_speed": "low",
  "pm25": 8,
  "tvoc": 0.12,
  "hcho": 0.01,
  "filter1_life": 84,
  "filter2_life": 90,
  "anion": "ON",
  "standby": "OFF",
  "child_lock": "OFF",
  "display": "ON",
  "timestamp": "2026-12-07T09:01:46Z"
}
```

## Set Commands

| Command Topic Suffix | Allowed Values | Notes |
| :--- | :--- | :--- |
| `power/set` | `ON`, `OFF` | Turns purifier on or off |
| `mode/set` | `standby`, `auto`, `manual`, `sleep`, `fast`, `smoke` | Operating mode |
| `fan/set` | `auto`, `standby`, `low`, `medium`, `high` | Fan speed level |
| `anion/set` | `ON`, `OFF` | Ionizer toggle |
| `standby/set` | `ON`, `OFF` | Standby mode toggle |
| `child_lock/set` | `ON`, `OFF` | Locks physical buttons |
| `display/set` | `ON`, `OFF` | Turns LED display on or off |
