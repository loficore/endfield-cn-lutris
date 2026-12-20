# Troubleshooting

[简体中文](troubleshooting.md) | English

Start with:

```bash
./scripts/endfield-cn doctor
```

If the problem persists, collect a diagnostics archive (inspect it for private data before sharing):

```bash
./scripts/endfield-cn logs
```

## Crash on launch / ACE anti-cheat failure

Typical symptoms:

- Black screen or immediate exit after the publisher logos;
- Wine logs mentioning unimplemented functions such as `ntoskrnl.exe.PsGetProcessExitStatus`;
- A runner that used to work stops working after a game update.

What to try:

1. List available versions:
   ```bash
   ./scripts/endfield-cn dwproton list-remote --limit 10
   ```
2. Install another DW-Proton version (it can coexist with the current one):
   ```bash
   ./scripts/endfield-cn dwproton install <tag> --target flatpak
   ```
3. Render/switch to it:
   ```bash
   ./scripts/endfield-cn dwproton use <tag>
   ```
   For an existing Lutris game entry, select `<tag>` under Lutris game configuration → Runner options → Wine version.
4. If the new version still fails, roll back to the last working version and record the combination with `snapshot` and `logs`.

> After the game 1.6 update, the community reported ACE compatibility problems. The usual remedy is updating DW-Proton or trying adjacent versions, rather than switching to stock Proton or GE-Proton.

## Error "请通过官方启动器打开游戏" / `errorCode 10100`

The game verifies that its direct parent process is the officially signed `Games.exe`.

- The Lutris game "executable" must point to the launcher:
  `drive_c/Program Files/Hypergryph Launcher/Launcher.exe`; do not change it directly to `Endfield.exe`.
- The Lutris installer script already sets this; do not replace it with the game executable.
- Perform routine updates from inside the launcher as well.

## Error "D3D Extras 运行时组件未安装" / `MissingRuntimeComponentError`

This means Lutris's own runtime components were not fully downloaded (common on the first Flatpak launch when GitHub downloads fail). It is not a DW-Proton or game problem:

1. Open Lutris → Preferences (menu or Ctrl+P) → **Updates** → check for updates and wait for all components to finish downloading;
2. Or run `endfield-cn doctor` and confirm that "Lutris 运行时组件" and `umu-run` are both `[ OK ]`;
3. While components are missing, both `winetricks` and `wineexec` fail in `runner.get_env()`.

The old `winetricks corefonts` task was removed from the script: under Flatpak Lutris it also depends on the D3D Extras component, while the China launcher works fine with system fonts.

## Freeze at publisher logos / health notice followed by a crash (Flatpak Lutris + NVIDIA)

If `coredumpctl info` or a crash backtrace mentions `libvulkan_lvp.so` (Mesa lavapipe), the game is rendering with **CPU software Vulkan**. This is not a DW-Proton or ACE issue. A common cause is a Flatpak update of the NVIDIA GL extension while an old Lutris/umu process still holds the old extension mount, leaving its `GL/nvidia-620-*` directory empty:

1. Fully stop every `net.lutris.Lutris` process:
   ```bash
   flatpak kill net.lutris.Lutris
   ```
2. Confirm `flatpak ps | grep -i lutris` prints nothing, then reopen Lutris;
3. Launch the launcher from the fresh Lutris session;
4. After entering the game, check with `nvidia-smi` that `Endfield.exe` is using the NVIDIA GPU rather than CPU rendering.

The launcher uses its default Vulkan renderer. Do not keep two TUN/proxy takeovers active at the same time (for example Clash Verge TUN together with net-merge).

## umu error `bwrap: Can't chdir to /home/lofibass/下载: No such file or directory`

Inside the Flatpak Lutris sandbox only `/var/home/lofibass/...` is mapped; `/home/lofibass/...` does not exist. When choosing a local installer via **Select File** in the install wizard, do not pick `HypergryphLauncher_endfield_cn.exe` from `~/下载/...`:

