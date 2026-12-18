#!/usr/bin/env python3
"""Copy cosmic-comp's locked Smithay checkout, patch it, and use it locally."""

from __future__ import annotations

import json
import pathlib
import re
import shutil
import subprocess
import sys


def fail(message: str) -> None:
    print(f"Smithay popup overlay error: {message}", file=sys.stderr)
    raise SystemExit(1)


def run(command: list[str], cwd: pathlib.Path, *, capture: bool = False) -> str:
    result = subprocess.run(
        command,
        cwd=cwd,
        check=True,
        text=True,
        stdout=subprocess.PIPE if capture else None,
    )
    return result.stdout if capture else ""


def main() -> None:
    if len(sys.argv) not in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16):
        fail(f"usage: {sys.argv[0]} COSMIC_SOURCE SMITHAY_PATCH [TRANSFER_PATCH [DAMAGE_PATCH [BACKDROP_PATCH [LIFETIME_PATCH [READ_BUFFER_PATCH [OCCLUSION_PATCH [SHADOW_COPY_PATCH [SHADOW_READ_PATCH [SHADOW_FANOUT_PATCH [MEMORY_LAYOUT_PATCH [FRAME_COPY_DAMAGE_PATCH]]]]]]]]]]]")

    cosmic_source = pathlib.Path(sys.argv[1]).resolve()
    patch_path = pathlib.Path(sys.argv[2]).resolve()
    cargo_toml = cosmic_source / "Cargo.toml"
    local_smithay = cosmic_source.parent / "smithay-local"

    if not cargo_toml.is_file() or not patch_path.is_file():
        fail("cosmic-comp Cargo.toml or the Smithay patch is missing")
    # Keep popup changes isolated; a reviewed transfer overlay is opt-in below.
    patch_text = patch_path.read_text()
    changed_paths = re.findall(r"^\+\+\+ b/(.+)$", patch_text, re.MULTILINE)
    if changed_paths != ["src/wayland/shell/xdg/mod.rs"]:
        fail("only the xdg popup lifecycle patch is permitted")
    transfer_patch = pathlib.Path(sys.argv[3]).resolve() if len(sys.argv) >= 4 else None
    if transfer_patch is not None:
        if transfer_patch.name != "smithay-transfer-buffer-lifetime.patch":
            fail("unrecognized transfer overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", transfer_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/renderer/multigpu/mod.rs"]:
            fail("transfer overlay may only change multigpu buffer lifetime")
    damage_patch = pathlib.Path(sys.argv[4]).resolve() if len(sys.argv) >= 5 else None
    if damage_patch is not None:
        if damage_patch.name != "smithay-native-draw-damage.patch":
            fail("unrecognized native-draw overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", damage_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/renderer/multigpu/mod.rs"]:
            fail("native-draw overlay may only extend multigpu damage bookkeeping")
    backdrop_patch = pathlib.Path(sys.argv[5]).resolve() if len(sys.argv) >= 6 else None
    if backdrop_patch is not None:
        if backdrop_patch.name != "smithay-backdrop-dependency-order.patch":
            fail("unrecognized backdrop overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", backdrop_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/renderer/damage/mod.rs"]:
            fail("backdrop overlay may only change damage dependency ordering")
    lifetime_patch = pathlib.Path(sys.argv[6]).resolve() if len(sys.argv) >= 7 else None
    if lifetime_patch is not None:
        if lifetime_patch.name != "smithay-retained-surface-textures.patch":
            fail("unrecognized texture lifetime overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", lifetime_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/renderer/multigpu/mod.rs"]:
            fail("texture lifetime overlay may only change multigpu texture lifetime")
    read_buffer_patch = pathlib.Path(sys.argv[7]).resolve() if len(sys.argv) >= 8 else None
    if read_buffer_patch is not None:
        if read_buffer_patch.name != "smithay-blit-read-buffer.patch":
            fail("unrecognized read-buffer overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", read_buffer_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/renderer/gles/mod.rs"]:
            fail("read-buffer overlay may only change GLES color blit selection")
    occlusion_patch = pathlib.Path(sys.argv[8]).resolve() if len(sys.argv) >= 9 else None
    if occlusion_patch is not None:
        if occlusion_patch.name != "smithay-backdrop-occlusion.patch":
            fail("unrecognized backdrop occlusion overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", occlusion_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/drm/compositor/mod.rs", "src/backend/renderer/damage/mod.rs"]:
            fail("occlusion overlay may only change backdrop visibility filtering")
    shadow_copy_patch = pathlib.Path(sys.argv[9]).resolve() if len(sys.argv) >= 10 else None
    if shadow_copy_patch is not None:
        if shadow_copy_patch.name != "smithay-shadow-copy-damage.patch":
            fail("unrecognized shadow-copy overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", shadow_copy_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/renderer/multigpu/mod.rs"]:
            fail("shadow-copy overlay may only change multigpu copy damage")
    shadow_read_patch = pathlib.Path(sys.argv[10]).resolve() if len(sys.argv) >= 11 else None
    if shadow_read_patch is not None:
        if shadow_read_patch.name != "smithay-shadow-read-lifetime.patch":
            fail("unrecognized shadow-read lifetime overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", shadow_read_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/renderer/multigpu/mod.rs"]:
            fail("shadow-read overlay may only change multigpu read lifetime")
    shadow_fanout_patch = pathlib.Path(sys.argv[11]).resolve() if len(sys.argv) >= 12 else None
    if shadow_fanout_patch is not None:
        if shadow_fanout_patch.name != "smithay-shadow-fence-fanout.patch":
            fail("unrecognized shadow-fence fan-out overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", shadow_fanout_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/renderer/multigpu/mod.rs"]:
            fail("shadow-fanout overlay may only change multigpu fence acquisition")
    memory_layout_patch = pathlib.Path(sys.argv[12]).resolve() if len(sys.argv) >= 13 else None
    if memory_layout_patch is not None:
        if memory_layout_patch.name != "smithay-memory-copy-layout.patch":
            fail("unrecognized memory-layout overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", memory_layout_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/renderer/multigpu/mod.rs", "src/backend/renderer/multigpu/memory_layout.rs", "src/backend/renderer/gles/mod.rs"]:
            fail("memory-layout overlay may only change CPU-copy packing and GLES bounds")
    frame_copy_patch = pathlib.Path(sys.argv[13]).resolve() if len(sys.argv) >= 14 else None
    if frame_copy_patch is not None:
        if frame_copy_patch.name != "smithay-frame-copy-damage-union.patch":
            fail("unrecognized frame-copy damage overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", frame_copy_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/renderer/multigpu/mod.rs", "src/backend/renderer/multigpu/copy_damage.rs"]:
            fail("frame-copy damage overlay may only normalize GPU transfer regions")
    diagnostics_patch = pathlib.Path(sys.argv[14]).resolve() if len(sys.argv) >= 15 else None
    if diagnostics_patch is not None:
        if diagnostics_patch.name != "smithay-transfer-diagnostics.patch":
            fail("unrecognized diagnostics overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", diagnostics_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/renderer/multigpu/mod.rs", "src/backend/renderer/multigpu/transfer_diagnostics.rs"]:
            fail("diagnostics overlay may only add opt-in transfer counters")
    content_damage_patch = pathlib.Path(sys.argv[15]).resolve() if len(sys.argv) >= 16 else None
    if content_damage_patch is not None:
        if content_damage_patch.name != "smithay-occluded-content-damage.patch":
            fail("unrecognized content-damage overlay")
        paths = re.findall(r"^\+\+\+ b/(.+)$", content_damage_patch.read_text(), re.MULTILINE)
        if paths != ["src/backend/renderer/damage/mod.rs"]:
            fail("content-damage overlay may only clip occluded stable-instance updates")
    # makepkg may legitimately invoke prepare() again without a clean build.
    # This path is derived from cosmic_source and always lives beside it inside
    # $srcdir, so replacing our own previous generated copy is safe.
    if local_smithay.exists():
        shutil.rmtree(local_smithay)

    metadata = json.loads(
        run(
            ["cargo", "metadata", "--offline", "--locked", "--format-version", "1"],
            cosmic_source,
            capture=True,
        )
    )
    matches = [
        package
        for package in metadata["packages"]
        if package["name"] == "smithay"
        and (package.get("source") or "").startswith("git+")
    ]
    if len(matches) != 1:
        fail(f"expected one locked Git Smithay package, found {len(matches)}")

    smithay_source = pathlib.Path(matches[0]["manifest_path"]).parent
    smithay_revision = run(
        ["git", "rev-parse", "HEAD"], smithay_source, capture=True
    ).strip()
    shutil.copytree(
        smithay_source,
        local_smithay,
        symlinks=True,
        ignore=shutil.ignore_patterns(".git", ".cargo-ok"),
    )
    run(
        ["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(patch_path)],
        cosmic_source,
    )

    if transfer_patch is not None:
        run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(transfer_patch)], cosmic_source)

    if damage_patch is not None:
        run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(damage_patch)], cosmic_source)

    if backdrop_patch is not None:
        if smithay_revision == "8a270232f1bfc416c781273c98a3f52a812a0bba":
            # epoch-1.11.0 already iterates backdrop dependencies back-to-front.
            damage_source = (local_smithay / "src/backend/renderer/damage/mod.rs").read_text()
            expected = "render_elements\n            .iter()\n            .enumerate()\n            .rev()\n            .filter(|(_, e)| e.is_framebuffer_effect())"
            if expected not in damage_source:
                fail("reviewed upstream backdrop dependency order changed")
            print("Backdrop dependency ordering is already fixed in locked upstream Smithay")
        else:
            run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(backdrop_patch)], cosmic_source)

    if lifetime_patch is not None:
        run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(lifetime_patch)], cosmic_source)

    if read_buffer_patch is not None:
        run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(read_buffer_patch)], cosmic_source)

    if occlusion_patch is not None:
        run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(occlusion_patch)], cosmic_source)

    if shadow_copy_patch is not None:
        run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(shadow_copy_patch)], cosmic_source)

    if shadow_read_patch is not None:
        run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(shadow_read_patch)], cosmic_source)

    if shadow_fanout_patch is not None:
        run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(shadow_fanout_patch)], cosmic_source)

    if memory_layout_patch is not None:
        run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(memory_layout_patch)], cosmic_source)
    if frame_copy_patch is not None:
        run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(frame_copy_patch)], cosmic_source)

    if diagnostics_patch is not None:
        run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(diagnostics_patch)], cosmic_source)

    if content_damage_patch is not None:
        run(["patch", "--batch", "--fuzz=0", "-d", str(local_smithay), "-Np1", "-i", str(content_damage_patch)], cosmic_source)

    text = cargo_toml.read_text(encoding="utf-8")
    smithay_git_line = re.compile(
        r'^smithay\s*=\s*\{\s*git\s*=\s*"[^"]*smithay(?:\.git)?"\s*,'
        r'\s*rev\s*=\s*"[^"]+"\s*\}\s*$',
        re.MULTILINE,
    )
    matches = list(smithay_git_line.finditer(text))
    if len(matches) != 1:
        fail(f"expected one inline Smithay Git patch entry, found {len(matches)}")
    cargo_toml.write_text(
        smithay_git_line.sub('smithay = { path = "../smithay-local" }', text),
        encoding="utf-8",
    )

    # Change only the locked Smithay identity. cargo update also re-resolves
    # unrelated target-specific dependencies, which this rollback must preserve.
    lock_path = cosmic_source / "Cargo.lock"
    lock_text = lock_path.read_text()
    lock_text, count = re.subn(
        r'(\[\[package\]\]\nname = "smithay"\nversion = "[^"\n]+"\n)'
        r'source = "git\+[^"\n]+"\n', r'\1', lock_text,
    )
    if count != 1:
        fail("expected exactly one locked git Smithay identity")
    lock_path.write_text(lock_text)
    locked = json.loads(
        run(
            [
                "cargo",
                "metadata",
                "--offline",
                "--locked",
                "--format-version",
                "1",
            ],
            cosmic_source,
            capture=True,
        )
    )
    resolved = [
        pathlib.Path(package["manifest_path"]).parent.resolve()
        for package in locked["packages"]
        if package["name"] == "smithay" and package.get("source") is None
    ]
    if resolved != [local_smithay.resolve()]:
        fail("Cargo.lock did not resolve Smithay to the patched local copy")

    print(f"Patched locked Smithay revision {smithay_revision}")


if __name__ == "__main__":
    main()
