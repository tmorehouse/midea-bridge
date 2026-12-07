VERSION = "0.1.0"

import configparser
import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CONFIG_FILE = os.path.join(BASE_DIR, "midea_bridge.config")

DURATION_UNITS = {
    "s": 1,
    "m": 60,
    "h": 3600,
    "d": 86400,
    "w": 604800,
}


def load_config(config_path=DEFAULT_CONFIG_FILE):
    config = configparser.ConfigParser(inline_comment_prefixes=("#", ";"))
    if not config.read(config_path):
        raise FileNotFoundError(f"Missing config file: {config_path}")
    return config


def get_devices_file(config):
    return config.get("bridge", "devices_file", fallback=os.path.join(BASE_DIR, "devices.json"))


def parse_duration(raw_value, allow_zero=True, min_seconds=5):
    text = str(raw_value).strip().lower()
    match = re.fullmatch(r"(\d+)\s*([smhdw]?)", text)
    if not match:
        raise ValueError(f"Invalid duration value: {raw_value!r}")
    amount = int(match.group(1))
    unit = match.group(2) or "s"
    seconds = amount * DURATION_UNITS[unit]
    if seconds == 0:
        if allow_zero:
            return 0
        raise ValueError("Duration cannot be 0 for this setting.")
    if not allow_zero and seconds < min_seconds:
        return min_seconds
    return seconds
