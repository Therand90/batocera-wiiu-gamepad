#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
ACTIVE=/userdata/system/wiiu-gamepad
[ "$(id -u)" = 0 ] || { echo 'Exécuter en root / Run as root.' >&2; exit 1; }
[ -x "$ACTIVE/bin/session-start.sh" ] && [ -x "$ACTIVE/sunshine/Sunshine-NoCursor.AppImage" ] || { echo 'Runtime principal absent / Core Wii U GamePad runtime missing.' >&2; exit 1; }
if pidof cemu >/dev/null 2>&1 || pidof dolphin-emu >/dev/null 2>&1; then echo 'Fermez Cemu et Dolphin / Close Cemu and Dolphin first.' >&2; exit 1; fi
/usr/bin/python -c 'from batocera_launch.emulators.cemu import Cemu; assert callable(Cemu.before_run)' || { echo 'Lanceur Batocera 45 requis / Batocera 45 launcher required.' >&2; exit 1; }
if ! command -v xterm >/dev/null && ! command -v lxterminal >/dev/null && ! command -v xfce4-terminal >/dev/null; then
    echo 'Warning: no supported terminal for the F1 updater; SSH still works.'
fi
(cd "$ROOT/payload/extras/wiimote/lib" && sha256sum -c SHA256SUMS)
/usr/bin/python -m compileall -q "$ROOT/payload"
mkdir -p "$ACTIVE/backups"
BACKUP=$(mktemp -d "$ACTIVE/backups/v040-install-XXXXXXXX")
for name in motion extras/wiimote options.json integration.py updater.py ui.py open-updater.sh wiiu-gamepad.png wiiu-gamepad.svg uninstall.sh VERSION; do
    if [ -e "$ACTIVE/$name" ]; then mkdir -p "$BACKUP/$(dirname "$name")"; cp -a "$ACTIVE/$name" "$BACKUP/$name"; fi
done
ES=/userdata/system/configs/emulationstation
APPS=/userdata/system/.local/share/applications
for name in es_systems_wiiu_gamepad.cfg es_systems_wiiu_motion_test.cfg; do
    if [ -f "$ES/$name" ]; then cp -a "$ES/$name" "$BACKUP/$name"; fi
done
if [ -f "$APPS/wiiu-gamepad-updater.desktop" ]; then cp -a "$APPS/wiiu-gamepad-updater.desktop" "$BACKUP/"; fi
# Determine previous options before overwriting modules.
DEFAULTS=$(/usr/bin/python "$ROOT/payload/integration.py" options)
GYRO=$(/usr/bin/python -c 'import json,sys; print("on" if json.loads(sys.argv[1])["gyro"] else "off")' "$DEFAULTS")
WII=$(/usr/bin/python -c 'import json,sys; print("on" if json.loads(sys.argv[1])["wiimote"] else "off")' "$DEFAULTS")
if [ "$#" -eq 0 ]; then
    SELECTED=$(/usr/bin/python "$ROOT/payload/ui.py" choose --defaults "$DEFAULTS")
    GYRO=$(/usr/bin/python -c 'import json,sys; print("on" if json.loads(sys.argv[1])["gyro"] else "off")' "$SELECTED")
    WII=$(/usr/bin/python -c 'import json,sys; print("on" if json.loads(sys.argv[1])["wiimote"] else "off")' "$SELECTED")
else
    while [ "$#" -gt 0 ]; do
        case "$1" in --gyro) GYRO="$2";; --wiimote) WII="$2";; *) echo "Unknown option: $1" >&2; exit 1;; esac
        shift 2
    done
fi
case "$GYRO" in on|off) ;; *) echo 'Invalid gyro option' >&2; exit 1;; esac
case "$WII" in on|off) ;; *) echo 'Invalid Wiimote option' >&2; exit 1;; esac
rollback() {
    echo "Échec de l’installation / Installation failed. Restoring snapshot $BACKUP" >&2
    for name in motion extras/wiimote options.json integration.py updater.py ui.py open-updater.sh wiiu-gamepad.png wiiu-gamepad.svg uninstall.sh VERSION; do
        rm -rf -- "${ACTIVE:?}/$name"
        if [ -e "$BACKUP/$name" ]; then mkdir -p "$ACTIVE/$(dirname "$name")"; cp -a "$BACKUP/$name" "$ACTIVE/$name"; fi
    done
    for name in es_systems_wiiu_gamepad.cfg es_systems_wiiu_motion_test.cfg; do
        rm -f "$ES/$name"; if [ -f "$BACKUP/$name" ]; then cp -a "$BACKUP/$name" "$ES/$name"; fi
    done
    rm -f "$APPS/wiiu-gamepad-updater.desktop"
    if [ -f "$BACKUP/wiiu-gamepad-updater.desktop" ]; then cp -a "$BACKUP/wiiu-gamepad-updater.desktop" "$APPS/"; fi
}
trap rollback ERR
cp -a "$ROOT/payload/." "$ACTIVE/"
chmod +x "$ACTIVE/motion/launcher.py" "$ACTIVE/open-updater.sh"
/usr/bin/python "$ACTIVE/integration.py" apply --gyro "$GYRO" --wiimote "$WII"
install -m 644 "$ROOT/VERSION" "$ACTIVE/VERSION"
trap - ERR
printf '\nSauvegarde / Backup: %s\n' "$BACKUP"
/usr/bin/python "$ACTIVE/ui.py" finish
