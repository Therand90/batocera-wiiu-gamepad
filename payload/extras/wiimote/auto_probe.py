#!/usr/bin/python

import ctypes as C
import os
import time
from pathlib import Path

BASE = Path(__file__).parent

os.environ["SDL_JOYSTICK_HIDAPI"] = "0"
os.environ["SDL_HIDAPI_ENUMERATE_ONLY_CONTROLLERS"] = "0"

sdl = C.CDLL(str(BASE / "lib/libSDL3.so.0"))

class Info(C.Structure):
    pass

Info._fields_ = [
    ("path", C.c_char_p),
    ("vendor_id", C.c_ushort),
    ("product_id", C.c_ushort),
    ("serial_number", C.c_wchar_p),
    ("release_number", C.c_ushort),
    ("manufacturer_string", C.c_wchar_p),
    ("product_string", C.c_wchar_p),
    ("usage_page", C.c_ushort),
    ("usage", C.c_ushort),
    ("interface_number", C.c_int),
    ("interface_class", C.c_int),
    ("interface_subclass", C.c_int),
    ("interface_protocol", C.c_int),
    ("bus_type", C.c_int),
    ("next", C.POINTER(Info)),
]

def bind(name, result, *args):
    f = getattr(sdl, name)
    f.restype = result
    f.argtypes = args
    return f

init = bind("SDL_hid_init", C.c_int)
exit_hid = bind("SDL_hid_exit", C.c_int)

enumerate_hid = bind(
    "SDL_hid_enumerate",
    C.POINTER(Info), C.c_ushort, C.c_ushort
)

free_hid = bind(
    "SDL_hid_free_enumeration", None, C.POINTER(Info)
)

open_hid = bind(
    "SDL_hid_open_path", C.c_void_p, C.c_char_p
)

close_hid = bind(
    "SDL_hid_close", None, C.c_void_p
)

write_hid = bind(
    "SDL_hid_write",
    C.c_int, C.c_void_p, C.c_void_p, C.c_size_t
)

read_hid = bind(
    "SDL_hid_read_timeout",
    C.c_int, C.c_void_p, C.c_void_p,
    C.c_size_t, C.c_int
)

get_error = bind("SDL_GetError", C.c_char_p)

def send(handle, packet):
    return write_hid(handle, packet, len(packet))

def receive(handle, predicate, timeout=0.45):
    deadline = time.monotonic() + timeout
    buffer = C.create_string_buffer(64)

    while time.monotonic() < deadline:
        n = read_hid(handle, buffer, len(buffer), 40)

        if n < 0:
            return None

        if n > 0:
            data = buffer.raw[:n]
            if predicate(data):
                return data

    return None

def read_register(handle, address):
    packet = (
        bytes([0x17, 0x04])
        + address.to_bytes(3, "big")
        + bytes([0, 6])
    )

    if send(handle, packet) < 0:
        return None

    response = receive(
        handle,
        lambda p: len(p) >= 6
        and p[0] == 0x21
        and int.from_bytes(p[4:6], "big")
            == (address & 0xffff)
    )

    if not response or response[3] & 15:
        return None

    size = (response[3] >> 4) + 1

    if size != 6 or len(response) < 12:
        return None

    return response[6:12]

def write_register(handle, address, value):
    packet = (
        bytes([0x16, 0x04])
        + address.to_bytes(3, "big")
        + bytes([1, value])
        + bytes(15)
    )

    if send(handle, packet) < 0:
        return False

    ack = receive(
        handle,
        lambda p: len(p) >= 5
        and p[0] == 0x22
        and p[3] == 0x16
    )

    time.sleep(0.025)
    return bool(ack and ack[4] == 0)

def fmt(value):
    return value.hex(" ") if value else "ABSENT"


import json

def detect():
    if init() != 0:
        raise RuntimeError("Initialisation HIDAPI impossible")

    head = enumerate_hid(0x057e, 0)
    devices = []
    detected = []
    warnings = []

    try:
        p = head

        while p:
            info = p.contents
            p = info.next

            if info.product_id not in (0x0306, 0x0330):
                continue

            name = info.product_string or ""

            if name == "Nintendo RVL-CNT-01-UC":
                continue

            if "mayflash" not in name.lower():
                raise RuntimeError(
                    "Autre Wiimote HID presente : "
                    "ordre Cemu non garanti"
                )

            devices.append((
                bytes(info.path),
                info.interface_number
            ))

        # Conserver l'ordre SDL, comme Cemu.
        active = 0

        for path, interface in devices:
            handle = open_hid(path)

            if not handle:
                warnings.append(
                    f"Interface {interface} inaccessible"
                )
                continue

            try:
                if send(handle, bytes([0x15, 0])) < 0:
                    continue

                index = active
                active += 1

                status = receive(
                    handle,
                    lambda p: len(p) >= 7 and p[0] == 0x20
                )

                if not status:
                    warnings.append(
                        f"Interface {interface} : statut absent"
                    )
                    continue

                connected = bool(status[3] & 2)

                mp = read_register(handle, 0xa600fa)
                ext = read_register(handle, 0xa400fa)

                if connected:
                    write_register(handle, 0xa400f0, 0x55)
                    write_register(handle, 0xa400fb, 0x00)

                    ext = (
                        read_register(handle, 0xa400fa)
                        or ext
                    )

                    mp = (
                        read_register(handle, 0xa600fa)
                        or mp
                    )

                motionplus = bool(
                    mp and len(mp) == 6
                    and mp[2:4] == b"\xa6\x20"
                    and mp[5] == 5
                )

                motionplus = motionplus or bool(
                    ext and len(ext) == 6
                    and ext[2:4] == b"\xa4\x20"
                    and ext[5] == 5
                )

                nunchuk = bool(
                    connected and ext
                    and ext == bytes.fromhex("0000a4200000")
                )

                if connected and not nunchuk and not motionplus:
                    warnings.append(
                        f"Interface {interface} : "
                        "extension inconnue"
                    )

                device_type = (
                    6 if motionplus and nunchuk else
                    5 if motionplus else
                    1 if nunchuk else
                    0
                )

                detected.append({
                    "index": index,
                    "interface": interface,
                    "device_type": device_type,
                    "motionplus": motionplus,
                    "nunchuk": nunchuk,
                    "battery": status[6]
                })

            finally:
                close_hid(handle)

    finally:
        if head:
            free_hid(head)

        exit_hid()

    return {
        "controllers": detected,
        "warnings": warnings
    }

if __name__ == "__main__":
    print(json.dumps(detect()))
