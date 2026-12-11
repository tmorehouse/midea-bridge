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
  "warm": "OFF",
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
| `mode` | `manual`, `auto`, `sleep` | Operating mode |
| `fan_speed` | `lowest`, `low`, `medium`, `high`, `auto`, `off` | Active mist/fan level (`off` when idle or powered off) |
| `warm` | `ON`, `OFF` | Read-only warm mist heating state |
| `humidity` | Integer (`%`) | Current ambient relative humidity |
| `target` | `20` - `80` (`%`) | Target humidity setpoint (retains last `auto` setpoint when in `manual` mode) |
| `temperature` | Float (`°C`) | Current ambient temperature |
| `tank_empty` | `ON`, `OFF` | `ON` when water tank needs refilling |
| `display` | `ON`, `OFF` | Front panel LED display state |
| `sound` | `ON`, `OFF` | Panel button beep state |
| `timer` | `0` - `12` (hours) | Currently read-only auto-off timer (`0` when disabled) |
| `light` | `none`, `off`, `red`, `orange`, `yellow`, `green`, `cyan`, `blue`, `purple` | Currently read-only ambient light state/color (`none` on models without light) |
| `disinfect` | `ON`, `OFF` | UV/disinfection state (on supported models) |

## Set Commands

| Command | Allowed Values | Notes |
| :--- | :--- | :--- |
| `power/set` | `ON`, `OFF` | Turns humidifier on or off |
| `mode/set` | `manual`, `auto`, `sleep` | Operating mode (on supported models) |
| `fan/set` | `lowest`, `low`, `medium`, `high`, `auto`, `off` | Mist output / fan level (no effect when `mode` is `auto`) |
| `target/set` | `20` - `80` (e.g., `50` or `50%`) | Clamped to `20` - `80` (1% increments, on supported models) |
| `display/set` | `bright`, `dim`, `off`, `ON`, `OFF` | `ON` maps to `bright`; `OFF` maps to `off` (on supported models) |
| `sound/set` | `ON`, `OFF` | Enables or mutes panel button beeps (on supported models) |
| `disinfect/set` | `ON`, `OFF` | Enables UV/disinfection mode (on supported models) |

## Model Notes
- **Midea `SCK-3A60W` (`MSU16UW6SW`, model `20200012`, protocol v2):** Reports all state fields above (`operating_state`, `mode`, `fan_speed`, `warm`, `humidity`, `target`, `temperature`, `tank_empty`, `display`, `sound`, `timer`, and `light`) in real time, and supports `power/set` and `fan/set` over LAN (note: `fan/set` has no effect while `mode` is `auto`). This model does not have a UV/disinfection feature (`disinfect` stays `OFF`). `mode`, `target`, `warm`, `display`, `sound`, `timer`, and `light` are currently read-only on this model and controlled via the Midea SmartHome app or front panel (sending legacy `0x48` commands—including `power/set` `OFF`/`ON` from off or unsupported setters like `target/set`—will switch the unit from `auto` to `manual` mode; redundant `power/set` `ON` commands are ignored when already powered on).
