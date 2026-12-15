#!/usr/bin/python
"""Manage only the project's own ES override and persistent options."""
import argparse
import json
import os
import re
import shutil
import tempfile
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

ACTIVE = Path('/userdata/system/wiiu-gamepad')
ES = Path('/userdata/system/configs/emulationstation')
STOCK = Path('/usr/share/emulationstation/es_systems.cfg')
APPS = Path('/userdata/system/.local/share/applications')
NAME = 'es_systems_wiiu_gamepad.cfg'
LEGACY = 'es_systems_wiiu_motion_test.cfg'
LAUNCHER = ACTIVE / 'motion/launcher.py'
LEGACY_LAUNCHER = ACTIVE / 'motion-test/launcher.py'


def atomic(path, content, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.' + path.name + '.')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(content)
        os.chmod(name, mode)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def read_options():
    p = ACTIVE / 'options.json'
    if p.exists():
        data = json.loads(p.read_text())
        return {k: data.get(k) is True for k in ('gyro', 'wiimote')}
    # Preserve the experimental settings when migrating; fresh install defaults.
    legacy = ES / LEGACY
    return {'gyro': True, 'wiimote': legacy.exists() and (ACTIVE / 'extras/wiimote/configure.py').is_file()}


def owned(path, launcher):
    root = ET.parse(path).getroot()
    systems = root.findall('system')
    return (len(systems) == 1 and systems[0].findtext('name') == 'wiiu'
            and (systems[0].findtext('command') or '').split()[0:1] == [str(launcher)])


def generate(stock, launcher):
    root = ET.parse(stock).getroot()
    system = next(s for s in root.findall('system') if s.findtext('name') == 'wiiu')
    cmd = system.find('command')
    if cmd is None or not cmd.text or not re.match(r'^\s*(?:/usr/bin/)?batocera-launch\s', cmd.text):
        raise RuntimeError('Unsupported Batocera Wii U launch command')
    cmd.text = re.sub(r'^\s*(?:/usr/bin/)?batocera-launch(?=\s)', str(launcher), cmd.text, count=1)
    wrapper = ET.Element('systemList'); wrapper.append(system)
    ET.indent(wrapper, space='  ')
    return ET.tostring(wrapper, encoding='utf-8', xml_declaration=True)


def apply(opts):
    for exe in ("cemu", "dolphin-emu"):
        if subprocess.run(["pidof", exe], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
            raise RuntimeError("Close Cemu and Dolphin before changing options")
    target = ES / NAME; legacy = ES / LEGACY
    for p, launcher in [(target, LAUNCHER), (legacy, LEGACY_LAUNCHER)]:
        if p.exists() and not owned(p, launcher):
            raise RuntimeError(f'Refusing to overwrite unrelated override: {p}')
    if any(opts.values()):
        if not Path('/usr/bin/batocera-launch').is_file():
            raise RuntimeError('Optional features require Batocera 45 Python launcher')
        if not LAUNCHER.is_file():
            raise RuntimeError('Motion launcher missing')
        if opts['wiimote']:
            for name in ('configure.py', 'auto_probe.py', 'lib/libSDL3.so.0', 'lib/libwiimote-ir5.so'):
                if not (ACTIVE/'extras/wiimote'/name).is_file():
                    raise RuntimeError('Wiimote component missing: ' + name)
        # Other custom Wii U definitions could take precedence; do not silently override.
        for p in ES.glob('es_systems*.cfg'):
            if p in (target, legacy): continue
            root = ET.parse(p).getroot()
            if any(s.findtext('name') == 'wiiu' for s in root.findall('system')):
                raise RuntimeError('Existing custom Wii U configuration: ' + str(p))
        xml = generate(STOCK, LAUNCHER)
        atomic(target, xml)
    elif target.exists():
        target.unlink()
    if legacy.exists():
        backup = ACTIVE / 'backups/legacy-motion-override.cfg'
        if not backup.exists(): atomic(backup, legacy.read_bytes())
        legacy.unlink()
    atomic(ACTIVE/'options.json', (json.dumps(opts, indent=2)+'\n').encode())


def shortcut():
    p = APPS/'wiiu-gamepad-updater.desktop'
    atomic(p, ('[Desktop Entry]\nType=Application\nName=WiiU GamePad\n'
               f'Comment=Installation, updates and optional features\nExec={ACTIVE}/open-updater.sh\nIcon={ACTIVE}/wiiu-gamepad.png\nTerminal=false\nCategories=batocera.linux;Game;\n').encode(), 0o755)


def remove():
    p = ES/NAME
    if p.exists():
        if not owned(p, LAUNCHER): raise RuntimeError('Unrelated override: '+str(p))
        p.unlink()
    (APPS/'wiiu-gamepad-updater.desktop').unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['options', 'apply', 'remove'])
    parser.add_argument('--gyro', choices=['on','off'])
    parser.add_argument('--wiimote', choices=['on','off'])
    args = parser.parse_args()
    if args.action == 'options': print(json.dumps(read_options())); return
    if args.action == 'remove': remove(); return
    opts = read_options()
    for key in opts:
        val = getattr(args, key)
        if val is not None: opts[key] = val == 'on'
    apply(opts); shortcut()
    print('Options:', json.dumps(opts))
    print('Restart EmulationStation before launching Wii U games.')

if __name__ == '__main__': main()
