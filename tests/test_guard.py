import contextlib
import datetime as dt
import io
import os
import signal
import subprocess
import sys
import tempfile
import unittest
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
g = import_module("steam-overlay-idle-guard")

BASE = int(dt.datetime(2026, 12, 5, 3, 0, 0).timestamp())
P = g.Identity(111, 10, 20 * g.HZ)
H = g.Overlay(g.Identity(222, 111, 52 * g.HZ), P, 333, 444)


def row(t, msg):
    return f"[{dt.datetime.fromtimestamp(BASE + t):%Y-%m-%d %H:%M:%S}] {msg}\n".encode()


def basic():
    return [
        row(25, "Client version: 0"),
        row(45, "AppID 444 adding PID 333 as a tracked process"),
        row(80, "AppID 444 no longer tracking PID 333, exit code -1"),
        row(81, "Remove 444 from running list"),
    ]


def head(p=222, t=333):
    return f"t - GameOverlay process started: pid: {p}\nt - GameOverlay process connecting to: pid: {t}\n".encode()


TAIL = b"t - Shutting down overlay\r\n"


class Evidence(unittest.TestCase):
    def test_exact_current_session(self):
        self.assertEqual(g.ended(basic(), H, BASE), BASE + 81)

    def test_needs_tracking_and_end(self):
        for i in range(4):
            a = basic()
            a.pop(i)
            self.assertIsNone(g.ended(a, H, BASE))

    def test_old_game_pid_same_number(self):
        a = basic()
        a[2] = row(49, "AppID 444 no longer tracking PID 333, exit code 0")
        self.assertIsNone(g.ended(a, H, BASE))

    def test_same_title_relaunch(self):
        self.assertIsNone(
            g.ended(
                basic() + [row(100, "AppID 444 adding PID 4444 as a tracked process")],
                H,
                BASE,
            )
        )

    def test_another_game_active(self):
        a = basic() + [row(100, "AppID 909 adding PID 77 as a tracked process")]
        self.assertIsNone(g.ended(a, H, BASE))
        self.assertEqual(
            g.ended(a + [row(120, "Remove 909 from running list")], H, BASE), BASE + 81
        )

    def test_session_boundary(self):
        self.assertIsNone(g.ended(basic() + [row(800, "Client version: 5")], H, BASE))
        a = basic()
        a[0] = row(1, "Client version: 0")
        self.assertIsNone(g.ended(a, H, BASE))

    def test_log_rotation(self):
        with (
            tempfile.TemporaryDirectory() as d,
            patch.object(g, "LOGDIR", Path(d)),
            patch.object(g, "boot", return_value=BASE),
        ):
            a = basic()
            (Path(d) / g.LOGS[0]).write_bytes(b"".join(a[:2]))
            (Path(d) / g.LOGS[1]).write_bytes(b"".join(a[2:]))
            self.assertEqual(g.game_end(H), BASE + 81)
            (Path(d) / g.LOGS[0]).unlink()
            self.assertIsNone(g.game_end(H))

    def test_own_shutdown(self):
        self.assertTrue(g.shutdown_log(head(), TAIL, H))
        for hd, tl in [
            (head(999, 333), TAIL),
            (head(222, 777), TAIL),
            (head(), b"failure to render"),
        ]:
            self.assertFalse(g.shutdown_log(hd, tl, H))

    def test_arg_sanity(self):
        for bad in [
            [b"-pid", b"0"],
            [b"-pid", b"-2"],
            [b"-pid", b"333", b"-pid", b"1"],
        ]:
            with self.assertRaises(g.Uncertain):
                g.argument(bad, b"-pid")

    def test_eligibility(self):
        for parent, helper, absent, ended, logged, now, want in [
            (P, H, True, BASE + 81, True, BASE + 300, 0),
            (P, H, True, BASE + 81, True, BASE + 90, 81),
            (P, H, False, BASE + 81, True, BASE + 300, None),
            (None, H, True, BASE + 81, True, BASE + 300, None),
            (P, None, True, BASE + 81, True, BASE + 300, None),
            (P, H, True, None, True, BASE + 300, None),
            (P, H, True, BASE + 81, False, BASE + 300, None),
            (P, H, True, BASE + 81, True, BASE + 80, None),
        ]:
            with (
                patch.object(g, "steam", return_value=parent),
                patch.object(g, "overlay", return_value=helper),
                patch.object(g, "target_absent", return_value=absent),
                patch.object(g, "game_end", return_value=ended),
                patch.object(g, "logged_shutdown", return_value=logged),
                patch.object(g.time, "time", return_value=now),
            ):
                self.assertEqual(g.eligible_in(H), want)


