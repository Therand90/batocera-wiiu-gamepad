#!/usr/bin/python

import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).parent
LOG = BASE.parent / "logs/motion.log"
LOG.parent.mkdir(parents=True, exist_ok=True)

import json

def options():
    return json.loads((BASE.parent / "options.json").read_text())

def log(message):
    with LOG.open("a") as f:
        f.write(f"{datetime.now()} | {message}\n")

try:
    from batocera_launch.emulators.cemu import Cemu
    from batocera_launch.cli.main import main

    original = Cemu.before_run

    async def motion_before_run(self, command):
        await original(self, command)


        # Optional Wiimote extra
        try:
            import runpy
            extra = BASE.parent / "extras/wiimote/configure.py"

            if options().get("wiimote", False) and extra.is_file():
                runpy.run_path(str(extra))["configure"](
                    command, self.controller_profiles_dir, log
                )
        except Exception as exc:
            log(f"ERREUR extra Wiimote : {exc}")



        try:
            if not options().get("gyro", False):
                return
            profile = self.controller_profiles_dir / "controller0.xml"
            tree = ET.parse(profile)
            root = tree.getroot()

            if root.findtext("type") != "Wii U GamePad":
                log("GamePad absent : aucune modification")
                return

            changed = False


            import json
            import subprocess

            pads = json.loads(subprocess.check_output(
                ["/usr/bin/python",
                 str(BASE / "sdl_motion_probe.py")],
                text=True,
                timeout=10
            ))

            capable = {
                pad["uuid"]
                for pad in pads
                if pad["motion_supported"]
            }

            log("Manettes avec motion : " + str(capable))

            for controller in root.findall("controller"):
                api = controller.findtext("api", "")
                uuid = controller.findtext("uuid", "")

                if api != "SDLController":
                    continue

                if uuid not in capable:
                    continue

                motion = controller.find("motion")
                if motion is None:
                    motion = ET.SubElement(controller, "motion")

                motion.text = "true"
                changed = True

            if changed:
                tmp = profile.with_suffix(".motion.tmp")
                ET.indent(tree, space="  ")
                tree.write(tmp, encoding="UTF-8",
                           xml_declaration=True)
                tmp.chmod(profile.stat().st_mode & 0o777)
                os.replace(tmp, profile)
                log("OK : gyroscope SDL active automatiquement avant Cemu")
            else:
                log("Manette non validée : profil conservé")

        except Exception as exc:
            log(f"ERREUR : {exc}")

    Cemu.before_run = motion_before_run

except Exception as exc:
    log(f"Module incompatible : {exc}")
    os.execv("/usr/bin/batocera-launch",
             ["batocera-launch", *sys.argv[1:]])

sys.exit(main())
