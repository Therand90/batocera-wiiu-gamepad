#!/usr/bin/python
"""Stable release lookup, verified download, and persistent component choices."""
import hashlib
import json
import re
import subprocess
import tempfile
import urllib.request
import zipfile
from pathlib import Path
import integration
import ui

ROOT = Path(__file__).resolve().parent
API = 'https://api.github.com/repos/Therand90/batocera-wiiu-gamepad/releases/latest'
MAX = 512 * 1024 * 1024


def fetch(url, limit):
    req = urllib.request.Request(url, headers={'User-Agent':'batocera-wiiu-gamepad-updater', 'Accept':'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read(limit+1)
    if len(data) > limit: raise RuntimeError('Response too large')
    return data


def version(s):
    m = re.fullmatch(r'v?(\d+)\.(\d+)\.(\d+)(-rc\.\d+)?', s.strip())
    if not m: raise ValueError('Unsupported version: '+s)
    return (*map(int,m.groups()[:3]), -1 if m[4] else 0)


def release():
    r = json.loads(fetch(API, 1024*1024))
    tag = r['tag_name']
    if r.get('draft') or r.get('prerelease') or not re.fullmatch(r'v\d+\.\d+\.\d+',tag):
        raise RuntimeError('No supported stable release')
    return r


def checked_assets(r):
    name = 'batocera-wiiu-gamepad-' + r['tag_name'] + '.zip'
    assets = {a['name']:a for a in r['assets']}
    urls = []
    for n in (name, name+'.sha256'):
        a = assets.get(n)
        if not a: raise RuntimeError('Missing release asset: '+n)
        u = a['browser_download_url']
        expected = 'https://github.com/Therand90/batocera-wiiu-gamepad/releases/download/'+r['tag_name']+'/'+n
        if u != expected: raise RuntimeError('Unexpected asset URL')
        urls.append(u)
    return name, *urls


def unpack(path, dst, tag):
    expected = 'batocera-wiiu-gamepad-'+tag
    with zipfile.ZipFile(path) as z:
        total = 0
        for f in z.infolist():
            p = Path(f.filename)
            if (not p.parts or p.parts[0] != expected or p.is_absolute() or '..' in p.parts
                or '\\' in f.filename or ((f.external_attr >> 16) & 0o170000) == 0o120000):
                raise RuntimeError('Unsafe archive entry')
            total += f.file_size
            if total > 2*MAX: raise RuntimeError('Expanded archive too large')
        z.extractall(dst)
    stage = dst/expected
    if not (stage/'install.sh').is_file(): raise RuntimeError('Installer missing')
    if version((stage/'VERSION').read_text()) != version(tag): raise RuntimeError('Version mismatch')
    return stage


def ask(label, default):
    return ui.ask(label, default)


def choices():
    return ui.choices(integration.read_options())


def args(opts): return [v for k,b in opts.items() for v in ('--'+k,'on' if b else 'off')]


def update():
    current = (ROOT/'VERSION').read_text().strip()
    r = release(); tag = r['tag_name']
    print(f'Installée / Installed: {current} | Dernière stable / Latest stable: {tag}')
    if version(tag) <= version(current): print('Déjà à jour / Already up to date.'); return
    if version(tag) < version('0.4.0'): raise RuntimeError('Release predates the new installer')
    name, url, sum_url = checked_assets(r)
    if not ask('Télécharger et installer / Download and install '+tag, False): return
    opts = choices()
    checksum = fetch(sum_url, 4096).decode().split()
    if not checksum or not re.fullmatch(r'[0-9a-fA-F]{64}',checksum[0]): raise RuntimeError('Invalid SHA256')
    with tempfile.TemporaryDirectory(prefix='wiiu-gamepad-update-') as d:
        d = Path(d); archive = d/name
        digest = hashlib.sha256(); size = 0
        req = urllib.request.Request(url, headers={'User-Agent':'batocera-wiiu-gamepad-updater'})
        with urllib.request.urlopen(req,timeout=60) as resp, archive.open('wb') as f:
            while chunk := resp.read(1024*1024):
                size += len(chunk)
                if size > MAX: raise RuntimeError('Archive too large')
                digest.update(chunk); f.write(chunk)
        if digest.hexdigest() != checksum[0].lower(): raise RuntimeError('SHA256 mismatch')
        stage = unpack(archive, d, tag)
        subprocess.run(['bash',str(stage/'install.sh'),*args(opts)],check=True)
    print('Mise à jour terminée / Update complete. Téléchargement temporaire supprimé / Temporary download removed.')
    android_help()


def android_help():
    ui.android_help()


def main():
    while True:
        ui.heading('WiiU GamePad | ' + (ROOT/'VERSION').read_text().strip())
        print('1. Rechercher une mise à jour / Check for stable update')
        print('2. Modifier les options / Change optional features')
        print('3. Désinstaller / Uninstall')
        print('4. Moonlight WiiU - Installation Android / Android setup')
        print('0. Quitter / Exit')
        c=input('Choix / Choice: ').strip()
        try:
            if c=='0': return
            if c=='1': update()
            elif c=='4': android_help()
            elif c=='2':
                opts=choices(); integration.apply(opts); print('Options enregistrées / Saved. Redémarrez EmulationStation / Restart EmulationStation.')
            elif c=='3' and ask('Désinstaller / Uninstall WiiU GamePad?',False):
                p=ROOT/'uninstall.sh'
                if not p.is_file(): raise RuntimeError('Désinstallateur absent / Uninstaller missing')
                subprocess.run(['bash',str(p)],check=True); return
            else:
                print('Choix invalide ou annulé / Invalid or cancelled choice.')
        except Exception as e: print('ERREUR / ERROR:',e)

if __name__=='__main__':
    try: main()
    except (EOFError,KeyboardInterrupt): pass
