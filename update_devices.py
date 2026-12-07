#!/usr/bin/env python3
import argparse
from lib.config import DEFAULT_CONFIG_FILE
from lib.device_discovery import sync_devices


def main():
    parser = argparse.ArgumentParser(description="Discover Midea appliances and update devices.json.")
    parser.add_argument(
        "-c", "--config",
        default=DEFAULT_CONFIG_FILE,
        help=f"Path to configuration file (default: {DEFAULT_CONFIG_FILE})",
    )
    args = parser.parse_args()
    sync_devices(args.config)


if __name__ == "__main__":
    main()
