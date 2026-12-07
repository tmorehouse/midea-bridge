import asyncio


class BaseDeviceHandler:
    DEVICE_TYPE = ""
    RAW_TYPE = None
    CMD_ROUTES = {}

    def __init__(self):
        self._routes = {}
        for attr_name in dir(self):
            if attr_name.startswith("cmd_") and len(attr_name) > 4:
                fn = getattr(self, attr_name)
                if callable(fn):
                    subtopic = attr_name[4:]
                    self._routes[subtopic] = fn
        for subtopic, handler_fn in self.CMD_ROUTES.items():
            if isinstance(handler_fn, str):
                handler_fn = getattr(self, handler_fn)
            self._routes[subtopic] = handler_fn

    def get_cmd_topics(self, base_topic):
        return tuple(f"{base_topic}/{sub}/set" for sub in self._routes)

    def base_state(self, unit, attrs):
        return {
            "unit_id": unit["unit_id"],
            "appliance_id": unit["appliance_id"],
            "type": unit["type"],
            "model": unit.get("model", ""),
            "name": unit["name"],
            "power": "ON" if attrs.get("power") else "OFF",
        }

    def build_state(self, unit, attrs):
        return None

    async def _set_attr(self, dev, attr, value):
        res = dev.set_attribute(attr, value)
        if asyncio.iscoroutine(res):
            await res

    async def cmd_power(self, dev, cmd):
        await self._set_attr(dev, "power", cmd == "ON")

    async def apply_command(self, dev, topic, base_topic, cmd):
        prefix = f"{base_topic}/"
        suffix = "/set"
        if not (topic.startswith(prefix) and topic.endswith(suffix)):
            return
        subtopic = topic[len(prefix):-len(suffix)]
        handler_fn = self._routes.get(subtopic)
        if handler_fn:
            await handler_fn(dev, cmd)
