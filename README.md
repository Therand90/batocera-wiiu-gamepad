# Batocera Wii U GamePad

[Documentation française](docs/README.fr.md)

Turn an Android phone or tablet into a second-screen Wii U GamePad for Cemu, with direct touch, separate audio and automatic Sunshine/Moonlight streaming.

> **v0.4.0 preparation:** the complete rc.6 package has been tested on the reference Batocera 45 development system. This branch is preparing the next release; the stable release is not published yet. The Android client remains v0.2.0.

## Demo

[Watch the 45-second demo on YouTube](https://youtu.be/xEgMME6IQfo) · [Original MP4](media/gamepad-demo.mp4)

The demo shows the original Batocera 44 setup. The v0.4.0 package targets Batocera 45 (x86_64, Wayland/LabWC) with the Python `batocera-launch` Cemu hook. Compatibility with other builds is not guaranteed. For Batocera 44, use the earlier compatible release.

## What it does

- Virtual 854×480 GamePad screen, automatically placed beside the physical displays.
- Direct Android touch mapped to the GamePad only; separate TV and GamePad audio.
- Sunshine NoCursor starts and stops with Wii U games.
- Optional automatic motion controls for compatible physical controllers.
- Optional native Wii Remote support through a Mayflash DolphinBar in mode 4.
- Permanent installer/updater in Applications (F1), with bilingual French/English prompts.

## Installation

1. Download the complete release ZIP from [Releases](https://github.com/Therand90/batocera-wiiu-gamepad/releases) (not GitHub's automatic source ZIP). For v0.4.0, use the corresponding release once available.
2. Extract it to a writable folder on Batocera. Verify the ZIP SHA-256 using the accompanying checksum if possible.
3. Close Cemu and Dolphin. Press **F1**, open the extracted folder and execute **Install WiiU GamePad.sh**. SSH is not required. Alternatively, run `bash install.sh` from the extracted folder as root.
4. Choose the optional features with `y/n`. Enter keeps the displayed default; `o` is also accepted.
5. Restart EmulationStation or reboot Batocera.
6. Install the project-specific **Moonlight WiiU** APK from the release's `android/` directory on the Android device.

The full package includes Sunshine NoCursor and the production-signed Moonlight WiiU APK. After installation and saving or installing the APK, the extracted folder can be deleted. No Android app update is needed if the same v0.2.0 production APK is already installed.

### Optional features

| Option | Behavior |
| --- | --- |
| Automatic motion controls | Enables motion on the physical SDL controller assigned to the emulated GamePad when both accelerometer and gyroscope are available. Enabled by default on a fresh install. |
| Wiimote / DolphinBar extra | Detects powered-on Wii Remotes and attached accessories before launching Cemu; assigns free player slots after the GamePad, sets IR sensitivity level 5 and enables rumble in generated profiles. Disabled by default on a fresh install. |

Both choices are independent and can be changed later. With both disabled, the custom Cemu launch override is removed. No phone gyroscope or synthetic motion fallback is provided. Other controller models are supported only if SDL exposes both required sensors; DualSense is the reference-tested model.

For the Wiimote extra, select **DolphinBar mode 4**, pair and switch on the remotes, and attach only the accessories required by the game before launch. The extra detects Nunchuk and MotionPlus identifiers, but **native MotionPlus gameplay is limited by Cemu** ([#1717](https://github.com/cemu-project/Cemu/issues/1717)); Metroid Blast aiming has a related known issue ([#1716](https://github.com/cemu-project/Cemu/issues/1716)). Advanced IR stabilization is not included in the active runtime. Hot-plugging accessories or remotes during gameplay is not a supported workflow. Only the DolphinBar setup has been tested; mixed native HID/Bluetooth Wii Remote setups are not guaranteed.

## First connection

1. Put both devices on the same local network.
2. Launch a Wii U game in EmulationStation; wait for Cemu and Sunshine to start.
3. Open Moonlight WiiU and select Batocera. If discovery fails, press **+** and enter its local IPv4 address only.
4. Moonlight displays a four-digit PIN. Open Sunshine's Web UI at `https://<BATOCERA-IP>:47990` on your local network.
5. Create Web UI credentials on first use (no default account is provided), or use existing credentials on an upgrade. Enter the PIN under **PIN Pairing** and connect.

See [pairing](docs/pairing.md) and [Android settings](docs/android.md). Keep the 854×480 / 60 FPS profile; bitrate and fullscreen can be adjusted as needed. The fixed anti-gesture bezel is intentional.

## Updates, options and removal

Open **Applications (F1) → WiiU GamePad**:

- **Check for stable update**: looks for a newer stable GitHub release, downloads the named ZIP and checksum, verifies SHA-256, preserves selected options and removes its temporary downloads. Prereleases are not offered.
- **Change optional features**: change either choice without downloading an update; restart EmulationStation afterwards.
- **Uninstall**: closes the integration, removes the project-owned launcher override, hook, service, LabWC rules and shortcut, and moves the runtime to a backup directory. Close emulators first, then restart Batocera. Cemu/Batocera preferences and Android data are not reset. No game files or saves are removed. A new Sunshine pairing may be necessary after reinstalling.

The runtime lives in `/userdata/system/wiiu-gamepad`; the Wii U hook is under `/userdata/system/scripts`. Upgrades preserve existing Sunshine pairing files, certificates and credentials. Do not share these private files. The updater is also accessible via `/usr/bin/python /userdata/system/wiiu-gamepad/updater.py`.

## Notes and support

The installer enables Wii U touch and supplies the GamePad setting if missing. The boot service and launch hook restore a missing `wiiu.cemu_gamepad=true`; explicit values and per-game overrides are preserved. Optional features use the Batocera 45 launcher and user configuration only, without modifying `/usr`. If a future Batocera build changes the launcher, compatibility must be rechecked.

Cemu PR [#2099](https://github.com/cemu-project/Cemu/pull/2099) fixes the DRC audio mix issue identified during ZombiU testing. Use a Cemu build containing that fix.

[Architecture](docs/architecture.md) · [Troubleshooting](docs/troubleshooting.md) · [Tested configurations](docs/tested.md) · [Build provenance](docs/provenance.md)

## License and privacy

Project integration code is GPL-3.0. Sunshine, Moonlight and SDL retain their own licenses and copyright notices. No Sunshine credentials, private signing keys, pairing state, Wii U system libraries or proprietary game files are distributed.
