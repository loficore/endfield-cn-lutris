# endfield-cn-lutris

《明日方舟：终末地》国服官服（鹰角启动器）在 Linux / Lutris 下的安装脚本与兼容性维护工具。

> 非官方项目，与鹰角网络无关。当前仓库处于初始化阶段，脚本与文档将按设计逐步落地。

## 范围

- 仅支持国服官服（`channel=1, sub_channel=1`）。
- 通过官方鹰角启动器安装、更新和启动游戏。
- 使用 DW-Proton 作为 Wine runner。
- 不覆盖 Steam 版、B 服，也不绕过官方启动器的父进程校验。

## 计划结构

```text
installers/    # 可提交 lutris.net 的 Lutris 安装脚本
scripts/       # endfield-cn CLI（Python 3 标准库）
templates/     # 锁定 DW-Proton 版本的安装脚本模板
docs/          # 兼容性矩阵、故障排查、发布流程
versions.env   # 已实测版本锁定表
```

## 设计要点

- 默认锁定已验证的 DW-Proton 版本，新旧版本可共存并回退。
- Lutris 安装脚本使用国服官方启动器入口，启动器路径为 `Hypergryph Launcher/Launcher.exe`。
- 配套 CLI 计划提供 `doctor`、`dwproton`、`render`、`install`、`snapshot`、`logs` 等能力。
- 用兼容性矩阵记录“系统 / 驱动 / DW-Proton / 启动器 / 游戏版本 / 结果”，便于社区复现问题。

## 状态

- [x] 初始化仓库
- [ ] 国服 Lutris 安装脚本
- [ ] `endfield-cn` CLI
- [ ] 文档与兼容性矩阵
- [ ] 本机与 lutris.net 实测
