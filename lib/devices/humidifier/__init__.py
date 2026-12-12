import random
from midealocal.devices.fd.message import MessageSet
from ..base import BaseDeviceHandler

FD_V2_MODES = {
    1: "manual",
    2: "auto",
    7: "sleep",
}

FD_V2_MODE_TO_CODE = {v: k for k, v in FD_V2_MODES.items()}

FD_V2_SPEEDS = {
    "lowest": 0x01,
    "low": 0x27,
    "medium": 0x3B,
    "high": 0x50,
    "auto": 0x65,
    "off": 0x7F,
}

FD_V2_LIGHT_COLORS = {
    0: "off",
    1: "off",
    2: "red",
    3: "green",
    4: "blue",
    6: "purple",
    7: "orange",
    8: "cyan",
    9: "yellow",
}

FD_V2_LIGHT_TO_CODE = {
    "off": 0x01,
    "red": 0x02,
    "green": 0x03,
    "blue": 0x04,
    "purple": 0x06,
    "orange": 0x07,
    "cyan": 0x08,
    "yellow": 0x09,
}


def normalize_target_humidity(raw_cmd):
    cleaned = raw_cmd.strip().rstrip("%").strip()
    try:
        val = float(cleaned)
    except ValueError:
        return None
    clamped = max(20.0, min(80.0, val))
    return int(round(clamped))


