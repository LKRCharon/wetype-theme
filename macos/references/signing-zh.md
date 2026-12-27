# 在自己的 Mac 上签名

改色会改变腾讯签名保护的文件。以 702 为例，在官方副本中仅替换 Assets.car 的颜色，系统验签就会失败。工具用你在本机持有的签名身份重新签署副本，系统会把它视为由你签名的软件。部分有安全限制的应用可能无法使用改色版。

**只想看效果**可以直接打开 [主题预览](theme-picker.html)，无需证书。要安装改色版，请按下列步骤操作。通常使用个人 Apple 账户的 Personal Team 即可进行本机开发测试，无需为此购买开发者计划。此流程不提供腾讯签名、分发许可或公证。

## 1. 先查有没有可用的证书

在“终端”运行以下命令。它们只读取当前状态。

```bash
xcrun --find clang
security find-identity -v -p codesigning
```

- 第一条输出 clang 的路径，第二条列出了有效的 `Apple Development: …` 身份，就可以直接跳到第 3 步。已有证书且工具可用时，平时换色无需打开 Xcode。
- 找不到 clang 时，运行 `xcode-select --install` 安装命令行工具，或安装完整版 Xcode。命令行工具本身不会创建开发证书。
- 如果出现 `0 valid identities found`，或列表中只有其他类型的证书，请继续第 2 步。

## 2. 第一次创建 Apple Development 身份

1. 从 [Mac App Store](https://apps.apple.com/app/xcode/id497799835) 安装 Xcode。系统版本较旧时，可查阅 [Xcode 兼容表](https://developer.apple.com/support/xcode/) 并从 [Apple 下载页](https://developer.apple.com/download/all/) 获取兼容版本。打开一次，完成许可和必要组件安装。
2. 在 **Xcode → Settings → Accounts / Apple Accounts** 登录自己的 Apple 账户。选择账户及自己的 Personal Team，点 **Manage Certificates… → + → Apple Development**。不同版本的菜单名称略有差别。
3. 回到终端重新运行 `security find-identity -v -p codesigning`。看到有效身份即可继续。只在 Xcode 中看到证书名称还不够。
4. 如果没有可用身份，在“钥匙串访问”打开“登录 → 我的证书”，展开 Apple Development 条目。下面应有对应私钥。单独下载的 .cer 没有私钥。如果证书来自另一台自己的 Mac，可从原机导出含私钥的加密 .p12 后在本机导入，或者在本机新建开发身份。请勿随意撤销其他设备或团队正在使用的证书。
5. 仍无法创建时，在 Xcode 新建临时 macOS App，填写唯一的 Bundle Identifier，在 Signing & Capabilities 勾选 Automatically manage signing，选择自己的 Team 和 My Mac，按 Command-B 构建后再查一次。自动签名可能创建新的密钥对，无法找回已丢失的旧私钥。

## 3. 把证书交给 CLI 选择

回到 [安装说明](../README.md) 先准备同版本的腾讯官方副本。如果只有一个有效签名身份且它是 Apple Development，直接运行 README 中的 configure 即可。

有多个身份时，选择 Apple Development 所在行前面的 **40 位十六进制 SHA-1**。下面命令中的路径和指纹都要替换为你的实际值。

```bash
~/.local/bin/wetype-theme configure --official "/实际路径/WeType.app" \
  --identity "替换为40位证书指纹" --lang zh
~/.local/bin/wetype-theme doctor --lang zh
```

CLI 从证书读取 Team ID。姓名后的括号内容不能直接当作 Team ID。配置文件保存路径、证书指纹和团队标识，私钥由钥匙串管理。请勿在 Issue 中上传密钥、.p12、密码或未打码的证书列表。

## 4. 先验证签名，再决定是否安装

```bash
~/.local/bin/wetype-theme build macBlue --lang zh
```

这一步在副本上构建和验签，首次使用时钥匙串可能询问是否允许 codesign 使用私钥。核对请求方后按系统提示操作。构建成功后运行 `apply macBlue --lang zh` 会复用验证通过的缓存。安装时的 sudo 密码用于替换系统输入法，通常是本机管理员登录密码，输入时终端不显示字符。Apple 账户密码只在 Apple 的登录界面使用。

| 遇到的问题 | 下一步 |
| --- | --- |
| 证书存在但签名身份无效 | 检查证书是否过期、登录钥匙串是否解锁、证书下是否有私钥。更新证书后用新的指纹重新 configure。 |
| 找不到上次配置的官方包 | 若系统中是已支持的腾讯原版且已完成首次配置，可运行 `wetype-theme sync`。若已改色，先找回同版本官方副本。 |
| 签名通过，但 Control-Space 切不回来 | 执行 `wetype-theme tis-check --lang zh`，按引导恢复输入源。签名成功无法证明键盘切换正常。 |
| 不再需要本地签名版 | 恢复已核验的腾讯原版备份，或从官方渠道重装。选择 wechatGreen 只恢复配色。 |

[Apple 证书管理说明](https://developer.apple.com/documentation/xcode/distributing-your-app-to-registered-devices) · [英文技术说明](xcode-signing.md) · [安装与回滚](installation-and-troubleshooting.md)
