# endfield-cn-lutris

简体中文 | [English](README.en.md)

《明日方舟：终末地》国服官服（鹰角启动器）在 Linux / Lutris 下的安装脚本与兼容性维护工具。

> 非官方项目，与鹰角网络无关。Linux 属于非官方支持环境，使用前请阅读文末风险说明。

## 范围

- 仅支持国服官服（`channel=1, sub_channel=1`）。
- 通过官方鹰角启动器安装、更新和启动游戏。
- 使用 DW-Proton 作为 Wine runner。
- 不覆盖 Steam 版、B 服，也不绕过官方启动器的父进程校验。

## 文档

- 兼容性矩阵：[简体中文](docs/compatibility-matrix.md) | [English](docs/compatibility-matrix.en.md)
- 故障排查：[简体中文](docs/troubleshooting.md) | [English](docs/troubleshooting.en.md)
- 发布与维护：[简体中文](docs/publishing.md) | [English](docs/publishing.en.md)

## 快速开始（Flatpak Lutris）

1. 安装 Flatpak 版 Lutris：

   ```bash
   flatpak install flathub net.lutris.Lutris
   ```

2. 检查环境：

   ```bash
   ./scripts/endfield-cn doctor
   ```

3. 安装 `versions.env` 中锁定的 DW-Proton 到 Flatpak Lutris 的 runner 目录：

   ```bash
   ./scripts/endfield-cn dwproton install
   ```

   安装脚本会从官方发布地址（优先 GitHub 镜像）下载 `.tar.xz`，校验 SHA512 后解压到：

   ```text
   ~/.var/app/net.lutris.Lutris/data/lutris/runners/wine/<tag>-x86_64/
   ```

   Lutris 会把 Wine 版本名规范化为带架构后缀的形式，因此目录名和脚本中的 `wine.version` 都是 `dwproton-11.0-19-x86_64`，不能只用裸 tag `dwproton-11.0-19`。

4. 生成锁定版本脚本并启动 Lutris 安装器：

   ```bash
   ./scripts/endfield-cn install --dry-run   # 只生成并显示命令
   ./scripts/endfield-cn install             # 实际调用 flatpak run net.lutris.Lutris -i ...
   ```

   也可以只生成 YAML，自行在 Lutris 里安装：

   ```bash
   ./scripts/endfield-cn render
   ```

5. 在 Lutris 的安装向导中安装国服鹰角启动器。装完后在 Lutris 的游戏配置中确认 Wine 版本为脚本中锁定的 DW-Proton runner（如 `dwproton-11.0-19-x86_64`）。

6. 启动游戏，登录国服账号并下载游戏本体。后续大版本更新请通过鹰角启动器进行。

> 只使用 Steam 版或 B 服时不需要本仓库；Steam 版是国际服入口，且与国服官服账号/数据不通用。

## CLI 子命令

| 命令 | 说明 |
|---|---|
| `doctor [--target flatpak\|native] [--skip-network] [--json]` | 检查系统、内存、磁盘、Vulkan/GPU、中文字体、Lutris、DW-Proton、umu-run、已有前缀和官方入口 |
| `dwproton list-remote [--limit N]` | 查看远端 DW-Proton 版本 |
| `dwproton list [--json]` | 查看当前 Lutris 目标里已安装的 DW-Proton |
| `dwproton install [TAG] [--target ...] [--force] [--archive PATH --sha512 HEX] [--mirror PREFIX] [--dry-run]` | 下载并校验安装；不填 TAG 时使用 `versions.env` 的锁定版本；可用 `latest` 追新，或用 `--archive` 离线安装 |
| `dwproton use TAG` | 确认某版本已安装，并生成锁定该版本的安装脚本 |
| `render [--dwproton TAG] [--stdout] [--out FILE]` | 渲染锁定 DW-Proton 版本的 Lutris 安装脚本 |
| `install [--dwproton TAG] [--target ...] [--dry-run]` | 生成脚本并调用 Lutris 安装器 |
| `snapshot [--label TEXT] [--out FILE]` | 写入环境与版本 JSON 快照 |
| `backup-prefix [--prefix PATH] [--include-game] [--out FILE]` | 备份 Wine/Proton 前缀；默认排除游戏本体 |
| `reset-prefix [--prefix PATH] [--keep-game] [--yes]` | 把旧前缀移动到 `.bak-*`；`--keep-game` 单独保留游戏本体 |
| `logs [--prefix PATH] [--out FILE]` | 收集脱敏诊断归档（基础脱敏，公开前仍需人工检查） |

常用路径：

- Flatpak Lutris 数据目录：`~/.var/app/net.lutris.Lutris/data/lutris`
- Flatpak Lutris runners：`~/.var/app/net.lutris.Lutris/data/lutris/runners/wine`
- Flatpak Lutris 缓存/日志：`~/.var/app/net.lutris.Lutris/cache/lutris`
- 原生 Lutris 数据目录：`~/.local/share/lutris`

## 版本锁定与升级

`versions.env` 是唯一版本基线：

```sh
DWPROTON_TESTED=dwproton-11.0-19
DWPROTON_TESTED_SHA512=...
LAUNCHER_TESTED=1.7.4.1704
GAME_TESTED=1.7.2
```

- 默认安装、`render`、`install` 都使用 `DWPROTON_TESTED`；
- 需要测试新版本时显式指定 tag 或 `latest`，多个版本可共存；
- 新版本通过冒烟测试后，才更新 `versions.env` 和 `docs/compatibility-matrix.md`；
- 旧版本 runner 不会自动删除，可在 Lutris 中切回。

## 仓库结构

```text
installers/              可提交 lutris.net 的国服安装脚本
templates/               锁定 DW-Proton 版本的安装脚本模板
scripts/endfield-cn      主 CLI（Python 3 标准库，无第三方运行时依赖）
tests/                   单元测试（unittest + PyYAML）
docs/                    兼容性矩阵、故障排查、发布流程
versions.env             已实测版本锁定表
```

## 开发与校验

```bash
python3 -m py_compile scripts/endfield-cn tests/test_cli.py
python3 -m unittest discover -s tests -v
```

CI 位于 `.github/workflows/lint.yml`，会对 YAML 和模板渲染结果做解析校验并运行单元测试。

## 状态

- [x] 初始化仓库
- [x] 国服 Lutris 安装脚本
- [x] `endfield-cn` CLI
- [x] 文档、兼容性矩阵模板、Issue 模板与 CI
- [x] 本机 Flatpak Lutris 实测（安装、登录/下载、进入游戏、连续运行约 3 小时）
- [x] 退出后重启 Lutris 再次进入游戏
- [ ] 大版本更新复测
- [ ] 提交 lutris.net

## 风险说明

- 本项目属于非官方 Linux 方案，不保证任何账号安全或长期可用性。
- 终末地使用 ACE 反作弊，在 Wine/Proton 下运行可能触发兼容性问题；不同游戏版本可能要求不同 DW-Proton 版本。
- 请始终通过官方鹰角启动器启动和更新游戏，不要绕过父进程校验或使用来路不明的补丁/二进制。
- `logs` 只做基础脱敏，上传前请自行检查并删除账号、UID、聊天记录等隐私。
