from ..base import BaseDeviceHandler

MODE_INT_TO_STR = {
    0: "normal",
    1: "normal",
    2: "natural",
    3: "sleep",
    4: "comfort",
    5: "silent",
}

MODE_STR_TO_INT = {
    "normal": 1,
    "natural": 2,
    "sleep": 3,
    "comfort": 4,
    "silent": 5,
}

FAN_STR_TO_INT = {
    "auto": 0,
    "low": 1,
    "medium": 2,
    "med": 2,
    "high": 3,
}


def normalize_fan_mode(raw_mode):
    if isinstance(raw_mode, int):
        return MODE_INT_TO_STR.get(raw_mode, str(raw_mode))
    text = str(raw_mode or "").strip().lower()
    if text.isdigit():
        return MODE_INT_TO_STR.get(int(text), text)
    return text or "normal"


def parse_fan_speed(raw_cmd):
    text = raw_cmd.strip().lower()
    if text in FAN_STR_TO_INT:
        return FAN_STR_TO_INT[text]
    try:
        return max(0, min(100, int(float(text.rstrip("%")))))
    except ValueError:
        return None


class FanDeviceHandler(BaseDeviceHandler):
    DEVICE_TYPE = "fan"
    RAW_TYPE = 0xFA

    def build_state(self, unit, attrs):
        if attrs.get("fan_speed") is None and attrs.get("mode") is None:
            return None
        state = self.base_state(unit, attrs)
        state.update({
            "mode": normalize_fan_mode(attrs.get("mode")),
            "fan_speed": int(attrs.get("fan_speed") or 0),
            "oscillate": "ON" if attrs.get("oscillate") else "OFF",
            "child_lock": "ON" if attrs.get("child_lock") else "OFF",
            "display": "ON" if attrs.get("display_on_off") else "OFF",
            "humidify": "ON" if attrs.get("humidify") else "OFF",
            "anion": "ON" if attrs.get("anion") else "OFF",
            "error_code": int(attrs.get("error_code") or 0),
        })
        return state

    async def cmd_mode(self, dev, cmd):
        mode_key = cmd.strip().lower()
        if mode_key in MODE_STR_TO_INT:
            await self._set_attr(dev, "mode", MODE_STR_TO_INT[mode_key])

    async def cmd_fan(self, dev, cmd):
        speed_val = parse_fan_speed(cmd)
        if speed_val is not None:
            await self._set_attr(dev, "fan_speed", speed_val)

    async def cmd_oscillate(self, dev, cmd):
        await self._set_attr(dev, "oscillate", cmd == "ON")

    async def cmd_child_lock(self, dev, cmd):
        await self._set_attr(dev, "child_lock", cmd == "ON")

    async def cmd_display(self, dev, cmd):
        await self._set_attr(dev, "display_on_off", cmd == "ON")

    async def cmd_humidify(self, dev, cmd):
        await self._set_attr(dev, "humidify", cmd == "ON")

    async def cmd_anion(self, dev, cmd):
        await self._set_attr(dev, "anion", cmd == "ON")
