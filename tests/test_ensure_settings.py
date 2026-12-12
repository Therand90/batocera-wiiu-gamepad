import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

spec = importlib.util.spec_from_file_location(
    "ensure_settings", Path(__file__).resolve().parents[1] / "files/bin/ensure_settings.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class SettingsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.conf = Path(self.temp.name) / "batocera.conf"

    def test_existing_explicit_values(self):
        for value in (b"true", b"1", b"false", b"0", b""):
            with self.subTest(value=value):
                original = b"other.key=\xe9\nwiiu.cemu_gamepad=" + value + b"\n"
                self.conf.write_bytes(original)
                setter = Mock()
                self.assertFalse(module.ensure_gamepad(self.conf, setter))
                setter.assert_not_called()
                self.assertEqual(self.conf.read_bytes(), original)

    def test_missing_and_idempotent(self):
        original = b"#wiiu.cemu_gamepad=false\nwiiu[game].cemu_gamepad=0\n"
        self.conf.write_bytes(original)

        def setter(key, value):
            self.conf.write_bytes(self.conf.read_bytes() + f"{key}={value}\n".encode())

        self.assertTrue(module.ensure_gamepad(self.conf, setter))
        self.assertFalse(module.ensure_gamepad(self.conf, setter))
        self.assertEqual(self.conf.read_bytes(), original + b"wiiu.cemu_gamepad=true\n")

    def test_missing_config_fails_without_writing(self):
        setter = Mock()
        with self.assertRaises(FileNotFoundError):
            module.ensure_gamepad(self.conf, setter)
        setter.assert_not_called()

    def test_setter_failure_is_not_reported_as_success(self):
        self.conf.write_bytes(b"other.key=1\n")
        setter = Mock(side_effect=RuntimeError("write failed"))
        with self.assertRaises(RuntimeError):
            module.ensure_gamepad(self.conf, setter)
