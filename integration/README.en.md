# Optional NVIDIA resume guard

[繁體中文](README.md) · English

These files are separate from the PKGBUILD. Installing COSMIC Comp Plus does not enable them. The [touchpad tool and Steam overlay guard](../INSTALL.en.md) are already included in the package.

- `system/` mirrors the system root. It contains recovery helpers for dual-GPU laptops, limited sleep records, and optional DRM diagnostics. Most desktops do not need these tools.
- The resume guard uses `cosmic-nvidia-resume-guard.service` and `cosmic-sleep-record-boot.service`. Use `cosmic-drm-master-trace.service` only for diagnostics. Review the GPU, TTY, systemd, and NVIDIA sleep settings before use. Recovery can briefly blank the screen. Do not copy the whole directory over your system.
