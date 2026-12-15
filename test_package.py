import importlib.util, io, shutil, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('package_release',ROOT/'tools/package-release.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
class PackageTests(unittest.TestCase):
    def test_package(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);root=d/'src';root.mkdir();vendor=d/'vendor';vendor.mkdir()
            for name in b.FILES: (root/name).write_text('0.4.0\n' if name=='VERSION' else 'fixture')
            lib=root/'payload/extras/wiimote/lib';lib.mkdir(parents=True)
            libs={'libSDL3.so.0':b'sdl','libwiimote-ir5.so':b'ir5'}
            for name,data in libs.items(): (vendor/name).write_bytes(data)
            (lib/'SHA256SUMS').write_text(''.join(f'{b.sha(data)}  {name}\n' for name,data in libs.items()))
            old=io.BytesIO()
            with zipfile.ZipFile(old,'w') as z:
                z.writestr('old/files/sunshine/Sunshine-NoCursor.AppImage',b'sun');z.writestr('old/android/Moonlight-WiiU-GamePad.apk',b'apk')
            with patch.multiple(b,OLD_SHA=b.sha(old.getvalue()),SUN_SHA=b.sha(b'sun'),APK_SHA=b.sha(b'apk')):
                archive,checksum=b.package(root,vendor,d/'dist',old.getvalue())
                self.assertEqual(checksum.read_text().split()[0],b.sha(archive.read_bytes()))
                with zipfile.ZipFile(archive) as z:
                    prefix='batocera-wiiu-gamepad-v0.4.0/'
                    self.assertIsNone(z.testzip());self.assertEqual(z.read(prefix+'android/Moonlight-WiiU-GamePad.apk'),b'apk')
                    self.assertTrue(z.getinfo(prefix+'Install WiiU GamePad.sh').external_attr>>16 & 0o111)
                    self.assertTrue(z.getinfo(prefix+'files/sunshine/Sunshine-NoCursor.AppImage').external_attr>>16 & 0o111)
                (vendor/'libSDL3.so.0').write_bytes(b'wrong')
                with self.assertRaisesRegex(ValueError,'SHA256 mismatch'):b.package(root,vendor,d/'bad',old.getvalue())
    def test_bad_previous_zip(self):
        with self.assertRaisesRegex(ValueError,'SHA256 mismatch'):b.checked(b'bad',b.OLD_SHA,'old ZIP')
if __name__=='__main__':unittest.main()
