# 故障排查

先运行：

```bash
./scripts/endfield-cn doctor
```

如果问题仍然存在，收集诊断归档（上传前请自行检查隐私）：

```bash
./scripts/endfield-cn logs
```

## 启动游戏时闪退 / ACE 反作弊失败

症状示例：

- 发行商 logo 后黑屏或直接退出；
- Wine 日志出现 `ntoskrnl.exe.PsGetProcessExitStatus` 等未实现函数；
- 游戏版本更新后原先可用的 runner 突然失效。

处理：

1. 查看可用版本：
   ```bash
   ./scripts/endfield-cn dwproton list-remote --limit 10
   ```
2. 安装另一个 DW-Proton 版本（可与当前版本共存）：
   ```bash
   ./scripts/endfield-cn dwproton install <tag> --target flatpak
   ```
3. 生成/渲染并切换：
   ```bash
   ./scripts/endfield-cn dwproton use <tag>
   ```
   已有 Lutris 游戏条目时，在 Lutris 游戏配置 → 运行环境（Runner options）→ Wine 版本选择 `<tag>`。
4. 若切换后仍失败，回退到之前可用的版本，并用 `snapshot`、`logs` 记录版本组合。

> 游戏 1.6 更新后社区曾反馈 ACE 兼容性问题，常见处理方式是更新 DW-Proton 或尝试相邻版本，而不是换用普通 Proton/GE-Proton。

## 提示“请通过官方启动器打开游戏” / `errorCode 10100`

游戏会校验直接父进程是否为官方签名的 `Games.exe`。

- Lutris 游戏配置的“可执行文件”应指向启动器：
  `drive_c/Program Files/Hypergryph Launcher/Launcher.exe`，不要直接改成 `Endfield.exe`；
- 通过 Lutris 正常安装脚本时已默认如此，不要手动改成游戏本体；
- 日常更新也请从启动器内进行。

## Lutris 看不到 DW-Proton / 启动器无法启动

1. 确认安装目标与 Lutris 安装方式一致：
   - Flatpak Lutris：`~/.var/app/net.lutris.Lutris/data/lutris/runners/wine/<tag>-x86_64/`，应能看到 `proton` 和 `files/bin/wine`；
   - 原生 Lutris：`~/.local/share/lutris/runners/wine/<tag>-x86_64/`。

Lutris 会把 Wine 版本名自动规范化为 `<tag>-x86_64`（例如 `dwproton-11.0-19-x86_64`）；如果 runner 目录少了 `-x86_64`，Lutris 会误以为 runner 未安装并尝试从 lutris.net 下载，报“无法获取 wine (...) 的信息”。
2. 完全退出并重启 Lutris（它只在启动时扫描 runner）。
3. 检查 `umu-run`：
   - 原生 Lutris 使用 Proton 类型 runner 可能需要安装 `umu-launcher`；
   - Flatpak Lutris 由 `doctor` 检查沙盒内 `umu-run`。
4. 用 `dwproton list --target flatpak` 或 `--target native` 核对已安装列表。

## 字体显示为方块

- 先看 `doctor` 的“中文字体”项；
- Fedora 系可安装 `noto-fonts-cjk` 或已有的 MiSans 字体包；
- 脚本默认安装 `corefonts`；若启动器仍异常，可在 `logs` 中确认启动器日志。

## 安装器下载失败或很慢

- 优先使用 GitHub 镜像源（`--source github`）；若 GitHub API 未认证限流，可稍后再试或改 `--source dawn`；
- 可用代理前缀 `--mirror`，例如：
  ```bash
  ./scripts/endfield-cn dwproton install --mirror 'https://gh-proxy.org/https://github.com/'
  ```
- 离线安装：
  ```bash
  ./scripts/endfield-cn dwproton install <tag> --archive /path/dwproton-<tag>-x86_64.tar.xz --sha512 <sha512>
  ```

## 前缀损坏 / 想重新安装

```bash
./scripts/endfield-cn backup-prefix
./scripts/endfield-cn reset-prefix --keep-game --yes
```

重置会把旧前缀改名为 `*.bak-<时间戳>`，不会直接删除；`--keep-game` 会把 `games` 目录移动到单独的 `*.saved-games-<时间戳>` 目录，重新安装启动器后再移回：

```text
<前缀>/drive_c/Program Files/Hypergryph Launcher/games
```

## 日志和隐私

`logs` 会收集：

- `doctor.txt` / `doctor.json`、`versions.env`；
- Lutris 的 `lutris.log*` 和匹配终末地的游戏配置；
- 前缀内 `Hypergryph Launcher` 与用户目录下的小型 `*.log`。

内容会替换家目录路径、邮箱格式、常见 token/password 字段，但**不能保证完全脱敏**；公开前请检查。
