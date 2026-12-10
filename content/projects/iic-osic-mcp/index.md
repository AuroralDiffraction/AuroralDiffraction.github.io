---
title: "IIC-OSIC-MCP"
date: 2026-12-10
description: "An MCP server and agent skills that let AI assistants run full analog, digital and mixed-signal IC design in the IIC-OSIC-TOOLS container, with open-source EDA and open PDKs."
status: "Active"
featured: true
weight: 1
tech: ["MCP", "Python", "Docker", "IIC-OSIC-TOOLS", "LibreLane", "ngspice", "magic", "sky130 · gf180 · IHP"]
links:
  - name: Landing page
    url: "/projects/iic-osic-mcp/page.html"
    icon: link
  - name: GitHub
    url: "https://github.com/AuroralDiffraction/IIC-OSIC-MCP"
    icon: github
cover:
  image: "cover.jpg"
  alt: "IIC-OSIC-MCP banner: a UART chip layout designed by an AI agent, with the design flow and the supported PDKs"
---

IIC-OSIC-MCP connects any AI assistant that speaks the Model Context Protocol (Claude, Cursor, VS Code
Copilot, Codex, Gemini CLI and others) to [IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS),
the Docker image from JKU Linz that bundles the open-source IC design tools with the open PDKs. The
agent can then write RTL and schematics, simulate, lay out, verify and write up designs inside your own
container. One line installs it all:

```bash
curl -fsSL https://raw.githubusercontent.com/AuroralDiffraction/IIC-OSIC-MCP/main/install/install.sh | bash
```

The worked examples were all taken to sign-off by an AI agent: a UART hardened from RTL to a clean GDS
with LibreLane, and two sky130 OTAs taken from gm/Id sizing to RC-extracted verification. Each one
comes with an IEEE-style report.

**[Open the landing page →](/projects/iic-osic-mcp/page.html)** for the install options (one line, step by step, other AI tools) and the examples, or read the source and reports on [GitHub](https://github.com/AuroralDiffraction/IIC-OSIC-MCP).

![Telescopic-cascode fully differential OTA, scripted magic layout (82.5 × 80.9 µm, DRC 0, LVS match)](tele_layout.jpg)

![Folded-cascode op amp: open-loop response, schematic vs RC-extracted (A0 76.1 dB, GBW 48.6 MHz)](fc_bode.png)

![UART: transmit frame from the self-checking testbench (152/152 checks on RTL and gate level)](uart_wave.png)
