# endfield-cn-lutris

[简体中文](README.md) | English

Installer scripts and compatibility tooling for the China mainland official server (Hypergryph launcher) of *Arknights: Endfield* on Linux / Lutris.

> Unofficial project, not affiliated with Hypergryph. Linux is not an officially supported platform; read the risk notice at the end before use.

## Scope

- Supports only the China mainland official server (`channel=1, sub_channel=1`).
- Installs, updates and launches the game through the official Hypergryph launcher.
- Uses DW-Proton as the Wine runner.
- Does not cover the Steam release or the Bilibili server, and does not bypass the official launcher's parent-process validation.

## Documentation

- Compatibility matrix: [简体中文](docs/compatibility-matrix.md) | [English](docs/compatibility-matrix.en.md)
- Troubleshooting: [简体中文](docs/troubleshooting.md) | [English](docs/troubleshooting.en.md)
- Publishing and maintenance: [简体中文](docs/publishing.md) | [English](docs/publishing.en.md)

## Quick start (Flatpak Lutris)

1. Install Flatpak Lutris:

   ```bash
   flatpak install flathub net.lutris.Lutris
   ```

2. Check the environment:

   ```bash
   ./scripts/endfield-cn doctor
   ```

3. Install the DW-Proton version locked in `versions.env` into the Flatpak Lutris runner directory:

   ```bash
   ./scripts/endfield-cn dwproton install
   ```

   The installer downloads the `.tar.xz` from the official release (GitHub mirror preferred), verifies its SHA-512 checksum and extracts it to:

   ```text
   ~/.var/app/net.lutris.Lutris/data/lutris/runners/wine/<tag>-x86_64/
   ```

   Lutris normalizes Wine version names with an architecture suffix, so both the directory name and `wine.version` in the script use `dwproton-11.0-19-x86_64`, not the bare tag `dwproton-11.0-19`.

4. Render the pinned installer script and run the Lutris installer:

   ```bash
   ./scripts/endfield-cn install --dry-run   # render and print the command only
   ./scripts/endfield-cn install             # actually run flatpak run net.lutris.Lutris -i ...
   ```

   You can also render the YAML only and run it manually in Lutris:

   ```bash
   ./scripts/endfield-cn render
   ```

5. Use the Lutris install wizard to install the China official Hypergryph launcher. After installation, confirm in the Lutris game configuration that the Wine version is the DW-Proton runner pinned in the script (for example `dwproton-11.0-19-x86_64`).

6. Launch the game, sign in with a China official server account and download the game client. For future major updates, use the Hypergryph launcher.

> This repository is not needed for the Steam release or the Bilibili server. The Steam release is the international GRYPHLINE entry and does not share accounts/data with the China official server.

## CLI subcommands

| Command | Description |
|---|---|
| `doctor [--target flatpak\|native] [--skip-network] [--json]` | Check OS, memory, disk, Vulkan/GPU, Chinese fonts, Lutris, DW-Proton, umu-run, existing prefixes and the official endpoints |
| `dwproton list-remote [--limit N]` | List remote DW-Proton releases |
| `dwproton list [--json]` | List installed DW-Proton runners for the selected Lutris target |
| `dwproton install [TAG] [--target ...] [--force] [--archive PATH --sha512 HEX] [--mirror PREFIX] [--dry-run]` | Download, verify and install; uses the version locked in `versions.env` when TAG is omitted; pass `latest` to track newest or `--archive` for offline install |
| `dwproton use TAG` | Verify that a version is installed and render an installer script pinned to it |
| `render [--dwproton TAG] [--stdout] [--out FILE]` | Render the Lutris installer script pinned to a DW-Proton version |
| `install [--dwproton TAG] [--target ...] [--dry-run]` | Render the pinned script and invoke the Lutris installer |
| `snapshot [--label TEXT] [--out FILE]` | Write an environment/version JSON snapshot |
| `backup-prefix [--prefix PATH] [--include-game] [--out FILE]` | Back up a Wine/Proton prefix; excludes the game data by default |
| `reset-prefix [--prefix PATH] [--keep-game] [--yes]` | Move the old prefix to `.bak-*`; `--keep-game` preserves the game data separately |
| `logs [--prefix PATH] [--out FILE]` | Collect a redacted diagnostics archive (basic redaction; inspect before sharing) |

Common paths:

- Flatpak Lutris data directory: `~/.var/app/net.lutris.Lutris/data/lutris`
- Flatpak Lutris runners: `~/.var/app/net.lutris.Lutris/data/lutris/runners/wine`
- Flatpak Lutris cache/logs: `~/.var/app/net.lutris.Lutris/cache/lutris`
- Native Lutris data directory: `~/.local/share/lutris`

## Version pinning and upgrades

`versions.env` is the single source of truth for the tested baseline:

```sh
DWPROTON_TESTED=dwproton-11.0-19
DWPROTON_TESTED_SHA512=...
LAUNCHER_TESTED=1.7.4.1704
GAME_TESTED=1.7.2
```

- `dwproton install`, `render` and `install` use `DWPROTON_TESTED` by default.
- To test a new version, pass an explicit tag or `latest`; multiple versions can coexist.
- Only update `versions.env` and `docs/compatibility-matrix.md` after the new version passes the smoke-test checklist.
- Old runner versions are not deleted automatically and can be reselected in Lutris.

## Repository layout

```text
installers/              China server installer script ready for lutris.net submission
templates/               Installer template with a pinned DW-Proton version
scripts/endfield-cn      Main CLI (Python 3 standard library, no third-party runtime dependencies)
tests/                   Unit tests (unittest + PyYAML)
docs/                    Compatibility matrix, troubleshooting and publishing guides
versions.env             Tested version lock file
```

## Development and validation

```bash
python3 -m py_compile scripts/endfield-cn tests/test_cli.py
python3 -m unittest discover -s tests -v
```

CI in `.github/workflows/lint.yml` validates YAML files and template rendering, then runs the unit tests.

## Status

- [x] Initialize repository
- [x] China server Lutris installer script
- [x] `endfield-cn` CLI
- [x] Documentation, compatibility matrix, issue templates and CI
- [x] Tested on local Flatpak Lutris (install, login/download, enter game, ~3 hours continuous run)
- [x] Exit and relaunch through a fresh Lutris session
- [ ] Retest after a major game update
- [ ] Submit to lutris.net

## Risk notice

- This is an unofficial Linux workaround and provides no guarantee of account safety or long-term availability.
- Endfield uses ACE anti-cheat, which may cause compatibility issues under Wine/Proton; different game versions may require different DW-Proton versions.
- Always launch and update the game through the official Hypergryph launcher. Do not bypass the parent-process validation or use untrusted patches/binaries.
- `logs` performs only basic redaction; inspect and remove account names, UIDs, chat logs and other private data before sharing.
