# WeType Theme

在 macOS 上为微信输入法切换蓝色、玫瑰粉或原版绿色。命令行工具可单独运行，无需安装 Codex、AI Skill 或其他项目，也不调用模型。

支持微信输入法 2.2.3（657）、3.0.1（684）、3.0.2（689）、3.0.3（697）、3.0.4（702）。697 和 702 还支持设置页控件及「1 微信」预览的配色。旧版部分设置控件可能保留绿色。

## Windows 适配中

目前仅支持只读排查，尚无经过验证的 Windows 改色版本。预览可直接用浏览器打开仓库中的 `references/theme-picker.html`。以下检查需要下载本分支完整源码和 64 位 Python 3.12 或以上版本。请在源码根目录打开 PowerShell。检查不需要申请签名证书。可先尝试自动查找安装目录，同时记录程序版本与当前签名状态。

```powershell
.\scripts\inspect-wetype.ps1 | Out-File -Encoding utf8 wetype-report.json
```

未找到时可给脚本传入 `-InstallDir "D:\WeTypeCopy"`。若系统不允许执行脚本，可直接用下面的 Python 命令，仅检查颜色与架构等文件信息。将示例路径替换为干净的微信输入法程序目录副本。不要选择用户数据目录、词库或整个磁盘。

```powershell
py -3.12 scripts/wetype_windows.py "D:\WeTypeCopy" | Out-File -Encoding utf8 wetype-report.json
```

报告包含相对文件名、SHA-256、PE 架构和每种颜色编码的前 16 个匹配位置。工具跳过链接、目录联接和超过 512 MiB 的文件。退出码 1 表示读取不完整或未识别到 Windows 程序。分享前检查文件名，并注明「关于」里的版本号。颜色命中仅供定位，不能直接用于替换。无命中也可能是资源压缩或 Windows 采用了其他色值。

维护者可运行 `py -3.12 scripts/test_wetype_windows.py` 检查合成样本。以下安装和签名步骤仅适用于 macOS。

## 先检查签名条件

**安装改色版需要本机签名。** 微信输入法的颜色资源也受签名保护。请先运行下面两条只读命令。

```bash
xcrun --find clang
security find-identity -v -p codesigning
```

如果 clang 可用且有有效的 Apple Development 身份，可以直接安装。若显示 `0 valid identities found`，请先看 **[中文签名指南](references/signing-zh.md)**，其中包括 Xcode 申请证书、私钥缺失、多个身份的选择以及证书过期后的处理。已有可用身份时无需每次打开 Xcode。只看主题预览无需签名。

## 首次安装

请先从官方渠道安装支持的微信输入法。改色版使用你自己的签名，部分有安全限制的应用可能不接受。

1. [下载命令行工具 v0.3.18](https://github.com/LKRCharon/wetype-theme/releases/download/v0.3.18/wetype-theme-v0.3.18.zip)，解压后将整个 `wetype-theme` 文件夹放到个人主目录。保留此目录，快捷命令会链接到这里。
2. 在终端运行以下命令。示例从已安装的官方版本创建副本，若目标已存在，先确认它是同版本原包。已有改色版的用户请使用之前保存的同版本官方原包。

```bash
cd ~/wetype-theme
/bin/bash scripts/wetype-theme install-cli
mkdir -p "$HOME/Library/Application Support/WeTypeCustomization"
official="$HOME/Library/Application Support/WeTypeCustomization/official-first.app"
if [ ! -e "$official" ]; then
  cp -cRp "/Library/Input Methods/WeType.app" "$official"
fi
~/.local/bin/wetype-theme configure --official "$official" --lang zh
~/.local/bin/wetype-theme doctor --lang zh
```

如果有多个证书，参阅[配置说明](references/cli.md)。想先验证签名而不替换输入法，可运行 `~/.local/bin/wetype-theme build macBlue --lang zh`。

## 从 kairong-skills 迁移

已配置过的用户请保留原来的配置、官方包、缓存和备份。解压新版到 `~/wetype-theme` 后，先检查旧链接。仅当它指向旧版 WeType 脚本时，执行下面的迁移。已有普通文件不会被覆盖。

```bash
ls -l ~/.local/bin/wetype-theme
if [ -x "$HOME/wetype-theme/scripts/wetype-theme" ] && [ -L "$HOME/.local/bin/wetype-theme" ]; then
  case "$(readlink "$HOME/.local/bin/wetype-theme")" in
    */wetype-macos-customization/scripts/wetype-theme)
      ln -sfn "$HOME/wetype-theme/scripts/wetype-theme" "$HOME/.local/bin/wetype-theme" ;;
  esac
fi
~/.local/bin/wetype-theme doctor --lang zh
```

## 换色与更新

先用 [HTML 预览器](references/theme-picker.html) 比较色卡。下面以蓝色为例，第一条只预览计划，第二条会备份并替换输入法，按终端提示输入管理员密码。

```bash
~/.local/bin/wetype-theme plan macBlue --lang zh
~/.local/bin/wetype-theme apply macBlue --lang zh
```

可将 `macBlue` 换成 `rosePink` 或 `wechatGreen`。绿色主题仍使用本地签名。要恢复腾讯签名，请恢复已验证的官方备份或重新安装官方版本。省略 `--lang zh` 默认输出英文。

微信输入法官方更新后，先确认工具已支持该版本，再直接运行 `apply`。它会自动导入新版官方包并沿用签名配置。只想导入时用 `sync`。未知版本会停止安装。更新工具时将新版解压到原目录位置，保留原来的命令路径。

安装后请确认实际颜色，并按 Control-Space 双向切换。如果无法切回微信输入法，运行以下命令，按引导保留 ABC、移除并重新添加微信输入法，然后选中它。

```bash
~/.local/bin/wetype-theme tis-check --lang zh
```

[检查、恢复与回滚](references/installation-and-troubleshooting.md) · [完整命令说明](references/cli.md)


## 维护与贡献

[主题贡献说明](Contribution.md) · [版本适配](MAINTAINING.md) · [报告问题](https://github.com/LKRCharon/wetype-theme/issues)

本项目从 [kairong-skills](https://github.com/LKRCharon/kairong-skills/tree/84bad97/skills/wetype-macos-customization) 拆出。感谢 [Kayee0303](https://github.com/LKRCharon/kairong-skills/pull/1) 贡献玫瑰粉主题和 689 支持。项目只发布工具和文档，不包含腾讯程序、用户词库或签名私钥。
