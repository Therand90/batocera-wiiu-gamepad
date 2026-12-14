# Architecture

## Batocera lifecycle

`/userdata/system/scripts/wiiu-gamepad.sh` only reacts to Wii U launches.

### gameStart

1. Re-inject the required LabWC rules if Batocera regenerated `rc.xml` at boot.
2. Detect the current TV audio sink and physical display layout.
3. Refresh Sunshine's allowed local Web UI origins from the machine's active IPv4 addresses.
4. Patch only the required Cemu audio fields.
5. Create `WIIU-GAMEPAD` through LabWC's virtual-output action.
6. Configure the virtual output as 854x480 and place it after the right-most logical edge of all active physical displays.
7. Create the `WIIU_GAMEPAD_AUDIO` null sink.
8. Start a detached session runner so the Batocera launcher is not blocked.
9. Wait for Cemu, start the audio guard, then launch Sunshine NoCursor.

The display-placement calculation accounts for existing monitors, output position, scaling, and
90°/270° rotation. If the layout parser cannot understand an unexpected `wlr-randr` format, the
runtime falls back to placing the GamePad directly after Batocera's primary display.

The detached runner uses Python `subprocess.Popen(..., start_new_session=True, close_fds=True)`. This behavior is intentional: using `setsid` directly kept Batocera's launcher attached during development and caused a long black-screen delay before Cemu appeared.

### gameStop

1. Terminate the detached Sunshine/audio session group.
2. Restore the detected TV audio sink as default.
3. Remove only `WIIU_GAMEPAD_AUDIO`.
4. Remove `WIIU-GAMEPAD`.
5. Clean `/tmp/wiiu-gamepad`.

## Sunshine lifecycle

Sunshine NoCursor is **not** a permanent system service.

It starts only after Cemu is detected during a Wii U session and stops when the Wii U game exits.
This keeps the host inactive when the GamePad stream is not needed.

As a consequence, first-time Moonlight pairing must be performed while a Wii U game is running.
See `docs/pairing.md`.

## LabWC

Batocera 44 regenerates `/userdata/system/.config/labwc/rc.xml` at boot. The project therefore re-applies three narrowly scoped pieces at every Wii U launch:

- virtual-output add/remove keybinds;
- a `GamePad View*` window rule that moves Cemu's GamePad window to `WIIU-GAMEPAD` and fullscreen it;
- mapping `libvirtualhid Touchscreen` exclusively to `WIIU-GAMEPAD` with mouse emulation disabled.

## Audio

Cemu is configured with two outputs:

- TV output -> the currently detected Batocera default/physical sink;
- GamePad output -> `WIIU_GAMEPAD_AUDIO`.

The audio guard identifies Cemu sink inputs and continuously keeps them on their intended sinks while Cemu is running.

## Sunshine Web UI security

The runtime keeps Sunshine's Web UI LAN-scoped and automatically writes the machine's active
IPv4 origins to `csrf_allowed_origins`. This allows pairing from a browser on the local network
without hard-coding a machine-specific IP into the release package.

## Optional Cemu integration (v0.4.0)

The installed `options.json` holds independent gyro and Wiimote choices. When either is enabled, the project creates a Wii U-only EmulationStation override in the user configuration, based on the stock Batocera 45 system definition. The custom Python launcher wraps Cemu's `before_run` hook, after Batocera has generated controller profiles. It falls back to the original launcher if the module cannot be imported. Disabling both options removes the owned override; unrelated custom Wii U definitions are not overwritten.

The motion probe uses system SDL3, matching the UUID of the physical SDL controller already assigned to the emulated GamePad. It enables motion only when both sensors can be enabled. It does not consume Android motion data.

The separate Wiimote extra checks for a mode-4 DolphinBar and queries HID status and accessory registers in a bounded subprocess. It adds native Wiimote profiles to free slots after the GamePad, preserving existing profiles. The private HIDAPI-enabled SDL3 and IR5 library are preloaded into Cemu only when the extra is enabled and remotes are detected. The advanced IR filter is not loaded. Native MotionPlus support in Cemu itself is incomplete.

## Installer and updater (v0.4.0)

The permanent F1 shortcut opens the bilingual terminal menu. Options persist across upgrades. The updater fetches the latest stable release metadata and validates the expected ZIP and matching SHA-256 file before installing. Uninstall removes owned integration files and moves the runtime into a backup directory rather than deleting game data or resetting emulator preferences.
