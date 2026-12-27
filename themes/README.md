# 设计与投稿

[下载离线配色器](https://github.com/LKRCharon/wetype-theme/releases/download/mac-v0.5.0/wetype-theme-picker.html) · [打开配色 Issue](https://github.com/LKRCharon/wetype-theme/issues/new?template=theme.yml)

下载 HTML 后用浏览器打开。Mac 包里是 `references/theme-picker.html`，Windows 包里是 `themes/theme-picker.html`。解压包里的 HTML 须与同目录的 JS 放在一起。

1. 点击预设，比较两排小字号候选栏。建议分别在白底文档、暗色编辑器、彩色网页上观察选中项、序号和邻近文字。
2. 展开「自定义配色与投稿」，输入新的英文 ID，调整五个语义色。预览器会提示哪些颜色需要调亮或调暗。颜色检查通过后可下载 JSON。
3. 点击「前往 GitHub 投稿」，检查表单里的 JSON。若浏览器或 GitHub 未预填，复制下方文本或上传 JSON。补充使用场景及验证信息，再自行提交。投稿是公开的，截图请使用示例文字。
4. 维护者复核后才会收录到发行版。预览不会更改系统，也不会自动安装投稿附件。不要提交补丁、签名、可执行程序或词库。

## 一份色卡，两端映射

| 语义 | 字段 | 微信绿 | Mac Blue | Rose Pink |
|---|---|---|---|---|
| 主色 | primary | #00B176 | #007AFF | #D92D70 |
| 强调色 | accent | #23C891 | #007AFF | #D92D70 |
| 深色强调 | darkAccent | #00A86F | #0051D5 | #B71D56 |
| 高亮色 | highlight | #2AE59F | #64D2FF | #FFA9CA |
| 浅色背景 | paleBackground | #E8F7F0 | #EAF3FF | #FFF0F5 |

例如下面这份投稿可以直接交给维护工具。主色负责选中的文字底色，强调色可独立用于控件。高亮色用于预览渐变，浅色背景用于弱化区域。

```json
{"id":"oceanMist","primary":"#245FD1","accent":"#0068C9","darkAccent":"#2563EB","highlight":"#93C5FD","paleBackground":"#EFF6FF"}
```

自动模式在 sRGB 中混合主色与高亮色得到中间色，主色向黑色混合 30% 得到渐变末端，语音起点按原生通道约束生成。手动模式可独立覆盖。Mac 默认从深色强调派生深色候选，微信绿保留 #00D48E 的特殊候选档。Windows 仅映射前三个已确认的绿色位置，高亮与淡底暂不绘制。

## 选色依据

[Tailwind CSS](https://tailwindcss.com/docs/colors) 的 11 档明度提供色系参考。[Radix Colors](https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale) 区分实色背景和文本用途。[IBM Carbon](https://carbondesignsystem.com/elements/color/overview/) 的中性灰分层适合降低大面积色彩干扰。这里按输入法的白字、小字号和紧邻的候选项重新取色。主色集中在当前候选，渐变用于预览、语音和按钮。

| 主题 ID | 色系 | 主色 | 深色档 | 白字对比度（主色 / 深色） |
|---|---|---|---|---|
| `inkBlue` | 墨蓝 | `#245FD1` | `#2563EB` | 5.78 / 5.17 |
| `lakeCyan` | 湖青 | `#0369A1` | `#0C719E` | 5.93 / 5.42 |
| `pineTeal` | 松石绿 | `#0F766E` | `#087D73` | 5.47 / 5.01 |
| `irisViolet` | 鸢尾紫 | `#7C4BCB` | `#8050CF` | 5.64 / 5.29 |
| `burntAmber` | 琥珀橙 | `#A14C0C` | `#B45309` | 5.91 / 5.02 |
| `clayRed` | 陶红 | `#C33552` | `#BC3850` | 5.31 / 5.50 |
| `slateGray` | 岩灰 | `#52657D` | `#586981` | 5.97 / 5.60 |

两档均按白字至少 4.5∶1、色块对 #151515 至少 3∶1 筛选，留意部分 Mac 表面会沿用主色。前者参考 [WCAG 普通文本对比度](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)，后者是本项目的区分度目标。对比度按照未取整的 sRGB 相对亮度计算。按钮采用主色到更深一档，保留可读性。旧 macBlue、rosePink、wechatGreen 保留原设计，预览器会对投稿另行检查。系统动态强调色、宿主背景、字体抗锯齿和 Windows 原始文字颜色均可能改变实际效果。这里的测量仅针对色卡。

## 维护者导入

从 Issue 保存纯 JSON（最多 2 KiB），在独立源码目录用 Python 3 校验，然后按需加入色卡。新版只需 id 和下表五个语义色。bright、deep、voiceStart 可选。旧版七色 JSON 仍可导入，旧主色同时作为强调色。语音起点红通道受 Mac 实现限制，只接受 00 或 FF。维护工具会补齐渐变。平台适配器负责生成原生颜色和指令。

```bash
python3 tools/add_theme.py example.json
python3 tools/add_theme.py example.json --write
git diff -- themes/theme-palettes.js
```

审核差异，在目标版本副本验证。Mac CLI 从共享文件读取，Windows 需重新构建。不要在已签名包中直接修改。检查亮暗候选、按钮、图标、语音波纹及旧主题回归。参阅 [Mac 贡献说明](../macos/Contribution.md) 和 [双平台发布流程](../RELEASING.md)。
