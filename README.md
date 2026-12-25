# WeType Theme

在 macOS 上为微信输入法切换蓝色、玫瑰粉或原版绿色。命令行工具可单独运行，无需安装 Codex、AI Skill 或其他项目，也不调用模型。

支持微信输入法 2.2.3（657）、3.0.1（684）、3.0.2（689）、3.0.3（697）、3.0.4（702）。697 和 702 还支持设置页控件及「1 微信」预览的配色。旧版部分设置控件可能保留绿色。

## 首次安装

准备腾讯官方安装的微信输入法、macOS 命令行开发工具和可用的 Apple Development 签名证书及私钥。首次申请证书可参考[签名指南](references/xcode-signing.md)。工具会对本机副本重新签名。修改后的输入法使用你的签名，部分有安全限制的应用可能不接受。

1. [下载命令行工具 v0.3.17](https://github.com/LKRCharon/kairong-skills/releases/download/wetype-theme-v0.3.17/wetype-theme-v0.3.17.zip)，解压后将整个 `wetype-theme` 文件夹放到个人主目录。保留此目录，快捷命令会链接到这里。
2. 在终端运行以下命令。示例从已安装的官方版本创建副本，目标路径须为空。已有改色版的用户请使用之前保存的同版本官方原包。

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

如果有多个证书，参阅[配置说明](references/cli.md)。已有可用的 `wetype-theme` 命令时无需重复安装。旧快捷方式指向其他目录时，请先用 `ls -l ~/.local/bin/wetype-theme` 确认来源。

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
