# WeType Theme

微信输入法换色工具。按操作系统下载对应的 ZIP，无需 Codex 或 AI 服务。

| 平台 | 下载与文档 | 工作方式 |
| --- | --- | --- |
| macOS | [下载 Mac v0.5.0](https://github.com/LKRCharon/wetype-theme/releases/download/mac-v0.5.0/wetype-theme-mac-v0.5.0.zip) · [安装说明](macos/README.md) · [本地签名](macos/references/signing-zh.md) | 在官方副本上换色并重新签名，支持 657、684、689、697、702 |
| Windows 11 x64 | [下载 Win v0.1.0-alpha.3](https://github.com/LKRCharon/wetype-theme/releases/download/win-v0.1.0-alpha.3/wetype-theme-win-v0.1.0-alpha.3.zip) · [使用说明](windows/README.md) | 实验性候选窗覆盖，默认跟随系统强调色。尚未通过真实微信输入法验证 |

macOS 用户完成首次配置后运行 `wetype-theme apply macBlue --lang zh`。从 kairong-skills 迁移的用户请先看[旧命令迁移](macos/README.md#从-kairong-skills-迁移)。

Windows 用户解压后运行 `wetype-theme.exe`。关闭就恢复原色。无需管理员权限。窗口不可读取时可能没有换色效果。Windows 版只处理候选窗，未实现设置页换色。

## 配色与投稿

[下载独立 HTML 配色器](https://github.com/LKRCharon/wetype-theme/releases/download/mac-v0.5.0/wetype-theme-picker.html) · [查看色卡和对比度](themes/README.md) · [提交配色 Issue](https://github.com/LKRCharon/wetype-theme/issues/new?template=theme.yml)

提供 10 款预设。喜欢蓝色且常用小字号，可以试试 `inkBlue`。更低调可选 `slateGray`，暖色可选 `burntAmber`。在预览器里调整五个语义色、导出 JSON，或通过 GitHub 提交审核。新配色通过审核后才会进入发行版。

## 从 kairong-skills 迁移

[详细步骤](macos/README.md#从-kairong-skills-迁移)保留原来的签名配置、官方包和回滚备份。已安装独立版的用户可以按原目录结构更新 Mac ZIP。

## 维护

- [macOS 适配](macos/MAINTAINING.md) · [主题贡献](macos/Contribution.md) · [独立发布流程](RELEASING.md)
- 两端读取 [共享色卡](themes/theme-palettes.js)。下载后可离线打开 themes/theme-picker.html，设置页预览针对 macOS。
- 感谢 [Kayee0303](https://github.com/LKRCharon/kairong-skills/pull/1) 贡献玫瑰粉主题和 Mac 689 支持。Windows 版灵感来自 [Emmm1853/WeTypeAccentFollower](https://github.com/Emmm1853/WeTypeAccentFollower)，采用独立实现。
