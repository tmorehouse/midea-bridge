from ..base import BaseDeviceHandler

ACTIVE_WORK_STATES = {"work", "cleaning", "auto", "spot", "edge", "area"}


class VacuumDeviceHandler(BaseDeviceHandler):
    DEVICE_TYPE = "vacuum"
    RAW_TYPE = 0xB8

    def build_state(self, unit, attrs):
        work_status = str(attrs.get("work_status") or "").strip().lower()
        if not work_status:
            return None
        is_cleaning = work_status in ACTIVE_WORK_STATES
        return {
            "unit_id": unit["unit_id"],
            "appliance_id": unit["appliance_id"],
            "type": unit["type"],
            "name": unit["name"],
            "power": "ON" if is_cleaning else "OFF",
            "work_status": work_status,
            "clean_mode": str(attrs.get("clean_mode") or "").strip().lower(),
            "fan_level": str(attrs.get("fan_level") or "").strip().lower(),
            "water_level": str(attrs.get("water_level") or "").strip().lower(),
            "battery": int(attrs.get("battery_percent") or 0),
            "area": int(attrs.get("area") or 0),
            "work_time": int(attrs.get("work_time") or 0),
            "error": str(attrs.get("error_type") or "no").strip().lower(),
        }

    async def cmd_power(self, dev, cmd):
        await self._set_attr(dev, "clean_mode", "auto" if cmd == "ON" else "none")

    async def cmd_clean_mode(self, dev, cmd):
        mode_val = cmd.strip().lower()
        if mode_val:
            await self._set_attr(dev, "clean_mode", mode_val)

    async def cmd_fan_level(self, dev, cmd):
        fan_val = cmd.strip().lower()
        if fan_val:
            await self._set_attr(dev, "fan_level", fan_val)

    async def cmd_water_level(self, dev, cmd):
        water_val = cmd.strip().lower()
        if water_val:
            await self._set_attr(dev, "water_level", water_val)
