
import os
import subprocess
import json
import copy
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = Path(__file__).parent

def configure(command, profiles_dir, log):
    cfg = json.loads((BASE / "settings.json").read_text())

    if not cfg.get("enabled", False):
        log("Extra Wiimote desactive")
        return

    dolphinbar = False

    for d in Path("/sys/bus/usb/devices").iterdir():
        try:
            if ((d / "idVendor").read_text().strip() == "057e"
                and (d / "idProduct").read_text().strip() == "0306"):
                dolphinbar = True
                break
        except OSError:
            continue

    if not dolphinbar:
        log("DolphinBar absente : extra inactif")
        return

    sdl = BASE / "lib/libSDL3.so.0"

    ir_name = "libwiimote-ir5.so"

    ir = BASE / "lib" / ir_name

    if not sdl.is_file() or not ir.is_file():
        raise FileNotFoundError("Bibliotheques Wiimote absentes")


    # Sonde dans un processus isole.
    result = subprocess.run(
        ["/usr/bin/python", str(BASE / "auto_probe.py")],
        capture_output=True,
        text=True,
        timeout=15,
        check=True
    )

    detected = json.loads(result.stdout)
    devices = {
        item["index"]: item
        for item in detected["controllers"]
    }

    indices = list(devices)

    for warning in detected["warnings"]:
        log("ATTENTION Wiimote : " + warning)

    log(f"Detection automatique : {len(indices)} Wiimote(s)")

    if not indices:
        return

    previous = str(command.env.get(
        "LD_PRELOAD", os.environ.get("LD_PRELOAD", "")
    ))

    command.update_env(
        LD_PRELOAD=f"{ir} {sdl} {previous}".strip(),
        SDL_JOYSTICK_HIDAPI="0",
        SDL_HIDAPI_ENUMERATE_ONLY_CONTROLLERS="0"
    )

    log("Extra Wiimote : SDL3 et " + ir_name)

    profiles = Path(profiles_dir)
    occupied = set()
    assigned = set()

    for slot in range(8):
        path = profiles / f"controller{slot}.xml"

        if not path.exists():
            continue

        occupied.add(slot)
        root = ET.parse(path).getroot()

        for node in root.findall("controller"):
            if node.findtext("api") != "Wiimote":
                continue

            uuid = node.findtext("uuid", "")

            if not uuid.isdecimal():
                log("Profil Wiimote Batocera existant : attribution ignoree")
                return

            assigned.add(int(uuid))

    template = ET.parse(BASE / "profiles/wiimote.xml").getroot()

    for index in indices:
        if index in assigned:
            continue

        slot = next(
            (i for i in range(1, 8) if i not in occupied),
            None
        )

        if slot is None:
            log("Extra Wiimote : aucun emplacement libre")
            break

        root = copy.deepcopy(template)
        node = root.find("controller")

        node.find("uuid").text = str(index)
        node.find("display_name").text = f"Controller {index + 1}"
        node.find("motion").text = "true"
        node.find("rumble").text = "1"

        device = devices[index]
        root.find("device_type").text = str(
            device["device_type"]
        )

        log(
            f"Wiimote {index + 1} : "
            f"MotionPlus={device['motionplus']}, "
            f"Nunchuk={device['nunchuk']}, "
            f"interface={device['interface']}"
        )

        ET.indent(root, space="  ")

        path = profiles / f"controller{slot}.xml"

        with path.open("xb") as handle:
            ET.ElementTree(root).write(
                handle, encoding="UTF-8",
                xml_declaration=True
            )

        occupied.add(slot)
        assigned.add(index)

        log(f"OK : Wiimote {index + 1} attribuee au joueur {slot + 1}")
