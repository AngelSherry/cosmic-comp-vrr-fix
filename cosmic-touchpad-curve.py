#!/usr/bin/python3 -I
"""Preview a COSMIC touchpad acceleration curve. Only --apply changes settings."""

import argparse
import math
import os
import re
import subprocess
import tempfile
from pathlib import Path

POINTS = [
    0.0,
    0.05,
    0.11,
    0.195,
    0.32,
    0.494,
    0.735,
    1.06,
    1.488,
    2.05,
    2.775,
    3.69,
    4.83,
    6.235,
    7.95,
    9.994,
    12.4,
    15.2,
    17.1,
    18.05,
    19.0,
    19.95,
]


def curve_points(curve="aur"):
    if curve == "aur":
        return POINTS
    if curve not in ("balanced", "balanced-low"):
        raise ValueError("Unknown curve: " + curve)
    # Values are output velocities, NOT acceleration multipliers. Smoothstep
    # raises the low-speed floor and spreads acceleration over 2..10.5 units/ms.
    # Two constant-gain tail points keep libinput's linear extrapolation bounded.
    points = []
    for i in range(24):
        v = i * 0.5
        t = max(0.0, min(1.0, (v - 2.0) / 8.5))
        factor = 0.2 + 1.7 * t * t * (3.0 - 2.0 * t)
        if curve == "balanced-low":
            fade = max(0.0, min(1.0, (v - 2.0) / 2.0))
            factor += 0.02 * (1.0 - fade * fade * (3.0 - 2.0 * fade))
        points.append(v * factor)
    return points


def block(gain, curve="aur"):
    if not math.isfinite(gain) or not 0.25 <= gain <= 4:
        raise ValueError("gain must be finite and within 0.25..4")
    pts = ", ".join(str(round(p * gain, 8)) for p in curve_points(curve))
    return (
        "Some((\n        profile: Some(Custom),\n        speed: 0.0,\n        custom_points: Some((\n            step: 0.5,\n            motion: ["
        + pts
        + "],\n        )),\n    ))"
    )


def replace_acceleration(text, gain, curve="aur"):
    # Restrict to conventional COSMIC RON field syntax. Refuse ambiguity rather
    # than guessing or rewriting other keys. The current GUI uses this layout.
    matches = list(re.finditer(r"\bacceleration\s*:", text))
    if len(matches) > 1:
        raise ValueError("Ambiguous acceleration fields; no changes made")
    value = block(gain, curve)
    if not matches:
        start = text.find("(")
        if start < 0 or text[:start].strip():
            raise ValueError("Expected RON struct")
        return (
            text[: start + 1] + "\n    acceleration: " + value + "," + text[start + 1 :]
        )
    start = matches[0].end()
    while start < len(text) and text[start].isspace():
        start += 1
    stack = []
    pairs = {")": "(", "]": "[", "}": "{"}
    for i in range(start, len(text)):
        ch = text[i]
        if ch in '"/':
            raise ValueError(
                "Unexpected string/comment in acceleration; no changes made"
            )
        if ch in "([{":
            stack.append(ch)
        elif ch in ")]}":
            if not stack:
                if ch == ")":
                    return text[:start] + value + text[i:]
                raise ValueError("Malformed acceleration")
            if stack.pop() != pairs[ch]:
                raise ValueError("Mismatched RON brackets")
        elif ch == "," and not stack:
            return text[:start] + value + text[i:]
    raise ValueError("Unterminated acceleration")


def require_running_build():
    # The tool and the custom-accel compositor ship together. Comparing the
    # running inode also works after makepkg strips the binary or users rebuild.
    installed = Path(__file__).resolve().with_name("cosmic-comp")
    result = subprocess.run(
        ["/usr/bin/pgrep", "-u", str(os.getuid()), "-x", "cosmic-comp"],
        capture_output=True,
        check=False,
        text=True,
    )
    pids = result.stdout.split()
    if result.returncode == 0 and len(pids) == 1 and pids[0].isdecimal():
        try:
            if installed.is_file() and installed.samefile(
                Path("/proc") / pids[0] / "exe"
            ):
                return
        except OSError:
            pass
    raise SystemExit(
        "The packaged compositor is not the single running instance. "
        "Log out and back in before applying. No changes made."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply", action="store_true", help="save the curve for the current user"
    )
    parser.add_argument(
        "--gain",
        type=float,
        default=0.8,
        help="speed multiplier: 0.25 to 4 (default: 0.8)",
    )
    parser.add_argument(
        "--curve",
        choices=("aur", "balanced", "balanced-low"),
        default="balanced-low",
        help="original, smoother transition, or a 10%% faster low end (default: balanced-low)",
    )
    args = parser.parse_args()
    if not math.isfinite(args.gain) or not 0.25 <= args.gain <= 4:
        parser.error("--gain must be between 0.25 and 4")
    config = Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config")
    path = config / "cosmic/com.system76.CosmicComp/v1/input_touchpad"
    if path.is_symlink():
        raise SystemExit("Refusing to replace symlinked input_touchpad")
    before = path.read_bytes() if path.exists() else None
    original = before.decode() if before is not None else "(\n    state: Enabled,\n)\n"
    try:
        updated = replace_acceleration(original, args.gain, args.curve)
    except ValueError as exc:
        parser.error(str(exc))
    if not args.apply:
        print(updated, end="")
        return
    if os.getuid() == 0:
        raise SystemExit("Run this command as your desktop user, without sudo.")
    require_running_build()
    if updated == original:
        print("Already configured; no changes.")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".touchpad-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(updated.encode())
        if (
            path.is_symlink()
            or (path.read_bytes() if path.exists() else None) != before
        ):
            raise SystemExit("Configuration changed concurrently; retry.")
        if before is not None:
            # Retain one previous settings file, without accumulating backups.
            backup = path.with_name("input_touchpad.before-custom-accel")
            bak_fd, bak_tmp = tempfile.mkstemp(
                prefix=".touchpad-backup-", dir=path.parent
            )
            try:
                with os.fdopen(bak_fd, "wb") as stream:
                    stream.write(before)
                os.replace(bak_tmp, backup)
            finally:
                Path(bak_tmp).unlink(missing_ok=True)
            print("Backup:", backup)
            os.chmod(tmp, path.stat().st_mode & 0o777)
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)
    print(f"Applied touchpad curve={args.curve}, gain={args.gain}")


if __name__ == "__main__":
    main()
