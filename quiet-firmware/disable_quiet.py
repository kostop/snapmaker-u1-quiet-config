#!/usr/bin/env python3
"""Disable Snapmaker U1 Quiet Klipper config and restore stock motion/fan rules.

Usage:
    python quiet-firmware/disable_quiet.py --host 192.168.1.100
"""
import argparse, json, sys, time, urllib.request


def call(opener, base_url, path, body=None):
    req = urllib.request.Request(
        base_url + path,
        method="POST" if body is not None else "GET",
        data=json.dumps(body).encode("utf-8") if body is not None else None,
        headers={"Content-Type": "application/json"},
    )
    with opener.open(req, timeout=30) as r:
        return json.load(r)


def main():
    p = argparse.ArgumentParser(description="Disable 90_quiet.cfg on Snapmaker U1")
    p.add_argument("--host", required=True, help="Printer LAN IP or URL, e.g. 192.168.1.100")
    args = p.parse_args()

    base_url = args.host.rstrip("/")
    if not base_url.startswith(("http://", "https://")):
        base_url = "http://" + base_url

    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    state = call(opener, base_url, "/printer/objects/query?print_stats=state")["result"]["status"]["print_stats"]["state"]
    if state in ("printing", "paused"):
        sys.exit(f"Refusing to modify config while printer is {state}.")

    files = {f["path"] for f in call(opener, base_url, "/server/files/list?root=config")["result"]}
    if "extended/klipper/90_quiet.cfg" not in files:
        print("extended/klipper/90_quiet.cfg is not active.")
        return

    call(opener, base_url, "/server/files/move", {
        "source": "config/extended/klipper/90_quiet.cfg",
        "dest": "config/extended/klipper/90_quiet.cfg.disabled",
    })
    print("Disabled 90_quiet.cfg. Restarting firmware...")
    call(opener, base_url, "/printer/firmware_restart", {})
    for _ in range(60):
        time.sleep(2)
        try:
            if call(opener, base_url, "/printer/objects/query?webhooks=state")["result"]["status"]["webhooks"]["state"] == "ready":
                print("Restored to stock motion/fan settings.")
                return
        except Exception:
            pass
    sys.exit("Timed out waiting for Klipper ready.")


if __name__ == "__main__":
    main()
