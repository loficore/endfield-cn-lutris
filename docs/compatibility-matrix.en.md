# Compatibility matrix

[简体中文](compatibility-matrix.md) | English

Only combinations that have been **verified by actually running the game** belong here. Keep anything unverified in the "Pending verification" section instead of presenting it as a conclusion.

## Current locked baseline

| Item | Version |
|---|---|
| Server | China mainland official server (`channel=1, sub_channel=1`) |
| DW-Proton | `dwproton-11.0-19` (Lutris runner: `dwproton-11.0-19-x86_64`) |
| Hypergryph launcher | `1.7.4.1704` |
| China game package | `1.7.2` |

> The values above come from `versions.env` and the official API checks on 2026-12-18. Status: **on 2026-12-20 a fresh-prefix install, launcher login/download and in-game entry were verified on Fedora 45 Kinoite.**

## Verified records

| Date | OS / kernel | Session | GPU / driver / Vulkan | Lutris | DW-Proton | Launcher / game | Prefix state | Result | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-20 | Fedora 45.20261217.0 Kinoite / 7.3.9-300.fc45.x86_64 | KDE Wayland | RTX 4060 Laptop 8GB / NVIDIA 620.85.02 / Vulkan 1.4.357 | Flatpak 0.5.23 (umu 1.4.4, steamrt4) | `dwproton-11.0-19` (runner `dwproton-11.0-19-x86_64`) | Launcher 1.7.4.1704 / game 1.7.2 | Fresh prefix (`~/Games/arknights-endfield`) | Passed (ran continuously for ~3 hours without issues; exited and relaunched through a fresh Lutris session successfully; major-update retest pending) | Default Vulkan renderer; launched `Hypergryph Launcher/Launcher.exe` from Lutris; Lutris runtime components must be fully installed; a Flatpak NVIDIA extension update requires fully restarting Lutris before launching the game; in game NVIDIA GPU used ~5.9–6.6 GB VRAM with no new crashes; on the second launch `HGCreateSwapchain` reported 3 actual images |

### Reporting convention

A smoke test must pass all of the following before `DWPROTON_TESTED` is treated as the locked baseline:

1. `endfield-cn doctor` reports no `FAIL`;
2. A fresh prefix completes the Hypergryph launcher installation (`Hypergryph Launcher/Launcher.exe` exists);
3. The launcher displays Chinese text correctly and reaches the login screen;
4. Signing in with a China account and downloading/updating the game client succeeds (`games/Endfield Game/Endfield.exe` exists);
5. The game reaches its title screen through the launcher and runs for at least 10 minutes;
6. After exiting, the game can be launched again through Lutris;
7. A major update can be completed through the launcher (when applicable).

When recording a result, attach the redacted archive produced by `endfield-cn logs` (review it for privacy first) or the output of `endfield-cn doctor --json`.

## Pending verification / known issues

- ACE anti-cheat combinations with other DW-Proton versions for game 1.6+ (1.7.2 + `dwproton-11.0-19` is verified);
- Future major game updates (relaunch through a fresh Lutris session is verified);
- Long-session behavior of windows/input methods under Wayland (basic launch verified);
- Downloading through a GitHub proxy prefix via `--mirror`.

## How to submit a record

Open a GitHub issue using the "Compatibility report" template, or open a PR adding a row to the "Verified records" table. Do not upload the game files, official installer packages, DW-Proton binaries or unredacted account information.
