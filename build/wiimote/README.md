# Optional DolphinBar runtime — build provenance

The supplied SDL3 is an **altered SDL 3.4.14 build** for Batocera, not the stock SDL release. It keeps all 13 Batocera SDL3 patches from commit `19c6935e0f9f8d4fd60dcb43b00096fbc01fe509` and enables HIDAPI without enabling the HIDAPI joystick backend or libusb. The host SDL3 is not replaced. See the SDL license in `payload/extras/wiimote/lib/SDL3-LICENSE.txt`.

The tested x86_64 binaries are distribution inputs, not checked into Git. Their SHA-256 values are in `payload/extras/wiimote/lib/SHA256SUMS`. The build recipe below reconstructs the source and build configuration; it is not a claim of bit-identical reproducibility (the original Debian base image digest and apt package snapshot were not recorded). Rebuilt binaries require new checksums and hardware regression testing before publication.

From the repository root, on an x86_64 Linux machine with Docker:

```sh
mkdir -p "$PWD/vendor/wiimote"
docker build -t wiiu-gamepad-wiimote-build -f build/wiimote/Dockerfile .
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD/vendor/wiimote:/out" wiiu-gamepad-wiimote-build
sha256sum vendor/wiimote/libSDL3.so.0 vendor/wiimote/libwiimote-ir5.so
```

The IR5 shim source is in `payload/extras/wiimote/src/wiimote-ir5.c`. It changes only the two exact IR sensitivity writes used by Cemu. Advanced IR filtering is intentionally not shipped. The build downloads the pinned SDL commit and exact Batocera patch blobs; patch content is checked using Git blob SHA-1 before applying. SDL source and license: https://github.com/libsdl-org/SDL/tree/147a8ee32dbf9ac02f3794964490687b6bbda1bc ; Batocera patches: https://github.com/batocera-linux/batocera.linux/tree/19c6935e0f9f8d4fd60dcb43b00096fbc01fe509/board/batocera/patches/sdl3 .
