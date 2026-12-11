# Humidifier (`humidifier` - `0xFD`)

## MQTT Topics
- **State topic:** `<topic_prefix>/humidifier/<unit_id>/state` *(retained JSON)*
- **Command topics:** `<topic_prefix>/humidifier/<unit_id>/<command>/set`

## State Payload Example
```json
{
  "unit_id": "6B2225995J",
  "appliance_id": "150633096387696",
  "type": "humidifier",
  "model": "20200012",
  "name": "Upstairs Humidifier",
  "power": "ON",
  "operating_state": "humidifying",
  "mode": "auto",
  "fan_speed": "medium",
  "humidity": 47,
  "target": 55,
  "temperature": 21.0,
  "tank_empty": "OFF",
  "display": "ON",
  "sound": "ON",
  "timer": 0,
  "light": "off",
  "disinfect": "OFF",
  "timestamp": "2026-12-11T02:43:37Z"
}
```

### State Fields

| Field | Values | Notes |
| :--- | :--- | :--- |
| `power` | `ON`, `OFF` | Power state |
| `operating_state` | `off`, `idle`, `humidifying` | Read-only activity state (`humidifying` when actively misting, `idle` when target is reached in `auto` mode, `off` when powered off) |
| `mode` | `manual`, `auto`, `sleep` (or legacy modes) | Operating mode |
| `fan_speed` | `lowest`, `low`, `medium`, `high`, `auto`, `off`, `""` | Active mist/fan level (`""` when idle in `auto` mode) |
| `humidity` | Integer (`%`) | Current ambient relative humidity |
| `target` | `20` - `80` (`%`) | Target humidity setpoint |
| `temperature` | Float (`°C`) | Current ambient temperature |
| `tank_empty` | `ON`, `OFF` | `ON` when water tank needs refilling |
| `display` | `ON`, `OFF` | Front panel LED display state |
| `sound` | `ON`, `OFF` | Panel button beep state |
| `timer` | `0` - `12` (hours) | Read-only auto-off timer (`0` when disabled) |
| `light` | `off`, `red`, `orange`, `yellow`, `green`, `cyan`, `blue`, `purple` | Read-only ambient light state/color |
| `disinfect` | `ON`, `OFF` | UV/disinfection state (on supported models) |

## Set Commands

| Command Topic Suffix | Allowed Values | Notes |
| :--- | :--- | :--- |
| `power/set` | `ON`, `OFF` | Turns humidifier on or off |
| `mode/set` | `manual`, `auto`, `continuous`, `living_room`, `bed_room`, `kitchen`, `sleep` | Available modes vary by model |
| `fan/set` | `lowest`, `low`, `medium`, `high`, `auto`, `off` | Mist output / fan level |
| `target/set` | `20` - `80` (e.g., `50` or `50%`) | Clamped to `20` - `80` (1% increments) |
| `display/set` | `bright`, `dim`, `off`, `ON`, `OFF` | `ON` maps to `bright`; `OFF` maps to `off` |
| `sound/set` | `ON`, `OFF` | Enables or mutes panel button beeps |
| `disinfect/set` | `ON`, `OFF` | Enables UV/disinfection mode (on supported models) |

## Model Notes
- **Midea `MSU16UW6SW` (model `20200012`, protocol v2):** Reports all state fields above (`operating_state`, `mode`, `fan_speed`, `humidity`, `target`, `temperature`, `tank_empty`, `display`, `sound`, `timer`, and `light`) in real time, and supports `power/set`, `fan/set`, and `display/set` over LAN (`0x48`). Switching modes (`manual`/`auto`/`sleep`), adjusting `target`, toggling `sound`, or changing `timer`/`light` on this model uses a newer sub-protocol and is controlled via the Midea SmartHome app or front panel.
