---
title: "IIC-OSIC-MCP"
date: 2026-12-10
description: "一个 MCP 服务器和一组智能体技能，让 AI 助手在 IIC-OSIC-TOOLS 容器中，用开源 EDA 工具和开源 PDK 完成模拟、数字和混合信号芯片设计的完整流程。"
status: "Active"
featured: true
weight: 1
original: en
tech: ["MCP", "Python", "Docker", "IIC-OSIC-TOOLS", "LibreLane", "ngspice", "magic", "sky130 · gf180 · IHP"]
links:
  - name: 项目主页
    url: "/projects/iic-osic-mcp/page-zh.html"
    icon: link
  - name: GitHub
    url: "https://github.com/AuroralDiffraction/IIC-OSIC-MCP"
    icon: github
cover:
  image: "cover.jpg"
  alt: "IIC-OSIC-MCP 横幅：由 AI 智能体设计的 UART 芯片版图，以及设计流程和支持的 PDK"
---

IIC-OSIC-MCP 让支持 Model Context Protocol 的 AI 助手（Claude、Cursor、VS Code Copilot、Codex、
Gemini CLI 等）直接连接 [IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS)。这是奥地利林茨
大学（JKU）维护的 Docker 镜像，集成了开源芯片设计工具和开源 PDK。连接之后，智能体可以在你自己的容器里
编写 RTL 和原理图、仿真、版图、验证，并撰写设计报告。一行命令即可安装：

```bash
curl -fsSL https://raw.githubusercontent.com/AuroralDiffraction/IIC-OSIC-MCP/main/install/install.sh | bash
```

示例设计全部由 AI 智能体完成到签核：一个用 LibreLane 从 RTL 实现到无错误 GDS 的 UART，以及两个
sky130 运算跨导放大器（OTA），从 gm/Id 尺寸设计一直到 RC 寄生提取后的验证。每个示例都附有一份 IEEE
格式的报告。

**[打开项目主页 →](/projects/iic-osic-mcp/page-zh.html)**，查看安装方式（一行命令、分步安装、其他 AI 工具）和示例；源代码和报告见 [GitHub](https://github.com/AuroralDiffraction/IIC-OSIC-MCP)。

![全差分套筒式共源共栅 OTA 的脚本化 magic 版图（82.5 × 80.9 µm，DRC 0，LVS 一致）](tele_layout.jpg)

![折叠式共源共栅运放：开环响应，原理图与 RC 寄生提取后对比（A0 76.1 dB，GBW 48.6 MHz）](fc_bode.png)

![UART：自检测试平台中的发送帧（RTL 与门级仿真均通过 152/152 项检查）](uart_wave.png)
