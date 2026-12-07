import importlib
import inspect
import pkgutil
from .base import BaseDeviceHandler

HANDLERS = {}
HANDLERS_BY_RAW_TYPE = {}
CAPABILITIES = {}


def load_device_handlers():
    HANDLERS.clear()
    HANDLERS_BY_RAW_TYPE.clear()
    for module_info in pkgutil.iter_modules(__path__):
        mod_name = module_info.name
        if mod_name.startswith("_") or mod_name == "base":
            continue
        module = importlib.import_module(f"{__name__}.{mod_name}")
        for _, obj in inspect.getmembers(module, inspect.isclass):
            if (
                issubclass(obj, BaseDeviceHandler)
                and obj is not BaseDeviceHandler
                and getattr(obj, "DEVICE_TYPE", "")
            ):
                handler = obj()
                HANDLERS[handler.DEVICE_TYPE] = handler
                if handler.RAW_TYPE is not None:
                    HANDLERS_BY_RAW_TYPE[int(handler.RAW_TYPE)] = handler

    CAPABILITIES.clear()
    for dev_type in sorted(HANDLERS.keys()):
        CAPABILITIES[dev_type] = True


load_device_handlers()
