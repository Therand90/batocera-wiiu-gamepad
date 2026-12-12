#!/usr/bin/env python3
"""Restore the system GamePad default only when its key is missing."""
from pathlib import Path
import subprocess

KEY = "wiiu.cemu_gamepad"
CONF = Path("/userdata/system/batocera.conf")


def ensure_gamepad(path=CONF, setter=None):
    """Return True when repaired; preserve explicit values, including false."""
    if setter is None:
        setter = lambda key, value: subprocess.run(
            ["batocera-settings-set", key, value], check=True
        )
    for line in path.read_bytes().splitlines():
        key, sep, _ = line.partition(b"=")
        if sep and key.strip() == KEY.encode("ascii"):
            return False
    setter(KEY, "true")
    print(f"Restored missing {KEY}=true")
    return True


if __name__ == "__main__":
    ensure_gamepad()
