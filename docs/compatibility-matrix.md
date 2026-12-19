# 兼容性矩阵

只记录**实际运行验证过**的组合；未验证的内容放到“待验证”区，不要写成结论。

## 当前锁定基线

| 项目 | 版本 |
|---|---|
| 服务器 | 国服官服（`channel=1, sub_channel=1`） |
| DW-Proton | `dwproton-11.0-19`（Lutris runner：`dwproton-11.0-19-x86_64`） |
| 鹰角启动器 | `1.7.4.1704` |
| 国服游戏包 | `1.7.2` |

> 以上来自 `versions.env` 与官方接口查询时间 2026-12-18；状态：**尚未在本机完成安装启动实测**。

## 已验证记录

| 日期 | 系统 / 内核 | 会话 | GPU / 驱动 / Vulkan | Lutris | DW-Proton | 启动器 / 游戏 | 前缀状态 | 结果 | 备注 |
|---|---|---|---|---|---|---|---|---|---|
| （待填写） | | | | | | | | | |

### 结果填写约定

冒烟测试包含以下检查项，全部通过才把 `DWPROTON_TESTED` 作为“锁定基线”：

1. `endfield-cn doctor` 无 `FAIL`；
2. 全新前缀可完成鹰角启动器安装（`Hypergryph Launcher/Launcher.exe` 存在）；
3. 启动器中文显示正常，可打开登录界面；
4. 可登录国服账号并下载/更新游戏本体（`games/Endfield Game/Endfield.exe` 存在）；
5. 通过启动器成功进入游戏标题界面并运行至少 10 分钟；
6. 退出后可通过 Lutris 再次启动；
7. 大版本更新后可通过启动器完成更新（如适用）。

记录时请附上用 `endfield-cn logs` 生成的脱敏归档（自行检查隐私后），或 `endfield-cn doctor --json` 输出。

## 待验证 / 已知问题

- 国服启动器安装完成后 Lutris 是否会自动识别 `dwproton-*`，以及 Flatpak Lutris 内 `umu-run` 的可用性；
- ~~`winetricks corefonts` 是否为国服启动器必需~~：实测 Flatpak Lutris 下 winetricks 任务因缺少 D3D Extras 运行时失败，已从脚本移除；需后续确认启动器字体显示正常；
- 游戏 1.6+ 版本 ACE 反作弊与不同 DW-Proton 版本的组合；
- Wayland 会话下窗口/输入法与启动器界面的表现；
- 使用 `--mirror` 通过 GitHub 代理前缀下载的可用性。

## 如何提交记录

通过 GitHub Issue 模板“兼容性报告”提交，或直接提 PR 在“已验证记录”表格追加一行。请勿上传游戏本体、官方安装包、DW-Proton 二进制或未脱敏的账号信息。
