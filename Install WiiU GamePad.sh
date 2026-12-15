#!/bin/bash
# Start the installer from a file manager, regardless of its working directory.
ROOT="$(cd -- "$(dirname -- "$0")" && pwd)" || exit 1
LOG=/userdata/system/wiiu-gamepad-installer-launch.log
if ! touch "$LOG" 2>/dev/null; then
    LOG="${TMPDIR:-/tmp}/wiiu-gamepad-installer-launch.log"
fi
{
    printf '\n===== %s =====\n' "$(date)"
    printf 'Installer: %s\n' "$ROOT"
    printf 'DISPLAY=%s WAYLAND_DISPLAY=%s\n' "${DISPLAY:-}" "${WAYLAND_DISPLAY:-}"
    /usr/bin/python "$ROOT/install-local.py"
} >> "$LOG" 2>&1
status=$?
if [ "$status" -ne 0 ]; then
    printf 'Launcher failed: %s\n' "$status" >> "$LOG"
    if command -v zenity >/dev/null 2>&1; then
        zenity --error --text="WiiU GamePad installer failed. See $LOG" || true
    fi
fi
exit "$status"
