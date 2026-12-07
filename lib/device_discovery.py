import asyncio
from datetime import datetime, timedelta, timezone
import json
import os
import aiohttp
from midealocal.cloud import get_midea_cloud
from midealocal.discover import discover
from .config import DEFAULT_CONFIG_FILE, get_devices_file, load_config
from .devices import HANDLERS_BY_RAW_TYPE


def to_mod_base32(num):
    chars = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"
    num = int(num)
    if num == 0:
        return chars[0]
    digits = []
    while num > 0:
        num, rem = divmod(num, 32)
        digits.append(chars[rem])
    return "".join(reversed(digits))


def parse_ts(ts_str):
    return datetime.fromisoformat(ts_str.replace("Z", "+00:00"))


def strip_timestamps(data):
    return {
        uid: {k: v for k, v in cfg.items() if k not in ("first_discovered", "last_confirmed")}
        for uid, cfg in data.items()
    }


async def run_sync(account, password, existing_units, retries=3, retry_delay=5):
    supported = {}
    attempts = max(1, int(retries))
    delay = max(2, int(retry_delay))
    for attempt in range(1, attempts + 1):
        found = await discover() or {}
        supported = {}
        for dev_id, info in found.items():
            raw_type = int(info.get("type", 0))
            if raw_type in HANDLERS_BY_RAW_TYPE:
                supported[dev_id] = info
            else:
                app_id = str(info.get("device_id", dev_id))
                print(
                    f"Skipping unsupported Midea appliance {app_id} "
                    f"(raw_type=0x{raw_type:02X}) at {info.get('ip_address', '')}.",
                    flush=True,
                )
        if supported:
            break
        if attempt < attempts:
            print(f"No Midea appliances responded (attempt {attempt}/{attempts}); retrying in {delay}s...", flush=True)
            await asyncio.sleep(delay)
            delay *= 2

    if not supported:
        return {}, {}, {}

    names_by_id = {}
    keys_by_id = {}

    needs_cloud = False
    for dev_id, info in supported.items():
        app_id = str(info.get("device_id", dev_id))
        unit_id = to_mod_base32(app_id)
        cached = existing_units.get(unit_id, {})
        if int(info.get("protocol", 3)) == 3 and not (cached.get("token") and cached.get("key")):
            needs_cloud = True
            break

    if not needs_cloud:
        return supported, names_by_id, keys_by_id

    if not midea_account or not midea_password:
        raise RuntimeError("Midea SmartHome account and password are required to fetch keys for new appliances.")

    async with aiohttp.ClientSession() as session:
        cloud = get_midea_cloud(
            cloud_name="SmartHome",
            session=session,
            account=account,
            password=password,
        )
        if not await cloud.login():
            raise RuntimeError("SmartHome cloud login failed.")

        appliances = await cloud.list_appliances(home_id=None)
        for app_id, info in (appliances or {}).items():
            if info.get("name"):
                names_by_id[str(app_id)] = info["name"]

        for dev_id, info in supported.items():
            if int(info.get("protocol", 3)) == 3:
                cloud_keys = await cloud.get_cloud_keys(int(dev_id))
                entry = (cloud_keys or {}).get(1) or next(iter((cloud_keys or {}).values()), {})
                if entry.get("token") and entry.get("key"):
                    keys_by_id[str(dev_id)] = {
                        "token": entry["token"],
                        "key": entry["key"],
                    }

    return supported, names_by_id, keys_by_id


async def async_sync_devices(config_path=DEFAULT_CONFIG_FILE, account=None, password=None):
    config = load_config(config_path)

    midea_account = account if account is not None else config.get("midea", "account", fallback="")
    midea_password = password if password is not None else config.get("midea", "password", fallback="")
    purge_days = config.getint("midea", "purge_days", fallback=365)
    discover_retries = config.getint("midea", "discover_retries", fallback=3)
    discover_retry_delay = config.getint("midea", "discover_retry_delay", fallback=5)
    devices_file = get_devices_file(config)

    now = datetime.now(timezone.utc)
    now_str = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    cutoff = now - timedelta(days=purge_days)

    existing = {}
    if os.path.exists(devices_file):
        with open(devices_file, "r") as f:
            existing = json.load(f)

    updated = {}
    for unit_id, cfg in existing.items():
        last_seen_str = cfg.get("last_confirmed") or cfg.get("first_discovered")
        if last_seen_str and parse_ts(last_seen_str) < cutoff:
            print(f"Purging expired unit {unit_id} ({cfg.get('name')}), last confirmed {last_seen_str}.", flush=True)
            continue
        updated[str(unit_id)] = dict(cfg)

    supported, names_by_id, keys_by_id = await run_sync(
        midea_account,
        midea_password,
        updated,
        retries=discover_retries,
        retry_delay=discover_retry_delay,
    )

    if not supported:
        print("No supported Midea appliances responded on LAN scan.", flush=True)
        return False

    for dev_id, info in supported.items():
        raw_type = int(info.get("type", 0))
        app_id = str(info.get("device_id", dev_id))
        unit_id = to_mod_base32(app_id)

        creds = keys_by_id.get(app_id, {})
        token = creds.get("token") or updated.get(unit_id, {}).get("token", "")
        key = creds.get("key") or updated.get(unit_id, {}).get("key", "")

        if int(info.get("protocol", 3)) == 3 and not (token and key):
            print(f"Warning: Could not get token/key for {app_id} ({unit_id}) at {info.get('ip_address')}", flush=True)
            continue

        first_seen = updated.get(unit_id, {}).get("first_discovered", now_str)
        dev_name = names_by_id.get(app_id) or updated.get(unit_id, {}).get("name") or f"Midea {unit_id}"

        updated[unit_id] = {
            "appliance_id": app_id,
            "type": HANDLERS_BY_RAW_TYPE[raw_type].DEVICE_TYPE,
            "raw_type": raw_type,
            "name": dev_name,
            "ip": info.get("ip_address", ""),
            "port": int(info.get("port", 6444)),
            "protocol": int(info.get("protocol", 3)),
            "model": str(info.get("model", "")),
            "token": token,
            "key": key,
            "first_discovered": first_seen,
            "last_confirmed": now_str,
        }

    if updated != existing:
        with open(devices_file, "w") as f:
            json.dump(updated, f, indent=2)
        if strip_timestamps(updated) != strip_timestamps(existing):
            print(f"Device config changed ({len(updated)} unit(s)); daemon will reload.", flush=True)
        else:
            print(f"Refreshed last_confirmed timestamps for {len(updated)} unit(s).", flush=True)
        return True

    print("No device changes detected.", flush=True)
    return False


def sync_devices(config_path=DEFAULT_CONFIG_FILE, account=None, password=None):
    return asyncio.run(async_sync_devices(config_path, account=account, password=password))