- Keep the default **Download / Use Cache** so Lutris uses its own cache path (`.../.var/app/net.lutris.Lutris/cache/lutris/installer/...`);
- Or configure `pga_cache_path` in Lutris to point at `.../cache/lutris/installer`, place the official installer in the matching `<game_slug>/setup/` cache directory and use **Use Cache**;
- Do not use a `~/下载` path as the executable passed to `wineexec`.

## Lutris cannot find DW-Proton / the launcher fails to start

1. Check that the installation target matches the installed Lutris flavor:
   - Flatpak Lutris: `~/.var/app/net.lutris.Lutris/data/lutris/runners/wine/<tag>-x86_64/` should contain `proton` and `files/bin/wine`;
   - Native Lutris: `~/.local/share/lutris/runners/wine/<tag>-x86_64/`.

   Lutris normalizes Wine version names to `<tag>-x86_64` (for example `dwproton-11.0-19-x86_64`). If the runner directory lacks `-x86_64`, Lutris treats it as uninstalled, tries to download it from lutris.net and reports "无法获取 wine (...) 的信息" (failed to retrieve wine information).

2. Fully exit and restart Lutris (it scans runners only at startup).
3. Check `umu-run`:
   - Native Lutris may need `umu-launcher` installed to use Proton-type runners;
   - For Flatpak Lutris, use `doctor` to check `umu-run` inside the sandbox.
4. Verify the installed list with `dwproton list --target flatpak` or `--target native`.

## `files` cache and `pga_cache_path` in the script

- Do not use an installer stored under `~/下载` directly with Flatpak Lutris (the sandbox has no `/home/...` path).
- An offline/already downloaded installer can be placed in the Lutris cache: `~/.var/app/net.lutris.Lutris/cache/lutris/installer/arknights-endfield/setup/HypergryphLauncher_endfield_cn.exe`, with `pga_cache_path` set to `.../cache/lutris/installer`; choose the default "Use Cache" during installation.
- Alternatively, let Lutris download it to the cache from the script URL (`Download`).

## Chinese text renders as boxes

- Check the "中文字体" (Chinese fonts) item in `doctor`;
- On Fedora, install `noto-fonts-cjk` or a package providing MiSans;
- The installer no longer invokes winetricks/corefonts (which triggers the Lutris D3D Extras runtime dependency check and fails under Flatpak); the launcher uses system fonts, and fontconfig on the test host already provides Chinese fonts. If the launcher still displays incorrectly, check the launcher log collected by `logs`.

## Installer download fails or is slow

- Prefer the GitHub mirror source (`--source github`); if the unauthenticated GitHub API is rate-limited, wait or use `--source dawn`;
- A proxy prefix can be passed with `--mirror`, for example:
  ```bash
  ./scripts/endfield-cn dwproton install --mirror 'https://gh-proxy.org/https://github.com/'
  ```
- Offline installation:
  ```bash
  ./scripts/endfield-cn dwproton install <tag> --archive /path/dwproton-<tag>-x86_64.tar.xz --sha512 <sha512>
  ```

## Corrupted prefix / clean reinstall

```bash
./scripts/endfield-cn backup-prefix
./scripts/endfield-cn reset-prefix --keep-game --yes
```

Resetting renames the old prefix to `*.bak-<timestamp>` instead of deleting it. With `--keep-game`, the `games` directory is moved to a separate `*.saved-games-<timestamp>` directory; move it back after reinstalling the launcher:

```text
<prefix>/drive_c/Program Files/Hypergryph Launcher/games
```

## Logs and privacy

`logs` collects:

- `doctor.txt` / `doctor.json`, `versions.env`;
- Lutris `lutris.log*` files and game configuration matching Endfield;
- Small `*.log` files under `Hypergryph Launcher` and user directories inside the prefix.

It replaces home-directory paths, email patterns and common token/password fields, but **full redaction is not guaranteed**; inspect the archive before publishing it.
