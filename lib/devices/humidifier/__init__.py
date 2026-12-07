from ..base import BaseDeviceHandler


def normalize_target_humidity(raw_cmd):
    cleaned = raw_cmd.strip().rstrip("%").strip()
    try:
        val = float(cleaned)
    except ValueError:
        return None
    clamped = max(35.0, min(85.0, val))
    return int(round(clamped / 5.0) * 5)


class HumidifierDeviceHandler(BaseDeviceHandler):
    DEVICE_TYPE = "humidifier"
    RAW_TYPE = 0xFD

    def build_state(self, unit, attrs):
        cur_hum = attrs.get("current_humidity")
        target_hum = attrs.get("target_humidity")
        if cur_hum is None and target_hum is None:
            return None
        cur_temp = attrs.get("current_temperature")
        tank_val = attrs.get("tank")
        state = self.base_state(unit, attrs)
        state.update({
            "mode": str(attrs.get("mode") or "").strip().lower(),
            "fan_speed": str(attrs.get("fan_speed") or "").strip().lower(),
            "humidity": int(cur_hum) if cur_hum is not None else "",
            "target": int(target_hum) if target_hum is not None else "",
            "temperature": round(float(cur_temp), 1) if cur_temp is not None else "",
            "tank_empty": "ON" if tank_val == 0 else "OFF",
            "display": "ON" if attrs.get("screen_display") else "OFF",
            "disinfect": "ON" if attrs.get("disinfect") else "OFF",
        })
        return state

    async def cmd_mode(self, dev, cmd):
        mode_val = cmd.strip().lower()
        if mode_val:
            await self._set_attr(dev, "mode", mode_val)

    async def cmd_fan(self, dev, cmd):
        fan_val = cmd.strip().lower()
        if fan_val:
            await self._set_attr(dev, "fan_speed", fan_val)

    async def cmd_target(self, dev, cmd):
        target_val = normalize_target_humidity(cmd)
        if target_val is not None:
            await self._set_attr(dev, "target_humidity", target_val)

    async def cmd_display(self, dev, cmd):
        await self._set_attr(dev, "screen_display", cmd == "ON")

    async def cmd_disinfect(self, dev, cmd):
        await self._set_attr(dev, "disinfect", cmd == "ON")
