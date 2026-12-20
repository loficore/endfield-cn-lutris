# 发布与维护流程

简体中文 | [English](publishing.en.md)

## 提交到 lutris.net

### 目标条目

- 目标游戏条目已存在：`https://lutris.net/games/arknights-endfield/`，不要新建重复游戏条目。
- 在现有条目下**新增国服安装脚本**，不要直接覆盖国际版的 `arknights-endfield-launcher`。

### 建议填写的表单字段

| 字段 | 建议值 |
|---|---|
| Version | `Launcher (CN)` |
| Runner | `wine` |
| Description | `Install Arknights: Endfield (China mainland official server) via the official Hypergryph launcher.` |
| Credits | `Based on arknights-endfield-launcher (https://lutris.net/games/arknights-endfield-launcher); maintained in loficore/endfield-cn-lutris` |

Notes 建议使用英文，便于审核与其他用户理解：

```text
Requires DW-Proton (tested with dwproton-11.0-19, Lutris runner directory dwproton-11.0-19-x86_64) and a fully initialized Lutris runtime (including D3D Extras).
On Flatpak Lutris, fully restart Lutris after an NVIDIA GL extension update before launching the game.
China mainland official server (channel=1, sub_channel=1) only. Linux is not officially supported.
Guide, diagnostics and compatibility matrix: https://github.com/loficore/endfield-cn-lutris
```

### 脚本正文

lutris.net 的网页表单通常把版本、说明、Runner 等元数据作为独立字段，脚本输入框只需要 `script:` 下的 YAML 正文（`files` / `game` / `installer`）。可从仓库文件生成可粘贴的正文：

```bash
python3 - <<'PY'
import yaml
data = yaml.safe_load(open("installers/arknights-endfield-launcher-cn.yml", encoding="utf-8"))
print(yaml.safe_dump(data["script"], allow_unicode=True, sort_keys=False))
PY
```

如果页面提示需要完整 YAML，则直接粘贴 `installers/arknights-endfield-launcher-cn.yml` 全文。

### 操作步骤

1. 登录 lutris.net 账号，打开 `https://lutris.net/games/arknights-endfield/`。
2. 在安装脚本列表下方点击 **Write a new installer**（不同站点版本的按钮位置/措辞可能不同；登录后若只看到 **Suggest changes**，可通过它说明要为国服新增安装器，或先联系 Lutris 管理员/论坛确认入口）。
3. 填写 Version / Runner / Description / Notes / Credits，并粘贴脚本正文。
4. 提交后，Lutris 的安装脚本需要 **moderator 审核** 才会公开；待审/草稿状态可以在游戏页展开安装脚本列表测试安装。
5. 审核通过后，在 `README.md`、`README.en.md` 和 `docs/compatibility-matrix.md` 标记 lutris.net 状态；如页面需要补充中文说明，优先把详细内容放在仓库文档中并链接过去。

### 提交前检查清单（对齐 Lutris 审核准则）

- [ ] `game.exe` 指向 `drive_c/Program Files/Hypergryph Launcher/Launcher.exe`，而不是 `Endfield.exe`（说明必须经由官方启动器以满足父进程校验并完成更新）；
- [ ] 使用 `win64` 前缀和 `$GAMEDIR`，不包含个人路径；
- [ ] 不包含 `winetricks`、不禁用 Lutris runtime、不在公开脚本中固定第三方 Wine 版本（DW-Proton 通过 notes + 本仓库工具管理）；
- [ ] 下载 URL 使用官方 `https://launcher.hypergryph.com/...` 域名与正确的 `referer`；
- [ ] 已在真实环境通过 `endfield-cn dwproton install` + `endfield-cn install` 跑通，并在 `docs/compatibility-matrix.md` 记录；
- [ ] Notes 提醒需要先安装 DW-Proton、Flatpak NVIDIA 扩展更新后需重启 Lutris，并链接本仓库；
- [ ] Credits 注明基于国际版 `arknights-endfield-launcher`。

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
5. 在兼容性矩阵中新增一行，更新中英文 README 状态。
6. 运行本地校验并提交：
   ```bash
   python3 -m py_compile scripts/endfield-cn tests/test_cli.py
   python3 -m unittest discover -s tests -v
   ```
7. 若国服下载入口或安装路径发生变化，同步更新：
   - `installers/arknights-endfield-launcher-cn.yml`
   - `templates/installer-pinned.yml.tmpl`
   - `scripts/endfield-cn` 中的 `LAUNCHER_ENDPOINT` / 路径常量 / 测试
   - `docs/compatibility-matrix.md` 与 `docs/compatibility-matrix.en.md`
   - lutris.net 上的安装脚本。

## 注意事项

- 默认锁定已验证版本；`latest` 只用于显式测试，不应直接提交为基线。
- 保留历史 DW-Proton 版本以便回退，不在脚本中自动删除旧 runner。
- 不把官方安装包、游戏文件或 DW-Proton 二进制提交到仓库；只记录版本、SHA512 和官方 URL。
- 不在自动化中处理账号登录或绕过官方启动器校验。
