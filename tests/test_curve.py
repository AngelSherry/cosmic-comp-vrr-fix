import contextlib
import importlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
curve = importlib.import_module("cosmic-touchpad-curve")


class Curve(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.path = self.root / "cosmic/com.system76.CosmicComp/v1/input_touchpad"
        self.enterContext(patch.dict(os.environ, XDG_CONFIG_HOME=d.name))
        self.enterContext(patch.object(curve.os, "getuid", return_value=1000))

    def invoke(self, *args):
        with (
            patch.object(sys, "argv", ["cosmic-touchpad-curve", *args]),
            contextlib.redirect_stdout(io.StringIO()) as output,
            contextlib.redirect_stderr(io.StringIO()),
        ):
            curve.main()
        return output.getvalue()

    def test_preview_without_files(self):
        preview = self.invoke()
        self.assertEqual(
            preview, self.invoke("--gain", "0.8", "--curve", "balanced-low")
        )
        self.assertIn("profile: Some(Custom)", preview)
        self.assertNotEqual(preview, self.invoke("--gain", "0.75"))
        self.assertFalse(list(self.root.iterdir()))

    def test_preserve_other_fields_and_repeat(self):
        self.path.parent.mkdir(parents=True)
        before = "(\n    state: Enabled,\n    acceleration: None,\n    natural_scroll: Some(true),\n)\n"
        self.path.write_text(before)
        expected = self.invoke()
        self.assertIn("natural_scroll: Some(true)", expected)
        with patch.object(curve, "require_running_build"):
            self.invoke("--apply")
            self.assertEqual(expected, self.path.read_text())
            self.assertIn("Already configured", self.invoke("--apply"))
            self.assertEqual(
                self.path.with_name("input_touchpad.before-custom-accel").read_text(),
                before,
            )
            self.invoke("--curve", "aur", "--apply")
            self.assertEqual(self.path.read_text().count("acceleration:"), 1)
            self.assertEqual(len(list(self.path.parent.iterdir())), 2)

    def test_invalid_gain_and_ambiguous_config(self):
        for gain in ("nan", "inf", "0.1", "4.1"):
            with self.assertRaises(SystemExit):
                self.invoke("--gain", gain)
        with self.assertRaises(ValueError):
            curve.replace_acceleration("(acceleration: None, acceleration: None)", 0.8)
        self.path.parent.mkdir(parents=True)
        self.path.symlink_to(self.root / "other")
        with self.assertRaises(SystemExit):
            self.invoke("--apply")
        self.assertFalse((self.root / "other").exists())

    def test_refuse_no_session_or_unrelated_running_binary(self):
        for pids in ("", "1\n2\n", f"{os.getpid()}\n"):
            with (
                patch.object(
                    curve.subprocess,
                    "run",
                    return_value=curve.subprocess.CompletedProcess([], 0, pids),
                ),
                self.assertRaises(SystemExit),
            ):
                self.invoke("--apply")
        self.assertFalse(self.path.exists())
