#!/bin/bash
set -eu
ROOT=/userdata/system/wiiu-gamepad
exec /usr/bin/python "$ROOT/ui.py" terminal --runner '["/usr/bin/python", "/userdata/system/wiiu-gamepad/updater.py"]' --title 'WiiU GamePad'
