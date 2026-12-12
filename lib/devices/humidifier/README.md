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
| `timer` | `0` - `720` (minutes) | Currently read-only auto-off timer remaining minutes (`0` when disabled) |
| `light` | `none`, `off`, `red`, `orange`, `yellow`, `green`, `cyan`, `blue`, `purple` | Currently read-only ambient light state/color (`none` on models without light) |
| `disinfect` | `ON`, `OFF` | UV/disinfection state (on supported models) |

## Set Commands

| Command | Allowed Values | Notes |
| :--- | :--- | :--- |
| `power/set` | `ON`, `OFF` | Turns humidifier on or off while preserving active `mode` |
| `mode/set` | `manual`, `auto`, `sleep` | Operating mode |
| `fan/set` | `lowest`, `low`, `medium`, `high`, `auto`, `off` | Mist output / fan level (only applies in `manual` mode) |
| `target/set` | `20` - `80` (e.g., `50` or `50%`) | Clamped to `20` - `80` (1% increments) |
| `display/set` | `bright`, `dim`, `off`, `ON`, `OFF` | `ON`/`bright`/`dim` turns LED display on; `OFF`/`off` turns it off |
| `sound/set` | `ON`, `OFF` | Enables or mutes panel button beeps |
| `disinfect/set` | `ON`, `OFF` | Enables UV/disinfection mode (on supported models) |

## Model Notes
- **Midea `SCK-3A60W` (`MSU16UW6SW`, model `20200012`, protocol v2):** Supports `power/set`, `mode/set`, `fan/set`, `target/set`, `display/set`, and `sound/set` over LAN via the 27-byte `0x48` protocol v2 control frame while preserving active operating mode across `power/set` `OFF`/`ON` cycles. `warm`, `timer`, and `light` are currently read-only (`warm` and `light` are controlled via the Midea SmartHome app or front panel), and this model does not have a UV/disinfection feature (`disinfect` stays `OFF`).
