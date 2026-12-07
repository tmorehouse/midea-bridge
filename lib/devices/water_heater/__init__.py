from ..base import BaseDeviceHandler


class WaterHeaterDeviceHandler(BaseDeviceHandler):
    DEVICE_TYPE = "water_heater"
    RAW_TYPE = 0xE2

    def build_state(self, unit, attrs):
        cur_temp = attrs.get("current_temperature")
        target_temp = attrs.get("target_temperature")
        if cur_temp is None and target_temp is None:
            return None
        state = self.base_state(unit, attrs)
        state.update({
            "current_temperature": round(float(cur_temp), 1) if cur_temp is not None else "",
            "target_temperature": round(float(target_temp), 1) if target_temp is not None else "",
            "heating": "ON" if attrs.get("heating") else "OFF",
            "keep_warm": "ON" if attrs.get("keep_warm") else "OFF",
            "variable_heating": "ON" if attrs.get("variable_heating") else "OFF",
            "whole_tank_heating": "ON" if attrs.get("whole_tank_heating") else "OFF",
            "sterilization": "ON" if attrs.get("sterilization") else "OFF",
            "eplus": "ON" if attrs.get("eplus") else "OFF",
            "sleep": "ON" if attrs.get("sleep") else "OFF",
            "heating_time_remaining": int(attrs.get("heating_time_remaining") or 0),
            "error_code": int(attrs.get("error_code") or 0),
        })
        return state

    async def cmd_target(self, dev, cmd):
        try:
            temp_val = round(max(30.0, min(75.0, float(cmd.strip()))), 1)
            await self._set_attr(dev, "target_temperature", temp_val)
        except ValueError:
            pass

    async def cmd_variable_heating(self, dev, cmd):
        await self._set_attr(dev, "variable_heating", cmd == "ON")

    async def cmd_whole_tank_heating(self, dev, cmd):
        await self._set_attr(dev, "whole_tank_heating", cmd == "ON")

    async def cmd_sterilization(self, dev, cmd):
        await self._set_attr(dev, "sterilization", cmd == "ON")

    async def cmd_eplus(self, dev, cmd):
        await self._set_attr(dev, "eplus", cmd == "ON")

    async def cmd_sleep(self, dev, cmd):
        await self._set_attr(dev, "sleep", cmd == "ON")
