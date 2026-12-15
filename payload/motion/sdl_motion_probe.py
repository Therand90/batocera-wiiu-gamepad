#!/usr/bin/python

import ctypes as C
import json
import os

os.environ["SDL_JOYSTICK_HIDAPI"] = "0"

sdl = C.CDLL("libSDL3.so.0")

class GUID(C.Structure):
    _fields_ = [("data", C.c_uint8 * 16)]

def bind(name, result, *args):
    f = getattr(sdl, name)
    f.restype = result
    f.argtypes = args
    return f

init = bind("SDL_Init", C.c_bool, C.c_uint32)
quit_sdl = bind("SDL_Quit", None)

hint = bind(
    "SDL_SetHint", C.c_bool,
    C.c_char_p, C.c_char_p
)

get_pads = bind(
    "SDL_GetGamepads",
    C.POINTER(C.c_uint32),
    C.POINTER(C.c_int)
)

get_guid = bind(
    "SDL_GetGamepadGUIDForID",
    GUID, C.c_uint32
)

get_name = bind(
    "SDL_GetGamepadNameForID",
    C.c_char_p, C.c_uint32
)

open_pad = bind(
    "SDL_OpenGamepad",
    C.c_void_p, C.c_uint32
)

close_pad = bind(
    "SDL_CloseGamepad", None, C.c_void_p
)

has_sensor = bind(
    "SDL_GamepadHasSensor",
    C.c_bool, C.c_void_p, C.c_int
)

enable_sensor = bind(
    "SDL_SetGamepadSensorEnabled",
    C.c_bool, C.c_void_p, C.c_int, C.c_bool
)

free = bind("SDL_free", None, C.c_void_p)
error = bind("SDL_GetError", C.c_char_p)

hint(b"SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS", b"1")
hint(b"SDL_JOYSTICK_ENHANCED_REPORTS", b"1")

if not init(0x00002000):
    raise RuntimeError(error())

result = []
counts = {}
number = C.c_int()
ids = get_pads(C.byref(number))

try:
    for i in range(number.value):
        ident = ids[i]
        guid = bytes(get_guid(ident).data).hex()

        index = counts.get(guid, 0)
        counts[guid] = index + 1

        name = get_name(ident) or b"Unknown"
        pad = open_pad(ident)

        accel = False
        gyro = False

        if pad:
            try:
                accel = bool(
                    has_sensor(pad, 1)
                    and enable_sensor(pad, 1, True)
                )

                gyro = bool(
                    has_sensor(pad, 2)
                    and enable_sensor(pad, 2, True)
                )
            finally:
                close_pad(pad)

        result.append({
            "name": name.decode(errors="replace"),
            "uuid": f"{index}_{guid}",
            "accelerometer": accel,
            "gyroscope": gyro,
            "motion_supported": accel and gyro
        })

finally:
    if ids:
        free(ids)
    quit_sdl()

print(json.dumps(result))
