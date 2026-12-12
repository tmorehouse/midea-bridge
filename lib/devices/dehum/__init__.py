from ..base import BaseDeviceHandler


def normalize_target_humidity(raw_cmd):
    cleaned = raw_cmd.strip().rstrip("%").strip()
    try:
        val = float(cleaned)
    except ValueError:
        return None
    clamped = max(35.0, min(85.0, val))
    return int(round(clamped / 5.0) * 5)


def is_turbo_speed(fan_speed):
    if isinstance(fan_speed, str):
        return fan_speed.strip().lower() in ("high", "turbo", "max")
    if isinstance(fan_speed, (int, float)):
        return fan_speed >= 60
    return False


class DehumHandler(BaseDeviceHandler):
    DEVICE_TYPE = "dehum"
    RAW_TYPE = 0xA1

    def build_state(self, unit, attrs):
        cur_hum = attrs.get("current_humidity")
        if cur_hum is None:
            return None
        target_hum = attrs.get("target_humidity")
        cur_temp = attrs.get("current_temperature")
        cur_mode = str(attrs.get("mode") or "").strip().lower()
        state = self.base_state(unit, attrs)
        state.update({
            "turbo": "ON" if is_turbo_speed(attrs.get("fan_speed")) else "OFF",
            "mode": cur_mode,
            "mode_manual": "ON" if cur_mode == "manual" else "OFF",
            "mode_continuous": "ON" if cur_mode == "continuous" else "OFF",
            "mode_auto": "ON" if cur_mode == "auto" else "OFF",
            "humidity": int(cur_hum),
            "target": int(target_hum) if target_hum is not None else "",
            "temperature": round(float(cur_temp), 1) if cur_temp is not None else "",
            "tank_full": "ON" if attrs.get("tank_full") else "OFF",
            "filter_clean": "ON" if attrs.get("filter_cleaning_reminder") else "OFF",
        })
        return state

    async def cmd_turbo(self, dev, cmd):
        await self._set_attr(dev, "fan_speed", "high" if cmd == "ON" else "low")

    async def cmd_target(self, dev, cmd):
        target_val = normalize_target_humidity(cmd)
        if target_val is not None:
            await self._set_attr(dev, "target_humidity", target_val)

    async def cmd_mode(self, dev, cmd):
        mode_val = cmd.strip().lower()
        if mode_val in ("manual", "continuous", "auto"):
            await self._set_attr(dev, "mode", mode_val)

    async def cmd_mode_manual(self, dev, cmd):
        await self._set_attr(dev, "mode", "manual")

    async def cmd_mode_continuous(self, dev, cmd):
        await self._set_attr(dev, "mode", "continuous" if cmd == "ON" else "manual")

    async def cmd_mode_auto(self, dev, cmd):
        await self._set_attr(dev, "mode", "auto" if cmd == "ON" else "manual")
