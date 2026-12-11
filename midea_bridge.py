#!/usr/bin/env python3
import argparse
import asyncio
from datetime import datetime, timezone
import json
import os
import signal
import time
from lib.config import DEFAULT_CONFIG_FILE, VERSION, get_devices_file, load_config, parse_duration
from lib.device_discovery import async_sync_devices
from lib.devices import CAPABILITIES, HANDLERS
from midealocal.devices import device_selector
from midealocal.exceptions import SocketException
import paho.mqtt.client as mqtt

units = {}
last_mtime = 0
config_file = DEFAULT_CONFIG_FILE
devices_file = None
topic_prefix = None
poll_interval = 30
heartbeat_interval = 900
discover_interval = 604800
last_discover_at = 0.0
discover_running = False
main_loop = None
stop_event = None


async def close_devices(device_map):
    for unit in device_map.values():
        dev = unit.get("device")
        if dev and hasattr(dev, "close"):
            try:
                res = dev.close()
                if asyncio.iscoroutine(res):
                    await res
            except Exception:
                pass


def publish_bridge_info(client, status="online"):
    bridge_payload = {
        "status": status,
        "version": VERSION,
        "discover": "ON" if discover_running else "OFF",
        "settings": {
            "poll_interval": poll_interval,
            "heartbeat_interval": heartbeat_interval,
            "discover_interval": discover_interval,
        },
        "capabilities": dict(CAPABILITIES),
        "devices": [
            {
                "unit_id": u["unit_id"],
                "appliance_id": u["appliance_id"],
                "type": u["type"],
                "model": u["model"],
                "name": u["name"],
                "first_discovered": u["first_discovered"],
                "last_confirmed": u["last_confirmed"],
            }
            for u in units.values()
        ],
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    client.publish(f"{topic_prefix}/bridge", json.dumps(bridge_payload), retain=True)


def subscribe_units(client):
    subs = [(f"{topic_prefix}/bridge/discover/set", 0)]
    subs.extend((topic, 0) for unit in units.values() for topic in unit["cmd_topics"])
    client.subscribe(subs)


async def load_devices(client=None):
    global units, last_mtime
    if not os.path.exists(devices_file):
        print(f"{devices_file} not found; running initial device discovery...", flush=True)
        await async_sync_devices(config_file)
        if not os.path.exists(devices_file):
            print("No Midea devices found yet; waiting for discovery.", flush=True)
            units = {}
            last_mtime = 0
            if client and client.is_connected():
                publish_bridge_info(client)
            return

    with open(devices_file, "r") as f:
        raw_devices = json.load(f)

    old_units = units
    new_units = {}
    for unit_id, cfg in raw_devices.items():
        uid_str = str(unit_id)
        dev_type = cfg.get("type", "unknown")
        handler = HANDLERS.get(dev_type)
        if not handler:
            print(
                f"Skipping unit {uid_str} ({cfg.get('name', uid_str)}): unsupported device type '{dev_type}'.",
                flush=True,
            )
            continue

        raw_type = int(cfg.get("raw_type", 0xA1))
        base_topic = f"{topic_prefix}/{dev_type}/{uid_str}"

        dev = device_selector(
            name=cfg["name"],
            device_id=int(cfg["appliance_id"]),
            device_type=raw_type,
            ip_address=cfg["ip"],
            port=int(cfg.get("port", 6444)),
            token=cfg["token"],
            key=cfg["key"],
            device_protocol=int(cfg.get("protocol", 3)),
            model=cfg.get("model", ""),
            subtype=0,
        )
        await dev.connect()

        new_units[uid_str] = {
            "unit_id": uid_str,
            "appliance_id": str(cfg.get("appliance_id", "")),
            "type": dev_type,
            "model": str(cfg.get("model", "")),
            "name": cfg["name"],
            "first_discovered": cfg.get("first_discovered", ""),
            "last_confirmed": cfg.get("last_confirmed", ""),
            "device": dev,
            "handler": handler,
            "lock": asyncio.Lock(),
            "base_topic": base_topic,
            "state_topic": f"{base_topic}/state",
            "cmd_topics": handler.get_cmd_topics(base_topic),
            "last_state": None,
            "last_published_at": 0.0,
        }

    units = new_units
    await close_devices(old_units)
    last_mtime = os.path.getmtime(devices_file)
    print(f"Loaded {len(units)} Midea unit(s) from {devices_file}.", flush=True)

    if client and client.is_connected():
        publish_bridge_info(client)
        removed_topics = [
            t for u in old_units.values() for t in u["cmd_topics"]
            if u["unit_id"] not in units
        ]
        if removed_topics:
            client.unsubscribe(removed_topics)
        subscribe_units(client)


async def publish_unit(client, unit_id, force=False):
    unit = units.get(unit_id)
    if not unit:
        return
    async with unit["lock"]:
        try:
            dev = unit["device"]
            try:
                await dev.refresh_status()
            except (asyncio.TimeoutError, SocketException, ConnectionResetError, OSError):
                try:
                    await dev.connect()
                    await dev.refresh_status()
                except Exception:
                    pass

            state_core = unit["handler"].build_state(unit, dev.attributes)
            if not state_core:
                return

            now_mono = time.monotonic()
            hb_due = heartbeat_interval > 0 and (now_mono - unit["last_published_at"]) >= heartbeat_interval
            if force or hb_due or state_core != unit["last_state"]:
                payload = dict(state_core)
                payload["timestamp"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                client.publish(unit["state_topic"], json.dumps(payload), retain=True)
                unit["last_state"] = state_core
                unit["last_published_at"] = now_mono
        except Exception as e:
            print(f"[Unit {unit_id} - {unit['name']}] Poll error: {type(e).__name__}: {e}", flush=True)


async def run_device_discovery(client):
    global discover_running, last_discover_at
    if discover_running:
        return
    discover_running = True
    if client.is_connected():
        publish_bridge_info(client, status="online")
    try:
        await async_sync_devices(config_file)
        try:
            if os.path.exists(devices_file) and os.path.getmtime(devices_file) != last_mtime:
                await load_devices(client)
        except OSError:
            pass
    except Exception as e:
        print(f"Discovery run error: {type(e).__name__}: {e}", flush=True)
    finally:
        last_discover_at = time.monotonic()
        discover_running = False
        if client.is_connected():
            publish_bridge_info(client, status="online")


async def handle_connect(client):
    publish_bridge_info(client)
    subscribe_units(client)
    await asyncio.sleep(5)
    for unit_id in list(units.keys()):
        await publish_unit(client, unit_id, force=True)


async def handle_command(client, topic, cmd):
    if topic == f"{topic_prefix}/bridge/discover/set":
        if cmd == "ON":
            if not discover_running:
                asyncio.create_task(run_device_discovery(client))
        elif cmd == "OFF":
            if client.is_connected():
                publish_bridge_info(client, status="online")
        return

    for unit_id, unit in list(units.items()):
        if topic in unit["cmd_topics"]:
            async with unit["lock"]:
                dev = unit["device"]
                handler = unit["handler"]
                base_topic = unit["base_topic"]
                try:
                    await dev.refresh_status()
                except (asyncio.TimeoutError, SocketException, ConnectionResetError, OSError):
                    try:
                        await dev.connect()
                    except Exception:
                        pass
                try:
                    await handler.apply_command(dev, topic, base_topic, cmd)
                except (asyncio.TimeoutError, SocketException, ConnectionResetError, OSError):
                    try:
                        await dev.connect()
                        await handler.apply_command(dev, topic, base_topic, cmd)
                    except Exception as e:
                        print(f"[Unit {unit_id} - {unit['name']}] Command error: {type(e).__name__}: {e}", flush=True)
                except Exception as e:
                    print(f"[Unit {unit_id} - {unit['name']}] Command error: {type(e).__name__}: {e}", flush=True)
            await asyncio.sleep(1.5)
            await publish_unit(client, unit_id, force=True)
            break


def on_connect(client, userdata, flags, rc):
    if rc == 0 and main_loop:
        asyncio.run_coroutine_threadsafe(handle_connect(client), main_loop)


def on_message(client, userdata, msg):
    cmd = msg.payload.decode("utf-8").strip().upper()
    if main_loop:
        asyncio.run_coroutine_threadsafe(handle_command(client, msg.topic, cmd), main_loop)


def loop_exception_handler(loop, context):
    exc = context.get("exception")
    if isinstance(exc, (ConnectionResetError, SocketException, asyncio.CancelledError, OSError)):
        return
    loop.default_exception_handler(context)


async def async_main():
    global devices_file, topic_prefix, poll_interval, heartbeat_interval, discover_interval, last_discover_at, main_loop, stop_event

    main_loop = asyncio.get_running_loop()
    main_loop.set_exception_handler(loop_exception_handler)
    stop_event = asyncio.Event()

    for sig in (signal.SIGTERM, signal.SIGINT):
        main_loop.add_signal_handler(sig, stop_event.set)

    config = load_config(config_file)

    mqtt_broker = config.get("mqtt", "broker", fallback="127.0.0.1")
    mqtt_port = config.getint("mqtt", "port", fallback=1883)
    mqtt_user = config.get("mqtt", "username", fallback="")
    mqtt_pass = config.get("mqtt", "password", fallback="")
    topic_prefix = config.get("mqtt", "topic_prefix", fallback="midea").rstrip("/")

    devices_file = get_devices_file(config)
    poll_interval = parse_duration(config.get("bridge", "poll_interval", fallback="30"), allow_zero=False)
    heartbeat_interval = parse_duration(config.get("bridge", "heartbeat_interval", fallback="900"), allow_zero=True)
    discover_interval = parse_duration(config.get("bridge", "discover_interval", fallback="7d"), allow_zero=True)

    await load_devices()

    now_mono = time.monotonic()
    if last_mtime > 0:
        age = max(0.0, time.time() - last_mtime)
        last_discover_at = now_mono - age
    else:
        last_discover_at = now_mono

    client = mqtt.Client()
    if mqtt_user:
        client.username_pw_set(mqtt_user, mqtt_pass)
    client.will_set(f"{topic_prefix}/bridge", json.dumps({"status": "offline"}), retain=True)
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(mqtt_broker, mqtt_port, 60)
    client.loop_start()

    await asyncio.sleep(5)

    try:
        while not stop_event.is_set():
            try:
                if os.path.exists(devices_file) and os.path.getmtime(devices_file) != last_mtime:
                    await load_devices(client)
            except OSError:
                pass

            if (
                discover_interval > 0
                and not discover_running
                and (time.monotonic() - last_discover_at) >= discover_interval
            ):
                asyncio.create_task(run_device_discovery(client))

            for unit_id in list(units.keys()):
                await publish_unit(client, unit_id)

            try:
                await asyncio.wait_for(stop_event.wait(), timeout=poll_interval)
                break
            except asyncio.TimeoutError:
                pass
    finally:
        if client.is_connected():
            publish_bridge_info(client, status="offline")
            await asyncio.sleep(0.2)
        client.loop_stop()
        client.disconnect()
        await close_devices(units)
        current = asyncio.current_task()
        pending = [t for t in asyncio.all_tasks() if t is not current and not t.done()]
        for task in pending:
            task.cancel()
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)


def main():
    global config_file
    parser = argparse.ArgumentParser(description="Midea Local to MQTT Bridge Daemon")
    parser.add_argument(
        "-c", "--config",
        default=DEFAULT_CONFIG_FILE,
        help=f"Path to configuration file (default: {DEFAULT_CONFIG_FILE})",
    )
    args = parser.parse_args()
    config_file = args.config
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
