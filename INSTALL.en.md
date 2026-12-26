# Install COSMIC Comp Plus on Arch Linux

[繁體中文](INSTALL.md) · English

[Upstream revision](https://github.com/pop-os/cosmic-comp/tree/0681eaf68324d2afd8cac175d1e10a22b7d34cdf) · `cosmic-comp-plus 1:1.12.0-3.45` · 55 patches

## Install or upgrade

`cosmic-comp-plus`, `cosmic-comp`, and `cosmic-comp-vrr-fix` are complete compositors. Only one can be installed at a time. Keep your current package file for rollback. Do not uninstall it first.

Download the x86_64 package and `SHA256SUMS` from [the same release](https://github.com/AngelSherry/cosmic-comp-plus/releases/tag/v1.12.0-3.45). This prebuilt package needs `libdisplay-info.so.3`. If `pacman -T` lists a missing dependency, [build from source](#build-from-source) instead.

In the directory containing both files, run:

```sh
sha256sum -c SHA256SUMS &&
pacman -T 'libdisplay-info.so=3-64' &&
sudo pacman -U ./cosmic-comp-plus-1.12.0-3.45-x86_64.pkg.tar.zst
```

If pacman reports a conflict, check that it proposes removing your previous compositor, then confirm the swap in the same transaction. Save your work, log out, and log back in.

## Roll back

Use `sudo pacman -U` with the previous package file, confirm the swap, then log back in. If your system libraries are incompatible with the prebuilt package, rebuild from source rather than skipping dependency checks.

## Touchpad

Run the [example in the README](README.en.md#touchpad-acceleration) as your desktop user, without `sudo`. The tool is included. It defaults to `balanced-low` with a gain of `0.8`. Installing or upgrading never changes your settings. The tool checks the running compositor before applying a curve, so log back in after each upgrade.

Only the acceleration fields in `$XDG_CONFIG_HOME/cosmic/com.system76.CosmicComp/v1/input_touchpad` are changed. The config directory defaults to `~/.config`. An existing file is backed up as `input_touchpad.before-custom-accel` in the same directory.

## Steam

The optional user service is disabled by default. It supports native Steam after its first launch, not Flatpak. To enable it:

```sh
sudo pacman -S --needed python-gobject
systemctl --user daemon-reload
systemctl --user enable --now steam-overlay-idle-guard.service
```

The guard waits at least 90 seconds after a game exits. It checks that Steam is no longer tracking the game, no other game is running, and the matching `gameoverlayui` has started shutting down. It only cleans up stuck overlays. It does not quit Steam or request suspend. Privileged diagnostic services are not included.

- Check without changing anything: `python -IB /usr/lib/cosmic-comp-plus/steam-overlay-idle-guard.py check`. No output means there is nothing to clean up.
- Disable before removal or rollback: `systemctl --user disable --now steam-overlay-idle-guard.service`.
- A manually installed unit in `~/.config/systemd/user/` takes precedence. Use `systemctl --user cat steam-overlay-idle-guard.service` to check which unit is loaded.

## Build from source

On x86_64 Arch Linux, install `archlinux-keyring`, `bubblewrap`, `curl`, `python`, `libarchive`, and `zstd`. Unprivileged user namespaces must be available.

Run `./build-clean` from the repository root as a regular user. It builds in a fresh environment from the official `core` and `extra` repositories, checks package signatures and the resulting `.pkg.tar.zst`, and does not install anything on the host. Use `./build-clean --prepare-only` to check that the patches apply without compiling.
