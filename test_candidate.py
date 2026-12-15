import sys, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).parent/'payload'))
import integration as i
import updater as u

class CandidateTests(unittest.TestCase):
 def test_versions(self):
  self.assertLess(u.version('0.4.0-rc.1'),u.version('v0.4.0'))
  self.assertLess(u.version('v0.4.0'),u.version('v0.10.0'))
 def test_release_assets(self):
  tag='v0.4.0'; name='batocera-wiiu-gamepad-'+tag+'.zip'; base='https://github.com/Therand90/batocera-wiiu-gamepad/releases/download/'+tag+'/'
  self.assertEqual(u.checked_assets({'tag_name':tag,'assets':[{'name':n,'browser_download_url':base+n} for n in (name,name+'.sha256')]})[0],name)
  with self.assertRaises(RuntimeError):u.checked_assets({'tag_name':tag,'assets':[]})
 def test_zip(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); z=p/'a.zip'; tag='v0.4.0'; prefix='batocera-wiiu-gamepad-'+tag
   with zipfile.ZipFile(z,'w') as f:f.writestr(prefix+'/install.sh','echo ok');f.writestr(prefix+'/VERSION','0.4.0')
   self.assertEqual(u.unpack(z,p/'out',tag).name,prefix)
   with zipfile.ZipFile(z,'w') as f:f.writestr(prefix+'/../../evil','bad')
   with self.assertRaises(RuntimeError):u.unpack(z,p/'out2',tag)
 def test_override(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); stock=p/'stock'; stock.write_text('<systemList><system><name>wiiu</name><command>batocera-launch %ROM%</command></system><system><name>other</name></system></systemList>')
   launcher=p/'launcher.py'; out=p/'override'; out.write_bytes(i.generate(stock,launcher));self.assertTrue(i.owned(out,launcher));self.assertEqual(len(ET.parse(out).getroot()),1)
 def test_disabled(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); es=p/'es';es.mkdir();active=p/'active';active.mkdir()
   with patch.multiple(i,ACTIVE=active,ES=es,LAUNCHER=active/'launcher',LEGACY_LAUNCHER=active/'old'),patch('integration.subprocess.run') as r:
    r.return_value.returncode=1;i.apply({'gyro':False,'wiimote':False});self.assertEqual(i.read_options(),{'gyro':False,'wiimote':False});self.assertFalse((es/i.NAME).exists())
 def test_shortcut(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); active=p/'active'; apps=p/'apps'
   with patch.multiple(i,ACTIVE=active,APPS=apps):
    i.shortcut()
    desktop=(apps/'wiiu-gamepad-updater.desktop').read_text()
    self.assertIn('Name=WiiU GamePad\n',desktop)
    self.assertIn(f'Icon={active}/wiiu-gamepad.png\n',desktop)
 def test_icon(self):
  p=Path(__file__).parent/'payload'
  self.assertEqual((p/'wiiu-gamepad.png').read_bytes()[:8],b'\x89PNG\r\n\x1a\n')
  ET.parse(p/'wiiu-gamepad.svg')
 def test_local_launcher(self):
  import runpy,shlex
  p=Path(__file__).parent
  namespace=runpy.run_path(str(p/'install-local.py'))
  with patch('shutil.which',side_effect=lambda n:'/usr/bin/xterm' if n=='xterm' else None):
   cmd=namespace['command']()
   self.assertIn('-fullscreen',cmd)
   self.assertIn('-fs',cmd)
   self.assertEqual(cmd[-2:],['/bin/bash',str(p/'install-local-terminal.sh')])
  with patch('shutil.which',side_effect=lambda n:'/usr/bin/lxterminal' if n=='lxterminal' else None):
   cmd=namespace['command']()
   self.assertEqual(shlex.split(cmd[-1]),['/bin/bash',str(p/'install-local-terminal.sh')])
  import os, subprocess
  entry=p/'Install WiiU GamePad.sh'
  self.assertTrue(os.access(entry,os.X_OK))
  subprocess.run(['bash','-n',str(entry)],check=True)
  self.assertIn('install-local.py',entry.read_text())
 def test_install_reminder(self):
  s=(Path(__file__).parent/'payload/ui.py').read_text()
  self.assertIn('delete the extracted installation folder',s)
  self.assertIn('Moonlight WiiU',s)

 def test_android_help(self):
  import contextlib,io
  out=io.StringIO()
  with contextlib.redirect_stdout(out):u.android_help()
  self.assertIn('Moonlight WiiU',out.getvalue())
  self.assertIn('https://github.com/Therand90/batocera-wiiu-gamepad/releases',out.getvalue())
 def test_bilingual_choices(self):
  import ui,io
  with patch('builtins.input',side_effect=['bad','o','n']):
   out=io.StringIO(); result=ui.choices({'gyro':False,'wiimote':True},out)
  self.assertEqual(result,{'gyro':True,'wiimote':False})
  self.assertIn('Gyroscope automatique',out.getvalue())
  self.assertIn('Automatic motion controls',out.getvalue())
  self.assertIn('Please enter y or n',out.getvalue())
 def test_default_choices(self):
  import ui,io
  with patch('builtins.input',side_effect=['','']):
   self.assertEqual(ui.choices({'gyro':False,'wiimote':True},io.StringIO()),{'gyro':False,'wiimote':True})
 def test_prompt_format(self):
  import ui,io
  with patch('builtins.input',side_effect=['y','n']):
   out=io.StringIO(); self.assertEqual(ui.choices({'gyro':False,'wiimote':True},out),{'gyro':True,'wiimote':False})
  self.assertEqual(out.getvalue().count('[y/n]'),2)
  self.assertIn('default: y',out.getvalue());self.assertIn('default: n',out.getvalue())
  self.assertNotIn('[Y/O/n]',out.getvalue())
 def test_finish_language_blocks(self):
  import ui,io
  out=io.StringIO();ui.finish(out);s=out.getvalue()
  fr,en=s.split('Installation completed — English',1)
  self.assertIn('spécifique au projet',fr)
  self.assertIn('supprimer le dossier',fr)
  self.assertNotIn('notre APK',s)
  self.assertNotIn('Install the project-specific',fr)
  self.assertIn('Install the project-specific',en)
  self.assertIn('delete the extracted installation folder',en)
  self.assertNotIn('Redémarrez',en)
 def test_final_version(self):
  p=Path(__file__).parent
  self.assertEqual((p/'VERSION').read_text().strip(),'0.4.0')
  self.assertIn('"$ROOT/VERSION" "$ACTIVE/VERSION"',(p/'install-options.sh').read_text())
 def test_sunshine_permissions(self):
  s=(Path(__file__).parent/'install.sh').read_text()
  self.assertLess(s.index('chmod +x "$ROOT/files/sunshine/Sunshine-NoCursor.AppImage"'),s.index('bash "$ROOT/base-install.sh"'))
if __name__=='__main__':unittest.main()
