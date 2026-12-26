# COSMIC Comp Plus

[繁體中文](README.md) · English

A patched build of the COSMIC compositor for Arch Linux. It improves multi-monitor behavior, mouse control in games, and window menus. The package is now called `cosmic-comp-plus` (formerly `cosmic-comp-vrr-fix`).

[Download for x86_64](https://github.com/AngelSherry/cosmic-comp-plus/releases/tag/v1.12.0-3.45) · [Install, upgrade, or roll back](INSTALL.en.md) · [Optional setup](integration/README.en.md)

## Displays and streaming

- Keep variable refresh rates (VRR) within the display’s supported range to reduce flicker at low frame rates.
- Reduce trails from window shadows and background blur on dual-GPU systems.
- Fix laptops failing to suspend when the lid closes with an external display connected but disabled.
- Keep Sunshine from capturing unfinished frames.
- Show touch points in the stream when using Moonlight’s touchscreen controls.

## Gaming and mouse input

- Match the desktop cursor size and theme in XWayland at fractional scales.
- Let the system sleep with Steam open by [cleaning up stuck overlays](INSTALL.en.md#steam) after a game exits.
- Fix the camera jumping or freezing when a game locks or releases the pointer.

<table><tr><td width="512">

https://github.com/user-attachments/assets/4191e6b4-5760-49d6-9660-7855c117852f

</td></tr></table>

## Windows and menus

- Keep Qt drop-down menus open when switching between them.
- Fix GTK drop-down and context menus sometimes failing to open.
- Position Wine menus and submenus next to their controls.
- Prevent black or white flashes when opening or switching Wine menus.
- Remove extra borders around drop-down menus and submenus.
- Stay on the current workspace when dismissing a menu.
- Keep transparent helper windows from appearing as tiny dots in Dock previews.
- Press `Super + Alt + right-click` to open the window menu, even on windows without a title bar. From there you can keep the window on top.

## Touchpad acceleration

COSMIC Settings has no curve editor yet. After installing the package and logging back in, run:

```sh
cosmic-touchpad-curve --curve balanced-low --gain 0.8 --apply
```

- `--curve`: `aur` uses the original curve. `balanced` accelerates more gradually. `balanced-low` is slightly faster than `balanced` at low speeds.
- `--gain`: Higher values make the pointer faster. Try `0.75` if `0.8` feels too fast.
- Omit `--apply` to preview the settings without writing them.
