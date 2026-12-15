WiiU GamePad v0.4.0 — full release package

Requires Batocera 45 x86_64 with Wayland / LabWC and the Python Cemu launcher.
This package includes the pinned
v0.3.0 core runtime, the validated Sunshine NoCursor AppImage and the signed
Moonlight WiiU Android v0.2.0 APK. No prior runtime is required.

Installation: open F1, enter this extracted folder and execute
Install WiiU GamePad.sh. Alternatively run bash install.sh in this folder.
The installer and updater use a shared fullscreen console with bilingual
French/English descriptions and [y/n] questions (y, o and n accepted).
Restart EmulationStation or Batocera after installation.

The persistent F1 entry is named WiiU GamePad and has an original icon.
Gyroscope support and DolphinBar support are independent optional features.
DolphinBar requires mode 4; power on paired Wii Remotes and attach the desired
extensions before launching Cemu. MotionPlus support in Cemu is incomplete;
advanced IR Responsive smoothing is deferred. IR5 remains enabled.

Install the project-specific APK from android/ on your phone/tablet.
After installing or saving the APK, the extracted folder can be deleted.
Future stable releases and feature choices are accessible from the F1 entry.

Uninstall: close Cemu and Dolphin, then use the F1 menu or bash uninstall.sh.
The existing runtime is moved to a private backup in /userdata/system;
Cemu/Batocera preferences, ROMs, saves and Android data are not removed.
Restart Batocera afterward. For a clean-runtime test of this candidate,
uninstall before installing from this extracted folder.

The optional binaries remain locally available when disabled, allowing
options to be changed offline. No Wiimote libraries are preloaded when disabled.
See README.md and docs/README.fr.md for full instructions.
See build/wiimote/README.md for the SDL3 and IR5 build recipe.
