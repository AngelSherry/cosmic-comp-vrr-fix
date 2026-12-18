"""Reap only a Steam overlay which has itself logged shutdown for a proven-ended game."""

import argparse
import datetime as dt
import math
import os
import re
import select
import signal
import stat
import time
from dataclasses import dataclass
from pathlib import Path

HOME = Path.home()
ROOT = (HOME / ".steam/root").resolve()
PIDFILE = HOME / ".steam/steam.pid"
LOGDIR = ROOT / "logs"
LOGS = ("gameprocess_log.previous.txt", "gameprocess_log.txt")
GRACE = 90
TERM_WAIT = 12
MAX_LOG = 8 * 1024 * 1024
UID, HZ = os.getuid(), os.sysconf("SC_CLK_TCK")
HLOG = re.compile(r"/tmp/gameoverlay_ui(?:\.previous)?\.txt(?: \(deleted\))?\Z")
EVENT = re.compile(
    rb"^\[([0-9-]{10} [0-9:]{8})\] (?:Client version: (\d+)|AppID (-?\d+) (adding PID|no longer tracking PID) (\d+)\b|Remove (-?\d+) from running list\b)"
)


class Uncertain(Exception):
    pass


@dataclass(frozen=True)
class Identity:
    pid: int
    ppid: int
    ticks: int


@dataclass(frozen=True)
class Overlay:
    ident: Identity
    steam: Identity
    gamepid: int
    app: int


def identity(pid, program):
    if pid <= 1:
        raise Uncertain()
    p = Path("/proc") / str(pid)
    exe = os.readlink(p / "exe")
    if p.stat().st_uid != UID or exe not in {
        str(ROOT / a / program) for a in ("ubuntu12_32", "ubuntu12_64")
    }:
        raise Uncertain()
    fields = (p / "stat").read_bytes().rsplit(b") ", 1)[1].split()
    if fields[0] in (b"Z", b"X"):
        raise Uncertain()
    return Identity(pid, int(fields[1]), int(fields[19]))


def steam():
    return identity(int(PIDFILE.read_text().strip()), "steam")


def argument(args, key):
    if args.count(key) != 1:
        raise Uncertain()
    val = args[args.index(key) + 1]
    if not re.fullmatch(rb"[1-9][0-9]{0,19}", val):
        raise Uncertain()
    return int(val)


def overlay(pid, parent):
    h = identity(pid, "gameoverlayui")
    if h.ppid != parent.pid:
        raise Uncertain()
    args = (Path("/proc") / str(pid) / "cmdline").read_bytes().split(b"\0")
    if argument(args, b"-steampid") != parent.pid:
        raise Uncertain()
    game = argument(args, b"-pid")
    if game <= 1 or game in (pid, parent.pid):
        raise Uncertain()
    return Overlay(h, parent, game, argument(args, b"-gameid"))


def target_absent(pid):
    try:
        os.stat(f"/proc/{pid}")
    except FileNotFoundError:
        return True
    return False  # Also leave zombies and reused game PIDs alone.


def candidates(parent):
    # Direct children only; fork may have been made from any Steam thread.
    children = set()
    for f in (Path("/proc") / str(parent.pid) / "task").glob("*/children"):
        try:
            children.update(map(int, f.read_bytes().split()))
        except (OSError, ValueError):
            pass
    for pid in sorted(children):
        try:
            h = overlay(pid, parent)
            if target_absent(h.gamepid):
                yield h
        except (OSError, ValueError, IndexError, Uncertain):
            pass


def boot():
    for line in Path("/proc/stat").read_bytes().splitlines():
        if line.startswith(b"btime "):
            return int(line.split()[1])
    raise Uncertain()


def stamp(s):
    return dt.datetime.fromisoformat(s.decode("ascii")).timestamp()


def ended(lines, h, boot_wall):
    """Require a complete current Steam session, tracked target and final removal, with no games active."""
    parent_time = boot_wall + h.steam.ticks / HZ
    helper_time = boot_wall + h.ident.ticks / HZ
    low = (
        dt.datetime.fromtimestamp(parent_time - 2)
        .strftime("%Y-%m-%d %H:%M:%S")
        .encode()
    )
    session = False
    active = set()
    added = dropped = removed = None
    for line in lines:
        if len(line) < 22 or line[:1] != b"[" or line[1:20] < low:
            continue
        m = EVENT.match(line[:150])
        if not m:
            continue
        tm, marker, app, kind, pid, rm = m.groups()
        if marker is not None:
            t = stamp(tm)
            session = parent_time - 2 <= t <= min(helper_time + 2, parent_time + 600)
            active.clear()
            added = dropped = removed = None
        elif session and app is not None:
            a = int(app)
            active.add(a)
            if a != h.app:
                continue
            removed = None
            if int(pid) == h.gamepid:
                if kind == b"adding PID":
                    added = stamp(tm)
                    dropped = None
                elif added is not None:
                    dropped = stamp(tm)
        elif session:
            a = int(rm)
            active.discard(a)
            if a == h.app and added is not None and dropped is not None:
                removed = stamp(tm)
    if (
        not session
        or active
        or None in (added, dropped, removed)
        or not (
            parent_time - 2 <= added <= helper_time + 2
            and added <= dropped <= removed
            and dropped >= helper_time - 2
        )
    ):
        return None
    return removed


def logstat(p):
    try:
        s = p.stat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(s.st_mode) or s.st_size > MAX_LOG:
        raise Uncertain()
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)


