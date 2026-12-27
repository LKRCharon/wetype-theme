# WeType Theme for Windows · 实验版

适用于 Windows 11 x64 的候选窗换色实验。下载 [Windows ZIP](https://github.com/LKRCharon/wetype-theme/releases/download/win-v0.1.0-alpha.3/wetype-theme-win-v0.1.0-alpha.3.zip)，解压后双击 `wetype-theme.exe`。保持控制台打开，切换到微信输入法并输入拼音。默认跟随 Windows「设置 → 个性化 → 颜色」中的强调色，约两秒刷新一次。

**尚未验证真实微信输入法版本。** Windows CI 使用模拟候选窗。程序未签名，不要求管理员权限，不注册登录任务。若系统或组织策略阻止运行，请保留现有安全设置。

## 选择主题

运行 `.\wetype-theme.exe --help` 查看所有 ID。新增 inkBlue、lakeCyan、pineTeal、irisViolet、burntAmber、clayRed、slateGray。固定主题分别把 #00B176、#23C891、#00A86F 映射到主色、强调色和深色强调。实际是否匹配取决于渲染结果。打开 themes/theme-picker.html 可自定义和[投稿](https://github.com/LKRCharon/wetype-theme/issues/new?template=theme.yml)。

在解压目录中用 PowerShell 运行以下任意一条。切换前请先关闭上一实例。

```powershell
.\wetype-theme.exe systemAccent
.\wetype-theme.exe macBlue
.\wetype-theme.exe rosePink
```

关闭控制台或按 Ctrl+C 即可恢复原色。没有运行实例时，`wechatGreen` 只提示使用原色并退出。无需安装服务，删除解压目录即可卸载。工具不修改系统强调色、词库、安装文件、微信输入法进程内存或设置页。预览器中的设置页等示意仅适用于 Mac。

## 系统强调色

systemAccent 每两秒读取系统强调色，保留原色作为 accent。若颜色过亮或过暗，候选主色与深色档会沿原色向黑或白微调，使白字对比度至少为 4.5∶1，色块对 #151515 至少为 3∶1。高亮和浅色背景分别从主色向白色混合 44% 和 92%，暂未应用到其他控件。Windows 实际文字由微信输入法绘制，不保证为白色。Mac 暂不支持动态跟随。

## 工作方式与限制

- 仅检查同一登录会话中的 wetype_renderer.exe，读取文件签名并核对发布者。签名验证可能由 Windows 进行在线证书检查。无法验证时跳过该实例。
- 通过 PrintWindow 请求符合尺寸条件的横向窗口图像，在内存中把匹配三种绿色的像素转成点击穿透的色块。窗口画面可能含候选词，只在本机内存处理，不写入文件、不上传。不会采集整个桌面。
- 通过窗口尺寸、位置和颜色判断候选栏，不能保证识别准确。其他同色元素也可能被覆盖。反锯齿边缘可能留绿，拖动、切换应用时可能短暂错位。只处理一个可见窗口。高权限、隔离或 GPU 渲染窗口可能拒绝取图或返回空白，届时保持原样。输入法无响应时，取图也可能阻塞，请关闭本工具。
- 若无变化，先确认控制台出现 Verified WeType renderer，再测试记事本里的浅色和深色候选窗。可在 [Issues](https://github.com/LKRCharon/wetype-theme/issues) 提供 Windows 版本、输入法版本、缩放比例和现象。请勿提供真实输入内容、词库或证书私钥。

## 来源与开发

功能灵感及三种公开颜色值来自 [Emmm1853/WeTypeAccentFollower v1.0.1](https://github.com/Emmm1853/WeTypeAccentFollower/tree/v1.0.1)。上游使用高权限计划任务和进程内存修改。本项目独立实现窗口覆盖，不包含上游执行脚本，也不沿用其兼容性声明。

在完整源码仓库根目录，用 Windows PowerShell 运行 `./windows/build.ps1`，使用系统 .NET Framework 4.x 编译器构建并测试。产物为 `dist/wetype-theme.exe`。