class Pidfd(unittest.TestCase):
    @contextlib.contextmanager
    def child(self, ignore=False):
        p = subprocess.Popen(
            [
                sys.executable,
                "-c",
                (
                    "import signal;signal.signal(signal.SIGTERM,signal.SIG_IGN);"
                    if ignore
                    else ""
                )
                + 'import time;print("ready",flush=True);time.sleep(30)',
            ],
            stdout=subprocess.PIPE,
        )
        try:
            self.assertEqual(p.stdout.readline().strip(), b"ready")
            yield p, g.Overlay(g.Identity(p.pid, os.getpid(), 999), P, 333, 444)
        finally:
            if p.poll() is None:
                p.kill()
            p.wait()
            p.stdout.close()

    def test_normal_exit(self):
        with (
            self.child() as (p, h),
            patch.object(g, "eligible_in", return_value=0),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            g.clean(h)
            self.assertEqual(p.wait(1), -signal.SIGTERM)

    def test_stuck_exit(self):
        with (
            self.child(True) as (p, h),
            patch.object(g, "eligible_in", return_value=0),
            patch.object(g, "no_writable_outputs", return_value=True),
            patch.object(g, "TERM_WAIT", 0),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            g.clean(h)
            self.assertEqual(p.wait(1), -signal.SIGKILL)

    def test_new_game_or_writable_output_blocks_escalation(self):
        for after, safe in [(None, True), (0, False)]:
            with (
                self.child(True) as (p, h),
                patch.object(g, "eligible_in", side_effect=[0, after]),
                patch.object(g, "no_writable_outputs", return_value=safe),
                patch.object(g, "TERM_WAIT", 0),
            ):
                g.clean(h)
                self.assertIsNone(p.poll())

    def test_check_only(self):
        with (
            self.child() as (p, h),
            patch.object(g, "eligible_in", return_value=0),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            g.clean(h, False)
            self.assertIsNone(p.poll())


class Events(unittest.TestCase):
    def test_real_inotify_rotation(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / "logs").mkdir()
            pipe = subprocess.Popen(
                [
                    sys.executable,
                    "-B",
                    "-c",
                    'import sys,importlib;guard=importlib.import_module("steam-overlay-idle-guard");from pathlib import Path;guard.GRACE=0;guard.ROOT=Path(sys.argv[1]);guard.LOGDIR=guard.ROOT/"logs";guard.scan=lambda apply: print("scan",flush=True);guard.watch()',
                    str(d),
                ],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                text=True,
            )
            try:
                import select

                def scan(sec):
                    if select.select([pipe.stdout], [], [], sec)[0]:
                        return pipe.stdout.readline().strip() == "scan"
                    return False

                self.assertTrue(scan(3))
                (d / "logs" / "unrelated.txt").write_text("x")
                self.assertFalse(scan(2.5))
                old = d / "logs" / "gameprocess_log.txt"
                (d / "logs" / "new").write_text("fixture")
                (d / "logs" / "new").replace(old)
                self.assertTrue(scan(4))
            finally:
                pipe.terminate()
                pipe.wait(4)
                pipe.stdout.close()


if __name__ == "__main__":
    unittest.main()
