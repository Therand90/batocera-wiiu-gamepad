#!/usr/bin/env python3
"""Rebuild the altered SDL and IR5 shim; not a bit-identical build guarantee."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import urllib.request

SDL = '147a8ee32dbf9ac02f3794964490687b6bbda1bc'
BATOCERA = '19c6935e0f9f8d4fd60dcb43b00096fbc01fe509'
PATCHES = {
 '001-fix_pad_order.patch':'d62866c274e8effadaad998179d09a59d9865986',
 '002-sort_devices_force_udev_sorting.patch':'434352b94f9e54664e3c905373d07b3d8d690a2c',
 '003-fix_pad_name.patch':'430297b2ef4f3a9056bd0a4b36f6726a285a70e4',
 '004-crc-is-zero.patch':'be39c954fc474d1c08fbe5fdf1400dae8cec5c56',
 '005-buttons-doesnt-make-joysticks.patch':'7d7345b456371ec987a3816ce651e411ce0ed2d8',
 '006-disable-gamepadmapping.patch':'482deefc7b28586bd6b08bb3e0e382e6a67f75c9',
 '007-disable_joystickShouldIgnoreEvent.patch':'251c9592398581fd73a2a4fc13b52366d3d1052f',
 '008-invert-trigger-support.patch':'8ac3ca0717537c54c43cd18509dd41827f9a32aa',
 '009-input_as_retroarch_udev.patch':'8cf3ba69f592c0d8139d7f489b89f2ce4fc5df34',
 '010-limit-ABS-MAX.patch':'1774245bd50dbdcd9c4718d712480838057700e6',
 '011-hat-definition.patch':'55590792368ea17e95df28b91c93a9d164ed6209',
 '012-SDL_SCREEN.patch':'414602af3e1c79ca1f7c6ac8381575fbf9164fc3',
 '013-vidpidwith0.patch':'2ce8b4895187fd33fdb67bdbda73738b41e81827',
}

def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def main():
    root = Path(__file__).resolve().parent
    src = root / 'SDL'
    run('git', 'init', str(src))
    run('git', '-C', str(src), 'fetch', '--depth=1', 'https://github.com/libsdl-org/SDL.git', SDL)
    run('git', '-C', str(src), 'checkout', '--detach', 'FETCH_HEAD')
    assert subprocess.check_output(['git', '-C', str(src), 'rev-parse', 'HEAD'], text=True).strip() == SDL
    for name, digest in sorted(PATCHES.items()):
        url = f'https://raw.githubusercontent.com/batocera-linux/batocera.linux/{BATOCERA}/board/batocera/patches/sdl3/{name}'
        with urllib.request.urlopen(url, timeout=60) as response:
            data = response.read(2*1024*1024)
        assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest() == digest, name
        run('patch', '-p1', '--forward', '--batch', cwd=src, input=data)
    build = root / 'sdl-build'
    run('cmake', '-S', str(src), '-B', str(build), '-DCMAKE_BUILD_TYPE=Release',
        '-DSDL_SHARED=ON', '-DSDL_STATIC=OFF', '-DSDL_HIDAPI=ON',
        '-DSDL_HIDAPI_JOYSTICK=OFF', '-DSDL_HIDAPI_LIBUSB=OFF', '-DSDL_HIDAPI_LIBUSB_SHARED=OFF',
        '-DSDL_WAYLAND=ON', '-DSDL_X11=ON', '-DSDL_TESTS=OFF', '-DSDL_TEST_LIBRARY=OFF', '-DSDL_EXAMPLES=OFF')
    run('cmake', '--build', str(build), '--parallel', '4')
    out = root / 'output'; out.mkdir()
    shutil.copy2(build/'libSDL3.so.0', out/'libSDL3.so.0')
    run('gcc', '-O2', '-Wall', '-Wextra', '-Werror', '-fPIC', '-shared', str(root/'wiimote-ir5.c'), '-o', str(out/'libwiimote-ir5.so'), '-ldl')

if __name__ == '__main__': main()
