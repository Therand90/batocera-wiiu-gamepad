#!/bin/bash
set -euo pipefail
ACTIVE=/userdata/system/wiiu-gamepad
[ "$(id -u)" = 0 ] || { echo 'Exécuter en root / Run as root.' >&2; exit 1; }
if pidof cemu >/dev/null 2>&1 || pidof dolphin-emu >/dev/null 2>&1; then echo 'Fermez Cemu et Dolphin / Close Cemu and Dolphin first.' >&2; exit 1; fi
[ -d "$ACTIVE" ] && [ ! -L "$ACTIVE" ] || { echo 'Runtime absent or symlink; refusing.' >&2; exit 1; }
[ -f "$ACTIVE/integration.py" ] || { echo 'Expected v0.4 runtime missing.' >&2; exit 1; }
export BACKUP
BACKUP=$(mktemp -d /userdata/system/wiiu-gamepad-uninstalled-XXXXXXXX)
chmod 700 "$BACKUP"
# Prepare and validate the changes before modifying files.
PYTHONPATH="$ACTIVE" /usr/bin/python - <<'PY'
from pathlib import Path
import integration as i
import shutil, os, re, xml.etree.ElementTree as ET
b=Path(os.environ['BACKUP']); sysdir=Path('/userdata/system')
paths=[sysdir/'batocera.conf',sysdir/'.config/labwc/rc.xml',sysdir/'configs/cemu/settings.xml',sysdir/'scripts/wiiu-gamepad.sh',sysdir/'services/wiiu_gamepad_settings',i.ES/i.NAME,i.ES/i.LEGACY,i.APPS/'wiiu-gamepad-updater.desktop']
for p,launcher in [(i.ES/i.NAME,i.LAUNCHER),(i.ES/i.LEGACY,i.LEGACY_LAUNCHER)]:
    if p.exists() and not i.owned(p,launcher): raise SystemExit('Unrelated override: '+str(p))
for p in paths:
    if p.is_file():
        dst=b/p.relative_to(sysdir);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
rc=sysdir/'.config/labwc/rc.xml'
if rc.is_file():
    s=rc.read_text()
    patterns=[r'\s*<keybind key="W-C-F11">\s*<action name="VirtualOutputAdd" output_name="WIIU-GAMEPAD"\s*/>\s*</keybind>',r'\s*<keybind key="W-C-F12">\s*<action name="VirtualOutputRemove" output_name="WIIU-GAMEPAD"\s*/>\s*</keybind>',r'\s*<windowRule title="GamePad View\*">\s*<action name="MoveToOutput">\s*<output>WIIU-GAMEPAD</output>\s*</action>\s*<action name="ToggleFullscreen"\s*/>\s*</windowRule>',r'\s*<touch deviceName="libvirtualhid Touchscreen"\s+mapToOutput="WIIU-GAMEPAD"\s+mouseEmulation="no"\s*/>']
    for pat in patterns:s=re.sub(pat,'\n',s,flags=re.S)
    ET.fromstring(s)
    (b/'rc-clean.xml').write_text(s)
PY
[ ! -x "$ACTIVE/bin/session-stop.sh" ] || "$ACTIVE/bin/session-stop.sh"
if [ -f /userdata/system/services/wiiu_gamepad_settings ]; then
    batocera-services disable wiiu_gamepad_settings
fi
/usr/bin/python "$ACTIVE/integration.py" remove
# The legacy override was checked above; remove only this project-owned file.
rm -f /userdata/system/configs/emulationstation/es_systems_wiiu_motion_test.cfg
rm -f /userdata/system/scripts/wiiu-gamepad.sh /userdata/system/services/wiiu_gamepad_settings
if [ -f "$BACKUP/rc-clean.xml" ]; then
    cp "$BACKUP/rc-clean.xml" /userdata/system/.config/labwc/rc.xml
fi
mv "$ACTIVE" "$BACKUP/runtime"
printf '\nDésinstallation terminée / Uninstall complete.\nSauvegarde / Backup: %s\nRedémarrez Batocera / Restart Batocera.\n' "$BACKUP"
printf 'Préférences Cemu/Batocera et données Android conservées / Cemu/Batocera preferences and Android data preserved.\n'
