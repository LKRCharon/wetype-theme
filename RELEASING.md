# 独立发布

只发布有变化的平台。使用 Python 3.10+ 在干净的仓库根目录打包，先更新对应平台的 README 链接。旧版 v0.3.18 及以前的无前缀标签均为 macOS。根 README 的下载按钮指向具体版本，不依赖 GitHub 全仓库的 latest。

## macOS

在 Mac 上运行以下命令。发布包会把共享色卡和预览器实体文件放回 references，保留旧安装目录结构。根目录 scripts 链接兼容旧版源码安装。

```bash
python3 -B -m unittest discover -s macos/tests
python3 tools/package.py mac 0.3.19
```

检查 ZIP 解压后的 scripts/wetype-theme list 和 plan，按 [维护文档](macos/MAINTAINING.md) 核对受影响的版本。发布标签用 `mac-v0.3.19`，只上传 `dist/wetype-theme-mac-v0.3.19.zip`。

## Windows

在 Windows x64 上从目标提交运行 `./windows/build.ps1`，或从该提交通过的 Windows overlay 工作流下载 wetype-win-x64 单一产物到 dist。核对运行记录、提交和源码，避免打包上次构建的 exe。

```bash
python3 tools/package.py win 0.1.0-alpha.1
```

发布标签用 `win-v0.1.0-alpha.1`，只上传 `dist/wetype-theme-win-v0.1.0-alpha.1.zip`。未通过真机验证时选择 Pre-release，写明测试范围。稳定版前需用真实微信输入法验证候选文本清晰、点击、切换、退出、缩放、浅深色和系统强调色变化。记录版本、渲染进程签名匹配、隔离应用及无法显示的情况。

## 共用色卡

修改 themes 时分别运行两端测试。Windows 在构建时读取所有预设的 primary、accent、darkAccent、highlight 和 paleBackground。打包时自动生成 dist/wetype-theme-picker.html，作为独立资产上传到对应的 Mac Release。macOS 的补丁还读取独立渐变与深色值。发布后比对 GitHub 资产 SHA-256 和本地压缩包。
