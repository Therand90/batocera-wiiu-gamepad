#!/usr/bin/env python3
"""Package the tested v0.4.0 runtime and checksum-pinned binary assets."""
import argparse
import hashlib
import io
from pathlib import Path, PurePosixPath
import shutil
import stat
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OLD_URL = 'https://github.com/Therand90/batocera-wiiu-gamepad/releases/download/v0.2.0/batocera-wiiu-gamepad-v0.2.0.zip'
OLD_SHA = 'd9ccb39c22bbe098b5275257b65f95573b4dcd7f8ccccc563236bafee0235afb'
SUN_SHA = '4d0d08677277526274bb023cd5a93562cb340e74935261bdb54d63a539662b94'
APK_SHA = 'cd7bb0ea1adc6f1e73ee3923c71d2cdc34a86b49feca4bb4c55819776dbaf447'
FILES = ('VERSION', 'LICENSE', 'README.md', 'README.txt', 'RELEASE_NOTES.md',
         'install.sh', 'base-install.sh', 'install-options.sh', 'uninstall.sh',
         'Install WiiU GamePad.sh', 'install-local.py', 'install-local-terminal.sh')
DIRS = ('files', 'payload', 'docs', 'build', 'media')

def sha(data): return hashlib.sha256(data).hexdigest()

def checked(data, expected, label):
    if sha(data) != expected: raise ValueError('SHA256 mismatch: '+label)
    return data

def fetch():
    req = urllib.request.Request(OLD_URL, headers={'User-Agent':'WiiU-GamePad-package'})
    with urllib.request.urlopen(req, timeout=60) as response:
        data = response.read(100*1024*1024+1)
    if len(data)>100*1024*1024: raise ValueError('Download too large')
    return data

def member(z, names):
    matches = [i for i in z.infolist() if PurePosixPath(i.filename).name in names and not i.is_dir()]
    if len(matches)!=1: raise ValueError('Missing or ambiguous binary: '+str(names))
    i=matches[0]
    if i.file_size>128*1024*1024 or stat.S_ISLNK(i.external_attr>>16): raise ValueError('Unsafe binary')
    return z.read(i)

def write(path, data, mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(data);path.chmod(mode)

def package(root, vendor, output, old):
    version=(root/'VERSION').read_text().strip()
    if version != '0.4.0': raise ValueError('Expected v0.4.0 source tree')
    name='batocera-wiiu-gamepad-v'+version
    output.mkdir(parents=True,exist_ok=True)
    final=output/(name+'.zip'); checksum=output/(name+'.zip.sha256')
    if final.exists() or checksum.exists(): raise ValueError('Output already exists')
    checked(old,OLD_SHA,'v0.2.0 ZIP')
    with tempfile.TemporaryDirectory(prefix='wiiu-release-',dir=output) as temp:
        temp=Path(temp);stage=temp/name;stage.mkdir()
        for path in FILES: shutil.copy2(root/path,stage/path)
        for path in DIRS:
            if (root/path).is_dir():
                shutil.copytree(root/path,stage/path,ignore=shutil.ignore_patterns('__pycache__','*.pyc','*.AppImage','*.apk','*.so','*.so.*','*.jks','*.keystore','*.pem','*.p12','*.pfx','sunshine_state.json','apps.json','*.rpl'))
        with zipfile.ZipFile(io.BytesIO(old)) as z:
            sun=checked(member(z,{'Sunshine-NoCursor.AppImage'}),SUN_SHA,'Sunshine')
            apk=checked(member(z,{'Moonlight-WiiU-GamePad.apk','Moonlight-WiiU-GamePad-v0.2.0.apk'}),APK_SHA,'Moonlight')
        write(stage/'files/sunshine/Sunshine-NoCursor.AppImage',sun,0o755)
        write(stage/'android/Moonlight-WiiU-GamePad.apk',apk)
        lib=stage/'payload/extras/wiimote/lib'
        hashes={line.split()[1]:line.split()[0] for line in (lib/'SHA256SUMS').read_text().splitlines() if line.strip()}
        if set(hashes)!={'libSDL3.so.0','libwiimote-ir5.so'}: raise ValueError('Unexpected Wiimote manifest')
        for filename,digest in hashes.items(): write(lib/filename,checked((vendor/filename).read_bytes(),digest,filename))
        for p in stage.rglob('*'):
            if p.is_symlink(): raise ValueError('Unexpected symlink: '+str(p))
            if p.is_file() and (p.suffix in ('.sh','.py') or p.parent.name=='service'): p.chmod(0o755)
        manifest=''.join(f'{sha(p.read_bytes())}  {p.relative_to(stage).as_posix()}\n' for p in sorted(stage.rglob('*')) if p.is_file())
        write(stage/'SHA256SUMS.txt',manifest.encode())
        archive=temp/(name+'.zip')
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
            for p in sorted(stage.rglob('*')):
                if p.is_file(): z.write(p,name+'/'+p.relative_to(stage).as_posix())
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None: raise ValueError('ZIP CRC error')
            for line in manifest.splitlines():
                digest,path=line.split('  ',1);checked(z.read(name+'/'+path),digest,path)
        digest=sha(archive.read_bytes());shutil.move(archive,final)
        write(checksum,f'{digest}  {final.name}\n'.encode())
    return final,checksum

def main():
    p=argparse.ArgumentParser();p.add_argument('--vendor',type=Path,default=ROOT/'vendor/wiimote');p.add_argument('--output',type=Path,default=ROOT/'dist');p.add_argument('--previous-zip',type=Path)
    a=p.parse_args();old=a.previous_zip.read_bytes() if a.previous_zip else fetch()
    for path in package(ROOT,a.vendor,a.output,old): print(path)
if __name__=='__main__': main()
