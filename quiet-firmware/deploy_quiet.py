#!/usr/bin/env python3
"""Deploy Snapmaker U1 Quiet Klipper config via Moonraker HTTP API.

Usage:
    python quiet-firmware/deploy_quiet.py --host 192.168.1.100
    python quiet-firmware/deploy_quiet.py --host 192.168.1.100 --cfg quiet-firmware/90_quiet_alt55.cfg
"""
import argparse, json, os, sys, time, urllib.error, urllib.request

DEST = "extended/klipper/90_quiet.cfg"


def make_opener():
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def req(opener, base_url, path, method="GET", data=None, ctype="application/json", timeout=30):
    r = urllib.request.Request(base_url + path, method=method, data=data, headers={"Content-Type": ctype})
    with opener.open(r, timeout=timeout) as resp:
        return resp.read()


def query(opener, base_url, objs):
    return json.loads(req(opener, base_url, "/printer/objects/query?" + objs))["result"]["status"]


def upload_cfg(opener, base_url, raw):
    b = "----SnapmakerU1QuietDeployBoundary"
    body = (
        f"--{b}\r\nContent-Disposition: form-data; name=\"root\"\r\n\r\nconfig\r\n"
        f"--{b}\r\nContent-Disposition: form-data; name=\"path\"\r\n\r\nextended/klipper\r\n"
        f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"90_quiet.cfg\"\r\n"
        f"Content-Type: text/plain\r\n\r\n"
    ).encode("utf-8") + raw + f"\r\n--{b}--\r\n".encode("utf-8")
    req(opener, base_url, "/server/files/upload", "POST", body, f"multipart/form-data; boundary={b}")
    if req(opener, base_url, "/server/files/config/" + DEST) != raw:
        raise RuntimeError("Read-back verification failed")


def delete_cfg(opener, base_url):
    req(opener, base_url, "/server/files/config/" + DEST, "DELETE")


def firmware_restart(opener, base_url):
    req(opener, base_url, "/printer/firmware_restart", "POST", b"{}")
    for _ in range(60):
        time.sleep(2)
        try:
            wh = query(opener, base_url, "webhooks=state,state_message")["webhooks"]
            if wh["state"] == "ready":
                return None
            if wh["state"] in ("error", "shutdown"):
                time.sleep(4)
                return query(opener, base_url, "webhooks=state,state_message")["webhooks"]["state_message"]
        except Exception:
            pass
    return "Klipper did not return to ready within 120s"


def main():
    p = argparse.ArgumentParser(description="Deploy Snapmaker U1 Quiet Klipper config over LAN")
    p.add_argument("--host", required=True, help="Printer LAN IP or URL, e.g. 192.168.1.100")
    p.add_argument("--cfg", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "90_quiet.cfg"))
    args = p.parse_args()

    base_url = args.host.rstrip("/")
    if not base_url.startswith(("http://", "https://")):
        base_url = "http://" + base_url

    opener = make_opener()
    state = query(opener, base_url, "print_stats=state")["print_stats"]["state"]
    if state in ("printing", "paused"):
        sys.exit(f"Refusing to deploy while printer is {state}.")

    new_bytes = open(args.cfg, "rb").read()
    old_bytes = None
    try:
        old_bytes = req(opener, base_url, "/server/files/config/" + DEST)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise

    before = query(opener, base_url, "configfile=settings")["configfile"]["settings"]
    upload_cfg(opener, base_url, new_bytes)
    print(f"Uploaded and verified {DEST} ({len(new_bytes)} bytes). Running FIRMWARE_RESTART...")

    err = firmware_restart(opener, base_url)
    if err:
        print("KLIPPER NOT READY:", err[:600])
        if old_bytes is not None:
            upload_cfg(opener, base_url, old_bytes)
        else:
            delete_cfg(opener, base_url)
        print("Rolled back ->", firmware_restart(opener, base_url) or "ready")
        sys.exit(1)

    cf = query(opener, base_url, "configfile=settings,warnings")["configfile"]
    after = cf["settings"]
    print("Klipper ready! Changed sections:")
    for k in sorted(set(before) | set(after)):
        if before.get(k) != after.get(k):
            b, a = before.get(k) or {}, after.get(k) or {}
            diff = {o: (b.get(o), a.get(o)) for o in sorted(set(b) | set(a)) if b.get(o) != a.get(o)}
            if diff:
                print(f"  [{k}] {diff}")
    print("Warnings:", cf.get("warnings") or "none")


if __name__ == "__main__":
    main()
