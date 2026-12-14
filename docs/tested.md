# Tested configuration

## v0.4.0 reference test

The complete rc.6 package was reported working after the reference user's uninstall/reinstall test on Batocera **45-dev-19c6935e0f**, image 2026-12-13 14:05, kernel 7.3.5, x86_64, Wayland/LabWC, Ryzen 7 8745HS/Radeon 780M and a 1920×1080 display. Earlier development tests confirmed physical DualSense motion via SDL, DolphinBar mode 4, one/two powered-on Wiimotes, automatic assignments, Nunchuk operation and combined MotionPlus/Nunchuk identification. Nintendo Land MotionPlus gameplay did not work; the existing Cemu limitations remain. Rumble is enabled in the generated profiles, but the prior logs alone do not prove physical vibration. Other controller models, mixed native Wii Remote configurations and a live upgrade to a future published stable release are not independently validated.

## Historical Batocera 44 validation

Validated on:

- Batocera: **44**
- image date: **2026/10/31 15:58**
- architecture: **x86-64-v3**
- kernel: **7.2.8**
- display server: **Wayland**
- compositor: **LabWC**

Reference hardware:

- AMD Ryzen 7 8745HS
- Radeon 780M
- primary output: HDMI-A-1
- primary resolution: 1920x1080 @ 60 Hz
- data partition: ext4

## Wii U GamePad runtime

Validated end-to-end on the reference single-display system:

- automatic detection of the TV audio sink
- automatic detection of the physical display layout
- automatic GamePad placement at the correct logical position
- virtual `WIIU-GAMEPAD` output at 854x480
- Cemu GamePad View moved/fullscreened on the virtual output
- Android GamePad video through Sunshine/Moonlight
- direct touchscreen input mapped to the GamePad output
- local DualSense controls
- separate TV / GamePad audio routing
- Sunshine NoCursor capture
- clean shutdown and return to EmulationStation
- automatic cleanup of virtual output and audio sink
- Sunshine Web UI pairing from Android
- manual Moonlight host entry by IPv4 when automatic discovery is unavailable
- Moonlight fullscreen mode
- fixed anti-gesture bezel restored to 16 dp left/right and 24 dp top/bottom

The multi-monitor layout algorithm is additionally covered by automated tests for:

- monitor already positioned to the right
- monitor positioned to the left
- scaled output
- rotated output
- existing `WIIU-GAMEPAD` output
- primary display with a non-zero/negative Y position

Reference auto-detected values on the validation machine:

```text
TV sink: alsa_output.pci-0000_c3_00.1.hdmi-stereo-extra1
Primary output: HDMI-A-1
GamePad position: 1920,0
```

These values are **not hard-coded** in the portable runtime; they are recorded only as the reference test result.

## Android / Moonlight WiiU

The final production-signed APK was tested on the reference Android device after signing and was validated end-to-end before publication.

Validated behavior includes:

- 854x480 / 60 FPS automatic Wii U profile
- direct touch input
- fullscreen enabled
- fixed safe bezel: 16 dp left/right, 24 dp top/bottom
- bitrate left automatic by default, with manual adjustment available if required
- successful pairing through Sunshine's Web UI

## Known limitation

The original validated Batocera 44 image shipped Cemu commit:

```text
3310f3b8b184d64a62b89fd59088c799432badf5
```

That revision predates upstream Cemu PR #2099 (`sndcore: Fix DRC device mix mask indexing`).

As a result, the Batocera stock Cemu build can still exhibit the DRC/GamePad audio mix bug that originally motivated that upstream fix. This limitation is independent of the Wii U GamePad streaming/runtime integration itself.
