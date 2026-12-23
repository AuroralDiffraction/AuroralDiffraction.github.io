---
title: "Image Analyzer Tool"
date: 2026-12-23
description: "用于查看图像传感器数据的 Windows 桌面工具：暗场校准、噪声测量、ISP 式图像处理流水线和高光谱工作区。"
status: "Active"
featured: true
weight: 3
original: en
tech: ["C++", "Qt 6", "CMake", "MATLAB .mat", "TIFF", "ENVI", "Hyperspectral"]
links:
  - name: GitHub
    url: "https://github.com/AuroralDiffraction/ImageAnalyzerTool"
    icon: github
  - name: 下载
    url: "https://github.com/AuroralDiffraction/ImageAnalyzerTool/releases"
    icon: link
cover:
  image: "cover.jpg"
  alt: "深色主题下的 Image Analyzer Tool：生成的电路板示例画面，场景帧、暗场帧和校准结果并排显示"
---

Image Analyzer Tool 用于打开传感器的原始图像序列，减去暗场帧并测量噪声。把 MATLAB `.mat` 文件，或一组 TIFF、PNG、JPEG
图像拖到面板上，就能看到图像、直方图和统计值，无需安装 MATLAB。

> [!NOTE]
> 截图中的画面均为计算机生成的示例，仅供演示：它们是渲染的场景，并加入了模拟的传感器噪声，不是照片，也不是真实传感器的数据。

源代码和完整文档见 [GitHub](https://github.com/AuroralDiffraction/ImageAnalyzerTool)。

## 暗场校准

左侧载入场景帧，中间载入暗场帧，右侧面板显示每一帧场景图像减去暗场帧均值的结果。

![三个面板分别显示场景帧、暗场帧和校准后的图像](calibration.jpg "减去暗场帧后，列条纹、热像素和右下角的辉光都被去除。画面为生成的示例，截图为英文界面。")

- **均值、标准差和噪声**显示在每个面板下方，单位为 DN。噪声是整个序列的 RMS 时域噪声，因此需要多于一帧。
- **视图联动。** 三幅图像同步缩放和平移，鼠标悬停可读取像素值。
- **单帧或均值。** 可以逐帧查看，也可以显示所有帧的平均。
- **导出。** 数据可存为 `.mat`，图像可存为 PNG，也可以把图像连同直方图和统计值一起复制到剪贴板。

如果只有一幅图像或一个序列，标签页也可以只显示单个面板。

![单幅图像占满标签页，下方是直方图和统计值](single.jpg "单图像模式。画面为生成的示例。")

## 图像处理流水线

每个面板都有独立的处理流水线，包含相机图像信号处理器（ISP）对单色数据所做的各个步骤。每一步是一个节点，可以启用或旁路；
默认全部关闭。

![启用了坏点校正、降噪和色调映射的处理流水线](pipeline.png "启用了三个步骤：坏点校正、降噪和色调映射。下方是所选步骤的设置。")

各步骤按以下顺序执行：

{{< specs >}}
黑电平 | 固定值或自动
坏点 | 邻域最小 / 最大值、中值阈值
坏行和坏列 | 整行 / 整列替换、去条纹
数字增益 | 手动或自动
降噪 | 双边滤波、引导滤波、非局部均值、中值滤波、高斯模糊
动态范围压缩 | 局部、对数曲线、伽马曲线
色调映射 | 九种方法，包括 CLAHE、平台直方图均衡和曝光融合
细节增强 | 基础层 / 细节层增强、多尺度
锐化 | 反锐化掩模、拉普拉斯
输出量化 | 8、6 或 4 位，可加抖动
{{< /specs >}}

**A/B** 会在图像上加一条分隔线，左侧为原图，右侧为处理后的图像。

![同一校准帧处理前后的 A/B 对比](ab.jpg "同一校准帧处理前（A）与处理后（B）：阴影中的书本和测试卡变得清晰可见。画面为生成的示例。")

## 高光谱工作区

0.5.0 版新增了高光谱工作区，面向带 4 × 4 法布里-珀罗滤光片马赛克的快照式传感器。它把原始马赛克图像转换成 16
个波段的数据立方体，并用于查看和分析光谱。

- **从马赛克到立方体。** 直接子采样、带波段配准的子采样，或全分辨率去马赛克（双线性或 PPID）。
- **校正。** 支持暗参考帧和白参考帧，以及根据传感器实测响应计算的光谱校正。
- **彩色重建。** 由 16 个波段和光谱响应重建 sRGB 图像。
- **光谱。** 点击像素或框选区域，即可绘制并保留其光谱。
- **分析。** 主成分、k 均值分类、光谱角匹配和波段公式，最多四个视图联动显示。
- **导出。** ENVI、`.mat` 或多页 TIFF。

## 试用

1. 从 [Releases 页面](https://github.com/AuroralDiffraction/ImageAnalyzerTool/releases)下载 zip，解压后运行 `ImageAnalyzerTool.exe`。请把它和同一文件夹中的其他文件放在一起。
2. 如需一组小的模拟测试帧，可从 [`examples` 文件夹](https://github.com/AuroralDiffraction/ImageAnalyzerTool/tree/main/examples)获取 `light_frames.mat` 和 `dark_frames.mat`。
3. 在右上角把标签页切换为三个面板，再把两个文件分别拖到对应的面板上。

界面默认为中文，可在**文件 → 设置…**（Ctrl+,）中切换为英文，重启后生效。程序没有数字签名，Windows
可能会弹出警告，点击**更多信息 → 仍要运行**即可。也可以从命令行打开文件：

```powershell
.\ImageAnalyzerTool.exe --light light_frames.mat --dark dark_frames.mat
```

## 格式与限制

{{< specs >}}
平台 | 64 位 Windows
图像输入 | `.mat`（`-v6`、`-v7`）、TIFF、PNG、JPEG
高光谱输入 | 原始马赛克图像、ENVI、`.mat` 立方体
界面 | 中文和英文，浅色和深色主题
{{< /specs >}}

- 暂不支持 MATLAB `-v7.3` 文件，请用 `-v7` 重新保存（每个变量最大 2 GB）。
- 多页 TIFF 只读取第一页。
- 彩色图像会转换为灰度。
