---
title: "IIC-OSIC-MCP: AI agents that design chips with open-source EDA"
date: 2026-12-11
description: "An MCP server and agent skills that let an AI assistant run full analog and digital IC design flows inside IIC-OSIC-TOOLS, the open-source EDA container with six open PDKs, and write up the results as IEEE-style reports."
tags: ["mcp", "ai", "eda", "analog", "digital", "open-source"]
toc: false
cover:
  image: "cover.jpg"
  alt: "A UART chip layout designed and signed off by an AI agent, drawn as a packaged chip"
---

IIC-OSIC-MCP connects an AI assistant to a complete open-source chip-design lab on your own machine,
so the agent can take a design from specification to a verified layout by itself.

<!--more-->

## Highlights

- **Open-source EDA in one Docker container.** It builds on
  [IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS) from JKU Linz, which packages the
  open-source IC design tools in a single image for Windows, macOS and Linux. One command installs it.
- **Six open PDKs included:** sky130A, gf180mcuD, ihp-sg13g2, ihp-sg13cmos5l, ics55 and asap7,
  switchable on every tool call.
- **MCP server and skills for agentic AI IC design.** The MCP server gives any MCP-capable assistant
  (Claude, Cursor, VS Code Copilot, Codex, Gemini CLI…) a shell, long-running jobs and image viewing
  inside the container. The skills add the know-how: per-PDK setup and complete, debugged example flows.
- **Full analog workflow:**
  1. gm/Id device characterization and sizing (ngspice)
  2. schematic capture (xschem)
  3. simulation: AC, noise, transient, PVT corners, Monte Carlo (ngspice)
  4. layout (magic)
  5. DRC (magic)
  6. LVS (netgen)
  7. parasitic extraction (magic)
  8. post-layout simulation (ngspice) and layout view (KLayout)
- **Full digital workflow:**
  1. RTL (Verilog) and lint (Verilator)
  2. self-checking simulation (Icarus Verilog)
  3. synthesis (Yosys)
  4. floorplan, placement, clock tree, routing (OpenROAD, via LibreLane)
  5. multi-corner timing (OpenSTA)
  6. DRC (Magic, KLayout), LVS (Netgen)
  7. gate-level simulation (Icarus Verilog) and GDS render (KLayout)
- **IEEE-style reports.** At the end of a flow the agent writes a two-column IEEE report with
  figures, tables and every number cross-checked against the simulation data. The repository
  includes three of them: a UART hardened from RTL to a clean GDS, and two sky130 OTAs taken to
  RC-extracted verification.

**Code, install instructions and the example reports:
[github.com/AuroralDiffraction/IIC-OSIC-MCP](https://github.com/AuroralDiffraction/IIC-OSIC-MCP)**
