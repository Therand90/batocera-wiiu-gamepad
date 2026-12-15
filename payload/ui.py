"""Bilingual console UI shared by installer and updater."""
import argparse
import json
import os
import shlex
import shutil
import sys

OPTIONS = {
    'gyro': (
        'Gyroscope automatique / Automatic motion controls',
        'Active les capteurs de mouvement de la manette compatible dans Cemu.',
        'Enables motion sensors on a compatible physical controller in Cemu.'),
    'wiimote': (
        'Extra Wiimote / DolphinBar',
        'Détecte les Wiimotes et leurs accessoires, configure les joueurs, l’IR et les vibrations.',
        'Detects Wii Remotes and accessories, assigns players, enables IR and rumble.')
}


def say(fr, en, out=None):
    print(fr, file=out)
    print(en, file=out)


def heading(title, out=None):
    out = out or sys.stdout
    width = min(78, shutil.get_terminal_size((78, 30)).columns)
    rule = '=' * width
    color = out.isatty() and os.environ.get('TERM') != 'dumb'
    print('\n' + ('\033[1;36m' if color else '') + rule, file=out)
    print(title, file=out)
    print(rule + ('\033[0m' if color else ''), file=out)


def ask(label, default, out=None):
    out = out or sys.stdout
    while True:
        print(f'{label} [y/n] (défaut / default: {"y" if default else "n"}) : ', end='', file=out, flush=True)
        answer = input().strip().lower()
        if not answer:
            return default
        if answer in ('y', 'yes', 'o', 'oui'):
            return True
        if answer in ('n', 'no', 'non'):
            return False
        say('Répondez par y ou n.', 'Please enter y or n.', out)


def choices(old, out=None):
    out = out or sys.stdout
    result = {}
    for key, (title, fr, en) in OPTIONS.items():
        heading(title, out)
        say(fr, en, out)
        print(file=out)
        result[key] = ask('Activer ? / Enable?', old[key], out)
    return result


RELEASE_URL = 'https://github.com/Therand90/batocera-wiiu-gamepad/releases'
PAIRING_URL = 'https://<BATOCERA-IP>:47990'


def android_help_fr(out):
    print('Installez l’APK Moonlight WiiU spécifique au projet sur votre téléphone', file=out)
    print('ou tablette.', file=out)
    print('APK : dossier android/ de la release complète ou page officielle :', file=out)
    print(RELEASE_URL, file=out)
    print('Connectez les deux appareils au même réseau local. Lancez un jeu Wii U.', file=out)
    print('Ouvrez Moonlight WiiU. Pour le premier appairage, utilisez Sunshine :', file=out)
    print(PAIRING_URL, file=out)


def android_help_en(out):
    print('Install the project-specific Moonlight WiiU APK on your phone or tablet.', file=out)
    print('APK: android/ in the full release or the official release page:', file=out)
    print(RELEASE_URL, file=out)
    print('Connect both devices to the same local network. Launch a Wii U game.', file=out)
    print('Open Moonlight WiiU. For first pairing, use Sunshine:', file=out)
    print(PAIRING_URL, file=out)


def android_help(out=None):
    out = out or sys.stdout
    heading('Moonlight WiiU | Android — Français', out)
    android_help_fr(out)
    heading('Moonlight WiiU | Android — English', out)
    android_help_en(out)


def finish(out=None):
    out = out or sys.stdout
    heading('Installation terminée — Français', out)
    print('Redémarrez EmulationStation (ou Batocera) avant de jouer.', file=out)
    print(file=out)
    android_help_fr(out)
    print(file=out)
    print('Après installation de Moonlight WiiU ou sauvegarde de son APK,', file=out)
    print('vous pouvez supprimer le dossier d’installation extrait.', file=out)
    print('Les mises à jour et les options sont dans Applications (F1) > WiiU GamePad.', file=out)
    heading('Installation completed — English', out)
    print('Restart EmulationStation (or Batocera) before playing.', file=out)
    print(file=out)
    android_help_en(out)
    print(file=out)
    print('After installing Moonlight WiiU or saving its APK,', file=out)
    print('you may delete the extracted installation folder.', file=out)
    print('Updates and options are in Applications (F1) > WiiU GamePad.', file=out)


def terminal_command(runner, title):
    for name in ('xterm', 'lxterminal', 'xfce4-terminal'):
        exe = shutil.which(name)
        if not exe:
            continue
        if name == 'xterm':
            return [exe, '-fullscreen', '-geometry', '100x36', '-fa', 'monospace', '-fs', '17',
                    '-bg', '#14212d', '-fg', '#f1f5f9', '-T', title, '-e', *runner]
        if name == 'lxterminal':
            return [exe, '--geometry=100x36', '-e', shlex.join(runner)]
        return [exe, '--fullscreen', '--command='+shlex.join(runner)]
    raise RuntimeError('Aucun terminal compatible / No supported terminal found')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['choose','finish','terminal'])
    parser.add_argument('--defaults')
    parser.add_argument('--runner')
    parser.add_argument('--title', default='WiiU GamePad')
    ns = parser.parse_args()
    if ns.action == 'choose':
        heading('WiiU GamePad | Installation / Mise à jour - Update', sys.stderr)
        say('Choisissez les fonctionnalités facultatives. Entrée conserve le choix proposé.',
            'Choose optional features. Enter keeps the displayed default.', sys.stderr)
        print(json.dumps(choices(json.loads(ns.defaults), sys.stderr)))
    elif ns.action == 'finish':
        finish()
    else:
        cmd = terminal_command(json.loads(ns.runner), ns.title)
        os.execv(cmd[0], cmd)
