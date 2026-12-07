from ..base import BaseDeviceHandler


class HeatPumpWaterHeaterHandler(BaseDeviceHandler):
    DEVICE_TYPE = "heat_pump_wh"
    RAW_TYPE = 0xCD

    def build_state(self, unit, attrs):
        cur_temp = attrs.get("current_temperature")
        target_temp = attrs.get("target_temperature")
        if cur_temp is None and target_temp is None:
            return None
        outdoor_temp = attrs.get("outdoor_temperature")
        state = self.base_state(unit, attrs)
        state.update({
            "mode": str(attrs.get("mode") or "").strip().lower(),
            "current_temperature": round(float(cur_temp), 1) if cur_temp is not None else "",
            "target_temperature": round(float(target_temp), 1) if target_temp is not None else "",
            "outdoor_temperature": round(float(outdoor_temp), 1) if outdoor_temp is not None else "",
            "heat": "ON" if attrs.get("heat") else "OFF",
            "elec_heat": "ON" if attrs.get("elec_heat") else "OFF",
            "sterilize": "ON" if attrs.get("sterilize") else "OFF",
            "disinfect": "ON" if attrs.get("disinfect") else "OFF",
            "vacation_mode": "ON" if attrs.get("vacation_mode") else "OFF",
            "error_code": int(attrs.get("error_code") or 0),
        })
        return state

    async def cmd_mode(self, dev, cmd):
        mode_val = cmd.strip().lower()
        if mode_val:
            await self._set_attr(dev, "mode", mode_val)

    async def cmd_target(self, dev, cmd):
        try:
            temp_val = round(max(35.0, min(65.0, float(cmd.strip()))), 1)
            await self._set_attr(dev, "target_temperature", temp_val)
        except ValueError:
            pass

    async def cmd_sterilize(self, dev, cmd):
        await self._set_attr(dev, "sterilize", cmd == "ON")

    async def cmd_disinfect(self, dev, cmd):
        await self._set_attr(dev, "disinfect", cmd == "ON")

    async def cmd_vacation_mode(self, dev, cmd):
        await self._set_attr(dev, "vacation_mode", cmd == "ON")
