#!/usr/bin/env python3
"""Install Snapmaker U1 Quiet presets into Snapmaker Orca user directory.

Usage:
    python snapmaker-orca-config/install_orca_presets.py
"""
import argparse, os, platform, shutil


def default_orca_user_dir():
    s = platform.system()
    if s == "Windows":
        return os.path.join(os.environ.get("APPDATA", ""), "Snapmaker_Orca", "user", "default")
    if s == "Darwin":
        return os.path.expanduser("~/Library/Application Support/Snapmaker_Orca/user/default")
    return os.path.expanduser("~/.config/Snapmaker_Orca/user/default")


def main():
    p = argparse.ArgumentParser(description="Install Snapmaker U1 Quiet presets into Snapmaker Orca")
    p.add_argument("--target", default=default_orca_user_dir(), help="Snapmaker Orca user/default directory")
    args = p.parse_args()

    src_root = os.path.dirname(os.path.abspath(__file__))
    copied = 0
    for sub in ("machine", "filament", "process"):
        sdir = os.path.join(src_root, sub)
        ddir = os.path.join(args.target, sub)
        os.makedirs(ddir, exist_ok=True)
        for fn in sorted(os.listdir(sdir)):
            shutil.copy2(os.path.join(sdir, fn), os.path.join(ddir, fn))
            copied += 1
            print(f"  installed {sub}/{fn}")
    print(f"Done! Installed {copied} files. Please restart Snapmaker Orca.")


if __name__ == "__main__":
    main()