class HumidifierDeviceHandler(BaseDeviceHandler):
    DEVICE_TYPE = "humidifier"
    RAW_TYPE = 0xFD

    def _is_v2_device(self, dev):
        if dev is None:
            return False
        return (
            getattr(dev, "_message_protocol_version", 0) >= 2
            or getattr(dev, "subtype", 0) > 5
            or str(getattr(dev, "_model", "")) == "20200012"
        )

    def _ensure_v2_support(self, dev):
        if dev is None:
            return
        if hasattr(dev, "_speeds_new") and self._is_v2_device(dev):
            dev._speeds = dev._speeds_new
        if not getattr(dev, "_fd_v2_wrapped", False) and hasattr(dev, "process_message"):
            orig_process = dev.process_message

            def wrapped_process(msg):
                status = orig_process(msg)
                if len(msg) > 25 and msg[10] == 0xC8:
                    body = msg[10:-2]
                    extra = {}
                    if not status.get("mode"):
                        v2_mode = FD_V2_MODES.get(body[13])
                        if v2_mode:
                            status["mode"] = v2_mode
                            extra["mode"] = v2_mode
                    if len(body) > 3:
                        power_on = (body[1] & 0x01) > 0
                        fan_raw = body[3] & 0x7F
                        if not power_on:
                            extra["v2_operating_state"] = "off"
                        elif fan_raw not in (0, 127):
                            extra["v2_operating_state"] = "humidifying"
                        else:
                            extra["v2_operating_state"] = "idle"
                    if len(body) > 6:
                        t_byte = body[5]
                        if t_byte & 0x80:
                            extra["timer"] = ((t_byte & 0x7F) * 15) + (15 - (body[6] & 0x0F))
                        else:
                            extra["timer"] = 0
                    if len(body) > 14:
                        c_byte = body[14]
                        extra["light"] = FD_V2_LIGHT_COLORS.get(c_byte, f"color_{c_byte}")
                    if len(body) > 19:
                        extra["v2_sound"] = "ON" if (body[19] & 0x80) != 0 else "OFF"
                    if len(body) > 21:
                        extra["v2_tank_empty"] = "ON" if body[21] == 0x24 else "OFF"
                    if len(body) > 42:
                        extra["warm"] = "ON" if body[42] == 0x80 else "OFF"
                    if len(body) > 43:
                        extra["v2_display"] = "ON" if body[43] == 0x02 else "OFF"
                    if hasattr(dev, "_attributes"):
                        dev._attributes.update(extra)
                return status

            dev.process_message = wrapped_process
            dev._fd_v2_wrapped = True

    def _send_v2_set(self, dev, **overrides):
        attrs = dev.attributes
        power_on = overrides.get("power", bool(attrs.get("power")))
        sound_on = overrides.get("sound", (attrs.get("v2_sound", "ON") == "ON"))

        payload = bytearray(25)
        payload[0] = 0x43 if power_on else 0x42
        if "light" in overrides:
            payload[1] = FD_V2_LIGHT_TO_CODE.get(overrides["light"], 0x01)
        if "fan_speed" in overrides:
            payload[2] = FD_V2_SPEEDS.get(overrides["fan_speed"], 0x00)
        if "target_humidity" in overrides:
            target_int = max(20, min(80, int(overrides["target_humidity"])))
            payload[6] = target_int
        payload[9] = 0x40 if sound_on else 0x00
        if "mode" in overrides:
            payload[10] = FD_V2_MODE_TO_CODE.get(overrides["mode"], 0)
        if "display" in overrides:
            payload[14] = 0x80 if overrides["display"] else 0x40
        payload[24] = random.randint(1, 254)

        msg = MessageSet(getattr(dev, "_message_protocol_version", 2))
        type(msg)._body = property(lambda self: payload)
        dev.build_send(msg)

    def build_state(self, unit, attrs):
        self._ensure_v2_support(unit.get("device"))
        cur_hum = attrs.get("current_humidity")
        target_hum = attrs.get("target_humidity")
        if cur_hum is None:
            return None
        cur_temp = attrs.get("current_temperature")
        tank_val = attrs["v2_tank_empty"] == "ON" if "v2_tank_empty" in attrs else bool(attrs.get("tank"))
        fan_str = str(attrs.get("fan_speed") or "off").strip().lower() or "off"
        power_on = bool(attrs.get("power"))
        if "v2_operating_state" in attrs:
            op_state = attrs["v2_operating_state"]
        elif not power_on:
            op_state = "off"
        elif fan_str not in ("", "off"):
            op_state = "humidifying"
        else:
            op_state = "idle"

        if "v2_display" in attrs:
            disp_val = attrs["v2_display"]
        else:
            raw_disp = str(attrs.get("screen_display") or "").strip().lower()
            disp_val = "OFF" if raw_disp in ("", "off", "false", "0") else "ON"

        if "v2_sound" in attrs:
            sound_val = attrs["v2_sound"]
        else:
            sound_val = "ON" if attrs.get("prompt_tone", True) else "OFF"

        state = self.base_state(unit, attrs)
        state.update({
            "operating_state": op_state,
            "mode": str(attrs.get("mode") or "").strip().lower(),
            "fan_speed": fan_str,
            "warm": attrs.get("warm", "OFF"),
            "humidity": int(cur_hum) if cur_hum is not None else "",
            "target": int(target_hum) if target_hum is not None else "",
            "temperature": round(float(cur_temp), 1) if cur_temp is not None else "",
            "tank_empty": "ON" if tank_val else "OFF",
            "display": disp_val,
            "sound": sound_val,
            "timer": int(attrs.get("timer", 0)),
            "light": attrs.get("light", "none"),
            "disinfect": "ON" if attrs.get("disinfect") else "OFF",
        })
        return state

    async def cmd_power(self, dev, cmd):
        self._ensure_v2_support(dev)
        want_on = cmd.strip().upper() == "ON"
        if self._is_v2_device(dev):
            self._send_v2_set(dev, power=want_on)
            return
        await self._set_attr(dev, "power", want_on)

    async def cmd_mode(self, dev, cmd):
        self._ensure_v2_support(dev)
        mode_val = cmd.strip().lower()
        if not mode_val:
            return
        if self._is_v2_device(dev) and mode_val in FD_V2_MODE_TO_CODE:
            self._send_v2_set(dev, mode=mode_val)
            return
        await self._set_attr(dev, "mode", mode_val)

    async def cmd_fan(self, dev, cmd):
        self._ensure_v2_support(dev)
        fan_val = cmd.strip().lower()
        if not fan_val:
            return
        if self._is_v2_device(dev) and fan_val in FD_V2_SPEEDS:
            self._send_v2_set(dev, fan_speed=fan_val)
            return
        await self._set_attr(dev, "fan_speed", fan_val)

    async def cmd_target(self, dev, cmd):
        self._ensure_v2_support(dev)
        target_val = normalize_target_humidity(cmd)
        if target_val is None:
            return
        if self._is_v2_device(dev):
            self._send_v2_set(dev, target_humidity=target_val)
            return
        await self._set_attr(dev, "target_humidity", target_val)

    async def cmd_display(self, dev, cmd):
        self._ensure_v2_support(dev)
        val = cmd.strip().lower()
        if self._is_v2_device(dev):
            if val in ("on", "bright", "dim"):
                self._send_v2_set(dev, display=True)
            elif val == "off":
                self._send_v2_set(dev, display=False)
            return
        if val == "on":
            val = "bright"
        elif val == "off":
            val = "off"
        if val in ("bright", "dim", "off"):
            await self._set_attr(dev, "screen_display", val)

    async def cmd_sound(self, dev, cmd):
        self._ensure_v2_support(dev)
        want_on = cmd.strip().upper() == "ON"
        if self._is_v2_device(dev):
            self._send_v2_set(dev, sound=want_on)
            return
        await self._set_attr(dev, "prompt_tone", want_on)

    async def cmd_disinfect(self, dev, cmd):
        self._ensure_v2_support(dev)
        await self._set_attr(dev, "disinfect", cmd == "ON")