def game_end(h):
    paths = [LOGDIR / k for k in LOGS]
    before = [logstat(x) for x in paths]
    if before[-1] is None:
        raise Uncertain()

    def lines():
        for p, sig in zip(paths, before):
            if sig:
                with p.open("rb") as f:
                    yield from f

    when = ended(lines(), h, boot())
    if before != [logstat(x) for x in paths]:
        raise Uncertain()
    return when


def shutdown_log(head, tail, h):
    own = re.search(
        rb" - GameOverlay process started: pid: (\d+)\r?$", head, re.MULTILINE
    )
    target = re.search(
        rb" - GameOverlay process connecting to: pid: (\d+)\r?$", head, re.MULTILINE
    )
    return (
        own is not None
        and int(own[1]) == h.ident.pid
        and target is not None
        and int(target[1]) == h.gamepid
        and re.search(rb" - Shutting down overlay\r?$", tail, re.MULTILINE) is not None
    )


def logged_shutdown(h):
    # Reopens only this process's own known, regular overlay log (also works after log rotation).
    for f in (Path("/proc") / str(h.ident.pid) / "fd").iterdir():
        try:
            if not HLOG.fullmatch(os.readlink(f)):
                continue
            if not stat.S_ISREG(f.stat().st_mode):
                continue
            with f.open("rb") as stream:
                head = stream.read(700)
                size = os.fstat(stream.fileno()).st_size
                stream.seek(max(0, size - 8192))
                if shutdown_log(head, stream.read(8192), h):
                    return True
        except (FileNotFoundError, ProcessLookupError):
            pass
    return False


def no_writable_outputs(h):
    p = Path("/proc") / str(h.ident.pid)
    for f in (p / "fd").iterdir():
        if not stat.S_ISREG(f.stat().st_mode):
            continue
        text = (p / "fdinfo" / f.name).read_text()
        m = re.search(r"^flags:\s*([0-7]+)$", text, re.MULTILINE)
        if not m:
            return False
        if int(m[1], 8) & os.O_ACCMODE:
            name = os.readlink(f)
            if not (
                HLOG.fullmatch(name)
                or name.startswith(("/memfd:", "memfd:", "/dev/shm/"))
            ):
                return False
    return True


def eligible_in(h):
    try:
        if (
            steam() != h.steam
            or overlay(h.ident.pid, h.steam) != h
            or not target_absent(h.gamepid)
        ):
            return None
        when = game_end(h)
        if when is None or not logged_shutdown(h):
            return None
        age = time.time() - when
        return None if age < 0 else max(0, math.ceil(GRACE - age))
    except (OSError, ValueError, IndexError, Uncertain):
        return None


def exited(fd, ms):
    poll = select.poll()
    poll.register(fd, select.POLLIN)
    return bool(poll.poll(ms))


def clean(h, apply=True):
    """Pin the exact helper with a pidfd, then recheck all evidence before each signal."""
    try:
        fd = os.pidfd_open(h.ident.pid)
    except OSError:
        return
    try:
        wait = eligible_in(h)
        if wait is None or wait > 0:
            return wait
        tag = f"overlay={h.ident.pid} target={h.gamepid} app={h.app}"
        if not apply:
            print("would clean " + tag, flush=True)
            return
        signal.pidfd_send_signal(fd, signal.SIGTERM)
        if exited(fd, TERM_WAIT * 1000):
            print("stopped old overlay (TERM) " + tag, flush=True)
            return
        if eligible_in(h) != 0 or not no_writable_outputs(h):
            return
        signal.pidfd_send_signal(fd, signal.SIGKILL)
        if exited(fd, 2000):
            print("stopped old overlay (TERM timed out; KILL) " + tag, flush=True)
        else:
            print("old overlay did not exit " + tag, flush=True)
    except (OSError, ValueError, IndexError, Uncertain):
        pass
    finally:
        os.close(fd)


def scan(apply):
    try:
        s = steam()
    except (OSError, ValueError, IndexError, Uncertain):
        return None
    waits = []
    for h in candidates(s):
        remaining = clean(h, apply)
        if remaining is not None and remaining > 0:
            waits.append(remaining)
    return min(waits) if waits else None


def watch():
    from gi.repository import Gio, GLib

    loop = GLib.MainLoop()
    dirs = {}
    timer = 0

    def arm(sec):
        nonlocal timer
        if timer:
            GLib.source_remove(timer)
        timer = GLib.timeout_add_seconds(max(1, int(sec)), check)

    def check():
        nonlocal timer
        timer = 0
        wait = scan(True)
        if wait:
            arm(wait + 1)
        return False

    def changes(mon, src, dst, kind):
        names = {t.get_basename() for t in (src, dst) if t is not None}
        if mon is dirs.get("root") and "logs" in names:
            bindlogs()
        elif (
            mon is dirs.get("logs")
            and not names.intersection(LOGS)
            or mon is dirs.get("root")
        ):
            return
        # Trace-free when Steam is quiet. A burst of game events arms only one delayed check.
        arm(GRACE + 2)

    def bindlogs():
        old = dirs.pop("logs", None)
        if old:
            old.cancel()
        mon = Gio.File.new_for_path(str(LOGDIR)).monitor_directory(
            Gio.FileMonitorFlags.WATCH_MOVES, None
        )
        dirs["logs"] = mon
        mon.connect("changed", changes)

    mon = Gio.File.new_for_path(str(ROOT)).monitor_directory(
        Gio.FileMonitorFlags.WATCH_MOVES, None
    )
    dirs["root"] = mon
    mon.connect("changed", changes)
    bindlogs()
    check()
    loop.run()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("check", "once", "watch"))
    mode = parser.parse_args().mode
    if mode == "watch":
        watch()
    else:
        scan(mode == "once")
