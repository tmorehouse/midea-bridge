from ..base import BaseDeviceHandler

MODE_INT_TO_STR = {
    0: "off",
    1: "auto",
    2: "cool",
    3: "dry",
    4: "heat",
    5: "fan_only",
}

MODE_STR_TO_INT = {
    "off": 0,
    "auto": 1,
    "cool": 2,
    "dry": 3,
    "heat": 4,
    "fan": 5,
    "fan_only": 5,
}

FAN_STR_TO_INT = {
    "auto": 102,
    "silent": 20,
    "low": 40,
    "medium": 60,
    "med": 60,
    "high": 80,
    "turbo": 100,
    "max": 100,
}


def normalize_mode_name(raw_mode):
    if isinstance(raw_mode, int):
        return MODE_INT_TO_STR.get(raw_mode, str(raw_mode))
    text = str(raw_mode or "").strip().lower()
    if text.isdigit():
        return MODE_INT_TO_STR.get(int(text), text)
    return "fan_only" if text == "fan" else text


def normalize_fan_name(raw_fan):
    if isinstance(raw_fan, str):
        text = raw_fan.strip().lower()
        if not text.isdigit():
            return text
        raw_fan = int(text)
    if isinstance(raw_fan, (int, float)):
        speed = int(raw_fan)
        if speed == 102 or speed == 0:
            return "auto"
        if speed <= 20:
            return "silent"
        if speed <= 40:
            return "low"
        if speed <= 60:
            return "medium"
        if speed <= 80:
            return "high"
        return "turbo"
    return "auto"


def parse_fan_speed(raw_cmd):
    text = raw_cmd.strip().lower()
    if text in FAN_STR_TO_INT:
        return FAN_STR_TO_INT[text]
    try:
        val = int(float(text.rstrip("%")))
        if val == 102:
            return 102
        return max(1, min(100, val))
    except ValueError:
        return None


def parse_target_temp(raw_cmd):
    try:
        val = float(raw_cmd.strip())
    except ValueError:
        return None
    clamped = max(16.0, min(30.0, val))
    return round(clamped * 2.0) / 2.0


class ACDeviceHandler(BaseDeviceHandler):
    DEVICE_TYPE = "ac"
    RAW_TYPE = 0xAC

    def build_state(self, unit, attrs):
        indoor_temp = attrs.get("indoor_temperature")
        target_temp = attrs.get("target_temperature")
        if indoor_temp is None and target_temp is None:
            return None
        outdoor_temp = attrs.get("outdoor_temperature")
        power_on = bool(attrs.get("power"))
        mode_name = normalize_mode_name(attrs.get("mode")) if power_on else "off"

        state = self.base_state(unit, attrs)
        state.update({
            "mode": mode_name,
            "target_temperature": round(float(target_temp), 1) if target_temp is not None else "",
            "indoor_temperature": round(float(indoor_temp), 1) if indoor_temp is not None else "",
            "outdoor_temperature": round(float(outdoor_temp), 1) if outdoor_temp is not None else "",
            "fan_speed": normalize_fan_name(attrs.get("fan_speed")),
            "swing_vertical": "ON" if attrs.get("swing_vertical") else "OFF",
            "swing_horizontal": "ON" if attrs.get("swing_horizontal") else "OFF",
            "eco_mode": "ON" if attrs.get("eco_mode") else "OFF",
            "boost_mode": "ON" if attrs.get("boost_mode") else "OFF",
            "sleep_mode": "ON" if attrs.get("sleep_mode") else "OFF",
            "aux_heating": "ON" if attrs.get("aux_heating") else "OFF",
            "error_code": int(attrs.get("error_code") or 0),
        })
        return state

    async def cmd_mode(self, dev, cmd):
        mode_key = cmd.strip().lower()
        if mode_key == "off":
            await self._set_attr(dev, "power", False)
        elif mode_key in MODE_STR_TO_INT:
            if not dev.attributes.get("power"):
                await self._set_attr(dev, "power", True)
            await self._set_attr(dev, "mode", MODE_STR_TO_INT[mode_key])

    async def cmd_target(self, dev, cmd):
        temp_val = parse_target_temp(cmd)
        if temp_val is not None:
            await self._set_attr(dev, "target_temperature", temp_val)

    async def cmd_fan(self, dev, cmd):
        fan_val = parse_fan_speed(cmd)
        if fan_val is not None:
            await self._set_attr(dev, "fan_speed", fan_val)

    async def cmd_swing_v(self, dev, cmd):
        await self._set_attr(dev, "swing_vertical", cmd == "ON")

    async def cmd_swing_h(self, dev, cmd):
        await self._set_attr(dev, "swing_horizontal", cmd == "ON")

    async def cmd_eco(self, dev, cmd):
        await self._set_attr(dev, "eco_mode", cmd == "ON")

    async def cmd_boost(self, dev, cmd):
        await self._set_attr(dev, "boost_mode", cmd == "ON")
