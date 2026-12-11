---
title: "IIC-OSIC-MCP：让 AI 智能体用开源 EDA 设计芯片"
date: 2026-12-11
description: "一个 MCP 服务器和一组智能体技能，让 AI 助手在 IIC-OSIC-TOOLS（集成六个开源 PDK 的开源 EDA 容器）中完成完整的模拟和数字芯片设计流程，并把结果写成 IEEE 格式的报告。"
tags: ["mcp", "ai", "eda", "analog", "digital", "open-source"]
toc: false
original: en
cover:
  image: "cover.jpg"
  alt: "由 AI 智能体设计并完成签核的 UART 芯片版图，以封装芯片的形式呈现"
---

IIC-OSIC-MCP 把 AI 助手连接到你本机上一个完整的开源芯片设计实验室，让智能体能够独立地把一个设计从设计规格一直做到通过验证的版图。

<!--more-->

## 亮点

- **开源 EDA 打包在一个 Docker 容器里。** 项目基于奥地利林茨大学 JKU 的
  [IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS)，它把开源芯片设计工具打包成一个可在
  Windows、macOS 和 Linux 上运行的镜像。一行命令即可安装。
- **集成六个开源 PDK：** sky130A、gf180mcuD、ihp-sg13g2、ihp-sg13cmos5l、ics55 和 asap7，每次工具调用都可以切换。
- **用于智能体芯片设计的 MCP 服务器和技能。** MCP 服务器让任何支持 MCP 的 AI 助手（Claude、Cursor、
  VS Code Copilot、Codex、Gemini CLI 等）在容器里拥有命令行、后台长任务和查看图像的能力；技能则提供经验：
  各 PDK 的设置方法，以及完整且经过调试的示例流程。
- **完整的模拟流程：**
  1. gm/Id 器件特性提取与尺寸设计（ngspice）
  2. 原理图输入（xschem）
  3. 仿真：交流、噪声、瞬态、PVT 工艺角、蒙特卡洛（ngspice）
  4. 版图（magic）
  5. DRC（magic）
  6. LVS（netgen）
  7. 寄生参数提取（magic）
  8. 后仿真（ngspice）与版图查看（KLayout）
- **完整的数字流程：**
  1. RTL（Verilog）与 lint 检查（Verilator）
  2. 自检仿真（Icarus Verilog）
  3. 综合（Yosys）
  4. 布局规划、布局、时钟树、布线（OpenROAD，通过 LibreLane）
  5. 多工艺角时序分析（OpenSTA）
  6. DRC（Magic、KLayout）、LVS（Netgen）
  7. 门级仿真（Icarus Verilog）与 GDS 渲染（KLayout）
- **IEEE 格式报告。** 流程结束时，智能体会撰写一份双栏 IEEE 格式报告，包含图表，且每个数字都与仿真数据核对过。
  仓库中收录了三份报告：一个从 RTL 实现到无错误 GDS 的 UART，以及两个完成 RC 寄生提取后验证的 sky130 OTA。

**代码、安装说明和示例报告：
[github.com/AuroralDiffraction/IIC-OSIC-MCP](https://github.com/AuroralDiffraction/IIC-OSIC-MCP)**
