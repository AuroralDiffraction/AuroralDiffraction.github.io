---
title: "LithoView"
date: 2026-12-13
description: "理解工艺的 GDSII 查看器：由掩模推算出晶体管、阱和阱接触，再以俯视图、剖面图或三维视图显示芯片。"
status: "Active"
featured: true
weight: 2
original: en
tech: ["Rust", "wgpu", "egui", "three.js", "MCP", "GDSII", "sky130 · gf180 · IHP"]
links:
  - name: 在线示例
    url: "/projects/lithoview/uart_top.html"
    icon: link
  - name: GitHub
    url: "https://github.com/AuroralDiffraction/LithoView-GDS-Renderer"
    icon: github
  - name: 下载
    url: "https://github.com/AuroralDiffraction/LithoView-GDS-Renderer/releases"
    icon: link
cover:
  image: "cover.jpg"
  alt: "LithoView 显示一个 SKY130 UART：俯视图、沿切线剖开的三维视图，以及该切线处的剖面图"
---

GDSII 文件里只有掩模图形，没有器件。LithoView 把掩模与工艺层叠结合起来，推算出栅极、源极、漏极、阱和
阱接触，让接触孔落在它实际接触的材料上，再往上叠加各层金属。你可以俯视整个版图，沿任意直线剖开，或在三维
视图中浏览。

源代码和完整文档见 [GitHub](https://github.com/AuroralDiffraction/LithoView-GDS-Renderer)。

## 在线体验：SKY130 UART

这是一个完整的 UART，约 27 万个图形，由 LithoView 导出为单个 HTML 文件。它就是
[IIC-OSIC-MCP 项目中的 UART](/zh/projects/iic-osic-mcp/)，使用开源的 SKY130 PDK 设计。页面大小约
2.6 MB，需要支持 WebGL 的浏览器。

页面打开时处于半展开状态：各层金属在硅片上方分开悬浮，接触孔和通孔画成层与层之间淡灰色的连线。拖动
**Controls** 中的 **Explode** 滑块，可以把层叠合拢，或拉得更开。

{{< embed src="uart_top.html" height="min(720px, 70vh)" width="wide" title="SKY130 UART 版图的交互式三维展开视图" caption="拖动旋转，右键拖动平移，滚轮缩放；手机上用双指平移和缩放。Explode 滑块、剖面和图层设置在 **Controls** 中。查看器界面为英文。" >}}

### 同一个 UART 的芯片照片效果

LithoView 还能把版图渲染成芯片显微照片的样子：每层金属上方氧化层的薄膜干涉色，以及密集布线产生的衍射彩虹。
这个页面约 12 MB。

{{< embed src="uart_die.html" height="min(720px, 70vh)" width="wide" title="SKY130 UART 的真实感芯片照片" caption="拖动可转动芯片。**Angled**、**Front**、**Back** 切换视角，**Turn** 开始或停止旋转，**Colour** 调节薄膜颜色的浓淡，**Save PNG** 保存图片。" >}}

## 主要功能

- **三个联动视图。** 俯视图、三维视图和剖面图共用一条切线，切线可以是任意角度。
- **由掩模推算器件。** 沟道、源漏、阱接触和阱的计算方式与 LVS 规则文件相同。
- **高度由图层顺序决定。** 只需设置厚度，位置会自动得出，图层不会放错地方。
- **支持大型版图。** 每个单元只存储一次，以实例化方式绘制。在我的台式机（i7-14700KF）上，打开一个含 660 万个图形的 2 kB SRAM 约需 0.15 秒。
- **展开视图。** 把硅片上方的各层分开，每层放在带标注的平面上，便于看清金属如何层叠、通孔落在哪里。
- **真实感芯片照片。** 带薄膜干涉色和衍射效果，可导出为 PNG、旋转的 GIF 或交互式 HTML 页面。
- **多种导出格式。** 上面这样的交互式 HTML，GLB、OBJ 和 STL 模型，以及 PNG 或 SVG 图片。
- **命令行和 MCP 服务器。** 脚本和 AI 智能体无需显示器即可打开、查看和测量版图。

![半透明图层下的 SKY130 触发器](flipflop-3d.jpg "半透明图层下的 SKY130 触发器：绿色为 N+ 源漏，红色为多晶硅，黄色为接触孔，蓝色为金属 1")

## 导出你自己的版图

从 [Releases 页面](https://github.com/AuroralDiffraction/LithoView-GDS-Renderer/releases)下载 Windows、macOS
或 Linux 版本，然后运行：

```bash
lithoview export chip.gds -o chip.html                  # 交互式三维视图
lithoview export chip.gds -o chip.html --explode 0.5    # 打开时半展开
lithoview shot chip.gds -o chip_die.html                # 真实感芯片照片
```

导出的 HTML 可以离线使用，也可以放在任何静态网站上。文件中包含真实的版图几何数据，请只发布你有权公开的设计。

## 工艺与限制

{{< specs >}}
内置工艺 | SKY130、GF180MCU、IHP SG13G2、通用工艺
其他工艺 | Virtuoso、Innovus 或 KLayout 图层映射文件
输入格式 | GDSII（`.gds`、`.gds.gz`）
许可证 | Apache 2.0
{{< /specs >}}

图形按掩模绘制形状以垂直侧壁拉伸，不模拟侧墙、硅化物和光刻效应；部分阱和注入深度为典型值，并非代工厂数据。

## 另一个示例：套筒式共源共栅 OTA

作为对比，这是一个小型模拟模块：[IIC-OSIC-MCP 项目](/zh/projects/iic-osic-mcp/)中的全差分套筒式共源共栅 OTA，
用脚本驱动 magic 在 SKY130 上完成版图（84 × 81 µm，约 1.2 万个图形）。图形少，可以看清单个晶体管及其共源共栅管。

{{< embed src="tele_ota.html" height="min(720px, 70vh)" width="wide" title="SKY130 套筒式共源共栅 OTA 的交互式三维展开视图" caption="半展开的 OTA。Explode 滑块、剖面和图层设置在 **Controls** 中。" >}}

{{< embed src="tele_ota_die.html" height="min(720px, 70vh)" width="wide" title="SKY130 套筒式共源共栅 OTA 的真实感芯片照片" caption="同一个 OTA 的芯片照片效果。拖动可转动；**Back** 显示背面。" >}}
