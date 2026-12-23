---
title: "Razavi-style IC schematic stencil"
date: 2026-12-23
description: "A 3D-printed drawing stencil for Razavi-style circuit schematics, timing diagrams and plots. It was designed in FreeCAD by chatting with an AI. The STL is free to download."
status: "Completed"
featured: false
weight: 9
tags: ["3d printing", "ai", "analog"]
tech: ["3D printing", "FreeCAD", "Claude", "MCP", "Python"]
links:
  - name: Download STL
    url: "/projects/ic-schematic-stencil/ic-schematic-stencil.stl"
    icon: link
  - name: Two-colour 3MF
    url: "/projects/ic-schematic-stencil/ic-schematic-stencil-two-color.3mf"
    icon: link
  - name: FreeCAD macro
    url: "/projects/ic-schematic-stencil/ic-schematic-stencil.FCMacro"
    icon: link
cover:
  image: "cover.jpg"
  alt: "The blue printed stencil on squared paper, next to a differential pair, an op amp, a NAND gate, a resistor, a capacitor, a Bode plot and a data waveform drawn with it"
---

It feels like AI has pretty much cracked CAD.

On a whim, I went back and forth with an AI for a few rounds and came away with a stencil for drawing
circuit schematics in the style of Razavi's textbooks. It worked everything out clearly. Twenty minutes
later the model went straight to the 3D printer, and a little over an hour after that I had the finished
stencil in my hand.

{{< stl src="ic-schematic-stencil.stl" caption="Shown as it prints, with the top face down, so the symbols appear mirrored. You are looking at the hollowed underside with its small feet; drag to see the ruler side." height="560" color="#3f86e0" >}}

## What's on it

- **Transistors:** NMOS, PMOS, NPN and PNP, facing left and right.
- **Passives and sources:** resistor, capacitor, inductor, transformer, crystal, diode, switch, antenna, current and voltage sources, ground and supply.
- **Blocks:** single-ended and differential op amps, inverter, buffer, NAND, NOR, XOR, mixer, adder and a plain box.
- **Ready-made circuits:** a differential pair, and NMOS and PMOS current mirrors.
- **Timing diagrams:** clock, data, single edges, pulse, bus cells, a ΔT marker and a dashed line.
- **Plots:** x-y axes with ticks, a low-pass roll-off, a settling curve and a sine.
- **Ruler:** 19 cm, with millimetre ticks.

The symbols share one scale. Two-terminal parts are 10 mm long and transistors are 10 mm tall, so their
pins line up on 5 mm squared or dotted paper.

![The CAD model on the left and the printed stencil with test drawings on the right](model-and-print.jpg "The model, and the print with a few test drawings")

## Keeping the ink clean

The outer edge slants up by 0.4 mm, so the ink of a ruled line stays clear of the plastic. The area with the
symbols is hollowed out by 0.2 mm underneath and stands on a thin rim and 50 small feet, which keeps the
slots off the paper too. Lift the stencil straight up after drawing; if you slide it, a foot can still drag
through wet ink.

## Print tips

{{< specs >}}
Size | 108 × 208 × 0.8 mm, just under a regular Traveler's Notebook page
Material | PLA, about 15 g
Printer | Bambu Lab P1S, 0.4 mm nozzle, textured PEI plate
Profile | 0.20 mm Standard
Supports | None
{{< /specs >}}

- **Print it as it loads, top face down.** The slanted edge and the hollow then face up and need no supports.
- **Use 0.2 mm for every layer, including the first.** The model is exactly four layers, and the ruler, the hollow and the colour change all fall on layer boundaries.
- **Two colours, two changes.** Layer 1 is the body colour with the ruler cut through it, layer 2 is the number colour, and layers 3 and 4 are the body colour again. In Bambu Studio, open the 3MF and give each of its two parts a filament. Without a multi-colour unit, load the STL and add filament changes at layers 2 and 3.
- **Dark body, light numbers.** The body is only one layer thick over the number colour, so a dark colour would show through a light body.
- **Watch the first layer.** The ruler ticks are 0.45 mm wide, and too much squish closes them. I used an elephant-foot compensation of 0.15 mm.
- **Peel it off gently.** The plate is 0.6 mm thick around the symbols, and the centres of the circles hang on 1 mm bridges.

{{< note type="tip" title="Drawing with it" >}}
The slots are 1.0 mm wide, so use a pen with a thin tip, around 0.3 to 0.5 mm. The small gaps in the
circles and op amps are bridges that hold the plastic together; close them by hand.

On my print, the ruler edge came out slightly rippled where the millimetre ticks run close to it. For a
clean straight line, use the 60 mm slot or one of the other edges.
{{< /note >}}

## Change it

The stencil comes from a Python macro for FreeCAD. Each symbol is a short list of pen strokes, and the
slot width, plate size, thickness and edge slant are set at the top of the file. Edit them, run the macro,
and it builds the model again, including the feet.
