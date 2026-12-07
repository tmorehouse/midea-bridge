from ..base import BaseDeviceHandler


class AirPurifierDeviceHandler(BaseDeviceHandler):
    DEVICE_TYPE = "air_purifier"
    RAW_TYPE = 0xFC

    def build_state(self, unit, attrs):
        if attrs.get("mode") is None and attrs.get("pm25") is None and attrs.get("fan_speed") is None:
            return None
        pm25 = attrs.get("pm25")
        tvoc = attrs.get("tvoc")
        hcho = attrs.get("hcho")
        f1 = attrs.get("filter1_life")
        f2 = attrs.get("filter2_life")

        state = self.base_state(unit, attrs)
        state.update({
            "mode": str(attrs.get("mode") or "").strip().lower(),
            "fan_speed": str(attrs.get("fan_speed") or "").strip().lower(),
            "pm25": int(pm25) if pm25 is not None else "",
            "tvoc": round(float(tvoc), 2) if tvoc is not None else "",
            "hcho": round(float(hcho), 3) if hcho is not None else "",
            "filter1_life": int(f1) if f1 is not None else "",
            "filter2_life": int(f2) if f2 is not None else "",
            "anion": "ON" if attrs.get("anion") else "OFF",
            "standby": "ON" if attrs.get("standby") else "OFF",
            "child_lock": "ON" if attrs.get("child_lock") else "OFF",
            "display": "ON" if attrs.get("screen_display") else "OFF",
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

    async def cmd_anion(self, dev, cmd):
        await self._set_attr(dev, "anion", cmd == "ON")

    async def cmd_standby(self, dev, cmd):
        await self._set_attr(dev, "standby", cmd == "ON")

    async def cmd_child_lock(self, dev, cmd):
        await self._set_attr(dev, "child_lock", cmd == "ON")

    async def cmd_display(self, dev, cmd):
        await self._set_attr(dev, "screen_display", cmd == "ON")
