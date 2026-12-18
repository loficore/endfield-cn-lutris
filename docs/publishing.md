# 发布与维护流程

## 发布到 lutris.net

1. 目标游戏条目：`https://lutris.net/games/arknights-endfield/`
2. 提交安装脚本：
   - `slug`: `arknights-endfield-launcher-cn`（以站点实际分配为准）
   - `version`: `Launcher (CN)`
   - `runner`: `wine`
   - 脚本内容使用 `installers/arknights-endfield-launcher-cn.yml`
3. 提交前确认：
   - 国服入口 `launcher.hypergryph.com/...ta=endfield&channel=1&sub_channel=1` 可用；
   - 启动器路径是 `drive_c/Program Files/Hypergryph Launcher/Launcher.exe`；
   - notes 中包含“需要先安装 DW-Proton”、仓库链接，以及“Linux 非官方支持”的说明；
   - credits 标注基于国际版 `arknights-endfield-launcher`。
4. 在真实环境用 `dwproton install` + `endfield-cn install` 跑通后再发布/更新，并在 `docs/compatibility-matrix.md` 记录结果。

## 更新实测基线

1. 查看新版本：
   ```bash
   ./scripts/endfield-cn dwproton list-remote --limit 10
   ```
2. 显式安装候选版本（不影响已有版本）：
   ```bash
   ./scripts/endfield-cn dwproton install <tag> --target flatpak
   ./scripts/endfield-cn dwproton use <tag>
   ```
3. 按 `docs/compatibility-matrix.md` 的冒烟测试清单实测，并用 `snapshot` / `logs` 留存记录。
4. 更新 `versions.env` 中的 `DWPROTON_TESTED` 与 `DWPROTON_TESTED_SHA512`（SHA512 来自上游 `.sha512sum`，并核对锁定值）。
5. 在矩阵中新增一行，更新 README 状态。
6. 运行本地校验并提交：
   ```bash
   python3 -m py_compile scripts/endfield-cn tests/test_cli.py
   python3 -m unittest discover -s tests -v
   ```
7. 若国服下载入口或安装路径发生变化，同步更新：
   - `installers/arknights-endfield-launcher-cn.yml`
   - `templates/installer-pinned.yml.tmpl`
   - `scripts/endfield-cn` 中的 `LAUNCHER_ENDPOINT` / 路径常量 / 测试
   - lutris.net 上的安装脚本。

## 注意事项

- 默认锁定已验证版本；`latest` 只用于显式测试，不应直接提交为基线。
- 保留历史 DW-Proton 版本以便回退，不在脚本中自动删除旧 runner。
- 不把官方安装包、游戏文件或 DW-Proton 二进制提交到仓库；只记录版本、SHA512 和官方 URL。
- 不在自动化中处理账号登录或绕过官方启动器校验。
