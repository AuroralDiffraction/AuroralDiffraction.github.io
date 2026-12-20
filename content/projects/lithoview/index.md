---
title: "LithoView"
date: 2026-12-13
description: "A GDSII viewer that understands the process: it works out transistors, wells and taps from the masks, then shows the chip from above, in cross section or in 3D."
status: "Active"
featured: true
weight: 2
tech: ["Rust", "wgpu", "egui", "three.js", "MCP", "GDSII", "sky130 · gf180 · IHP"]
links:
  - name: Live sample
    url: "/projects/lithoview/uart_top.html"
    icon: link
  - name: GitHub
    url: "https://github.com/AuroralDiffraction/LithoView-GDS-Renderer"
    icon: github
  - name: Downloads
    url: "https://github.com/AuroralDiffraction/LithoView-GDS-Renderer/releases"
    icon: link
cover:
  image: "cover.jpg"
  alt: "LithoView showing a SKY130 UART as a top view, a 3D view cut open along a line, and the cross section along that line"
---

A GDSII file holds mask shapes, not devices. LithoView combines the masks with the process stack to find
the gates, sources, drains, wells and taps, puts contacts on whatever they land on, and stacks the metals
above. You can look at the result from above, cut it along any line, or fly through it in 3D.

The source code and full documentation are on [GitHub](https://github.com/AuroralDiffraction/LithoView-GDS-Renderer).

## Try it: a SKY130 UART

This is a complete UART, about 270,000 shapes, exported by LithoView as one HTML file. It is the
[UART from the IIC-OSIC-MCP project](/projects/iic-osic-mcp/), built with the open-source SKY130 PDK.
The page is a 2.6 MB download and needs a browser with WebGL.

It opens half exploded: the metal layers float apart above the silicon, with contacts and vias drawn as
faint grey connectors between them. Drag the **Explode** slider under **Controls** to close the stack
up again or pull it further apart.

{{< embed src="uart_top.html" height="min(720px, 70vh)" width="wide" title="Interactive exploded 3D view of a SKY130 UART layout" caption="Drag to orbit, right-drag to pan, scroll to zoom; on a phone, use two fingers to pan and zoom. Open **Controls** for the Explode slider, cross sections and layers." >}}

### The same UART as a die shot

LithoView can also render a layout the way a die photograph looks: thin-film interference colours in
the oxide over each metal, and the diffraction rainbow off the dense wiring. This page is 12 MB.

{{< embed src="uart_die.html" height="min(720px, 70vh)" width="wide" title="Realistic die shot of a SKY130 UART" caption="Drag to turn the die. **Angled**, **Front** and **Back** pick a view, **Turn** starts or stops the spin, **Colour** sets how strong the film colours are, and **Save PNG** keeps the picture." >}}

## What it does

- **Three linked views.** Top view, 3D view and cross section share one cut line, which can run at any angle.
- **Devices from masks.** Channels, source and drain, taps and wells are computed the way an LVS deck does it.
- **Heights from the layer order.** You set thicknesses; the positions follow, so a layer can't end up in the wrong place.
- **Large layouts.** Cells are stored once and drawn with instancing. A 2 kB SRAM with 6.6 million shapes opens in about 0.15 s on my desktop (i7-14700KF).
- **Exploded view.** Pulls the layers above the silicon apart, each on a labelled plane, so you can see how the metals stack and where the vias land.
- **Realistic die shots.** Thin-film colours and diffraction, as a PNG, a turning GIF or an interactive HTML page.
- **Exports.** Interactive HTML like the ones above, plus GLB, OBJ and STL models, and PNG or SVG images.
- **Command line and MCP server.** Scripts and AI agents can open a layout, look at it and measure it without a display.

![A SKY130 flip-flop with translucent layers](flipflop-3d.jpg "A SKY130 flip-flop with translucent layers: N+ source and drain in green, poly in red, contacts in yellow, metal 1 in blue")

## Make your own

Download LithoView for Windows, macOS or Linux from the
[releases page](https://github.com/AuroralDiffraction/LithoView-GDS-Renderer/releases), then:

```bash
lithoview export chip.gds -o chip.html                  # interactive 3D
lithoview export chip.gds -o chip.html --explode 0.5    # starts half exploded
lithoview shot chip.gds -o chip_die.html                # realistic die shot
```

The HTML file works offline and on any static web host. It contains the real layout geometry, so only
publish designs you are allowed to share.

## Processes and limits

{{< specs >}}
Built-in processes | SKY130, GF180MCU, IHP SG13G2, generic
Other processes | Virtuoso, Innovus or KLayout layer maps
Input | GDSII (`.gds`, `.gds.gz`)
License | Apache 2.0
{{< /specs >}}

Shapes are the drawn mask shapes with vertical walls. Spacers, silicide and lithography effects are not
modelled, and some well and implant depths are typical values rather than foundry data.

## One more sample: a telescopic-cascode OTA

A small analog block for comparison: the fully differential telescopic-cascode OTA from the
[IIC-OSIC-MCP project](/projects/iic-osic-mcp/), laid out in SKY130 with scripted magic (84 × 81 µm,
about 12,000 shapes). With so few shapes you can pick out single transistors and their cascodes.

{{< embed src="tele_ota.html" height="min(720px, 70vh)" width="wide" title="Interactive exploded 3D view of a SKY130 telescopic-cascode OTA" caption="The OTA, half exploded. Open **Controls** for the Explode slider, cross sections and layers." >}}

{{< embed src="tele_ota_die.html" height="min(720px, 70vh)" width="wide" title="Realistic die shot of a SKY130 telescopic-cascode OTA" caption="The same OTA as a die shot. Drag to turn it; **Back** shows the underside." >}}
