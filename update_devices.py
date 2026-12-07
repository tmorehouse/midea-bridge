#!/usr/bin/env python3
import argparse
import getpass
from lib.config import DEFAULT_CONFIG_FILE, load_config
from lib.device_discovery import sync_devices


def main():
    parser = argparse.ArgumentParser(description="Discover Midea appliances and update devices.json.")
    parser.add_argument(
        "-c", "--config",
        default=DEFAULT_CONFIG_FILE,
        help=f"Path to configuration file (default: {DEFAULT_CONFIG_FILE})",
    )
    parser.add_argument(
        "-u", "--user",
        default=None,
        help="Midea SmartHome account email (overrides [midea] account in config)",
    )
    parser.add_argument(
        "-p", "--pass",
        dest="password",
        default=None,
        help="Midea SmartHome password (if omitted with -u or missing in config, prompts securely)",
    )
    args = parser.parse_args()

    account = args.user
    password = args.password

    if account is not None and password is None:
        password = getpass.getpass("Midea SmartHome password: ")
    elif account is None and password is None:
        config = load_config(args.config)
        cfg_account = config.get("midea", "account", fallback="").strip()
        cfg_password = config.get("midea", "password", fallback="").strip()
        if not cfg_account:
            account = input("Midea SmartHome email: ").strip()
        if not cfg_password:
            password = getpass.getpass("Midea SmartHome password: ")

    sync_devices(args.config, account=account, password=password)


if __name__ == "__main__":
    main()
