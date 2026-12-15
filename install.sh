#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
ACTIVE=/userdata/system/wiiu-gamepad
[ "$(id -u)" = 0 ] || { echo 'Exécuter en root / Run as root.' >&2; exit 1; }
if pidof cemu >/dev/null 2>&1 || pidof dolphin-emu >/dev/null 2>&1; then
    echo 'Fermez Cemu et Dolphin / Close Cemu and Dolphin first.' >&2; exit 1
fi
/usr/bin/python -c 'from batocera_launch.emulators.cemu import Cemu; assert callable(Cemu.before_run)' || { echo 'Batocera 45 requis / Batocera 45 required.' >&2; exit 1; }
(cd "$ROOT" && sha256sum -c SHA256SUMS.txt >/dev/null)
(cd "$ROOT/payload/extras/wiimote/lib" && sha256sum -c SHA256SUMS)
/usr/bin/python -m compileall -q "$ROOT/payload"
if [ "$#" -eq 0 ]; then
    DEFAULTS=$(/usr/bin/python "$ROOT/payload/integration.py" options)
    SELECTED=$(/usr/bin/python "$ROOT/payload/ui.py" choose --defaults "$DEFAULTS")
    GYRO=$(/usr/bin/python -c 'import json,sys; print("on" if json.loads(sys.argv[1])["gyro"] else "off")' "$SELECTED")
    WII=$(/usr/bin/python -c 'import json,sys; print("on" if json.loads(sys.argv[1])["wiimote"] else "off")' "$SELECTED")
else
    GYRO=; WII=
    while [ "$#" -gt 0 ]; do
        [ "$#" -ge 2 ] || exit 1
        case "$1" in --gyro) GYRO="$2";; --wiimote) WII="$2";; *) echo "Unknown option: $1" >&2; exit 1;; esac
        shift 2
    done
fi
case "$GYRO" in on|off) ;; *) exit 1;; esac
case "$WII" in on|off) ;; *) exit 1;; esac
# Preflight the generated override before changing the core runtime.
PYTHONPATH="$ROOT/payload" /usr/bin/python - "$GYRO" "$WII" <<'PY'
import integration as i
import sys
for p, launcher in [(i.ES/i.NAME,i.LAUNCHER),(i.ES/i.LEGACY,i.LEGACY_LAUNCHER)]:
    if p.exists() and not i.owned(p,launcher):
        raise SystemExit('Unrelated override: '+str(p))
if 'on' in sys.argv[1:]:
    i.generate(i.STOCK,i.LAUNCHER)
    for p in i.ES.glob('es_systems*.cfg'):
        if p.name in (i.NAME,i.LEGACY): continue
        if any(s.findtext('name')=='wiiu' for s in i.ET.parse(p).getroot().findall('system')):
            raise SystemExit('Existing custom Wii U configuration: '+str(p))
PY
chmod +x "$ROOT/files/sunshine/Sunshine-NoCursor.AppImage"
bash "$ROOT/base-install.sh"
bash "$ROOT/install-options.sh" --gyro "$GYRO" --wiimote "$WII"
