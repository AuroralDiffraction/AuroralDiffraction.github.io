---
title: "Can Qwen4-35B-A3B do analog IC layout?"
date: 2026-12-15
description: "A 4-bit Qwen4-35B-A3B, running locally on one 16 GB GPU, took a 42-transistor gain-boosted op-amp netlist to a complete IHP SG13G2 layout in 9 hours 15 minutes and reported it DRC- and LVS-clean. Rechecking the GDS showed it is not. Here is the run, where the time went, what went wrong, and a comparison with Claude Opus 5.5."
tags: ["analog", "layout", "llm", "ai", "eda"]
toc: true
references:
  - id: zhang-fdopamp
    type: webpage
    author:
      - { family: Zhang, given: Zhishuai }
    title: "Gain-boosted fully differential folded-cascode op-amp (fd_opamp)"
    container-title: "Analog Canvas (TokenZhang)"
    URL: "https://analog-canvas.tokenzhang.com/g/emnh8tyyb8"
    issued: 2026
cover:
  image: "cover.jpg"
  alt: "3D view of the fd_opamp layout made by Qwen4-35B-A3B: rows of transistors under metal 3 and metal 4 routing on an IHP SG13G2 die"
---

Can Qwen4-35B-A3B do analog IC layout? I ran the 4-bit quant locally on one 16 GB consumer GPU and
gave it a 42-transistor folded-cascode op-amp netlist, an MCP link to open-source EDA tools with the
IHP SG13G2 PDK, and a basic analog workflow skill. It heated my room for **9 hours 15 minutes**
(from 17:34 until 02:49 the next morning) and came up with this layout, which it reported as DRC- and LVS-clean:

{{< embed src="fd_opamp.html" height="min(720px, 70vh)" width="wide" title="Interactive 3D view of the fd_opamp layout made by Qwen4-35B-A3B" caption="The layout the model made, exported with [LithoView](/projects/lithoview/). Drag to orbit, right-drag to pan, scroll to zoom; on a phone, use two fingers. Open **Controls** for cross sections and layers." >}}

To be honest, the layout is crude, to say the least: very sparse, with no common-centroid layout and no
dummies at all. A beginner could probably do better. At first I thought it was at least DRC and LVS
clean, which for an out-of-the-box quantized model running locally would have exceeded my expectations.

Then I compared it with a layout of the same netlist made by Claude Opus 5.5 and reran the checks on both
GDS files. Qwen's is not clean: the SG13G2 DRC deck finds 496 violations, and the exported GDS doesn't
match the netlist. The model misread its own DRC report and checked LVS on magic's database rather than on
the GDS it delivered. [More on that below](#what-the-checks-really-say).

<!--more-->

{{< note type="tip" title="Fully local" >}}
Every token of this run was generated on my desktop: one NVIDIA GeForce RTX 4070 Ti SUPER with 16 GB
of VRAM, an Intel Core i7-14700KF and 32 GB of RAM. No cloud model was involved at any point.
{{< /note >}}

## The setup

{{< specs >}}
Model | Qwen4-35B-A3B (35B total, 3B active per token), Unsloth UD-IQ4_XS, about 4.25 bits per weight
Hardware | RTX 4070 Ti SUPER 16 GB, i7-14700KF, 32 GB RAM
Serving | strata, about 120 tokens/s generation, 262k-token context window
Agent harness | pi 1.9.1 with sub-agents and a context-compression plugin; reasoning effort *medium* for the main agent, *high* for the workers
EDA | [IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS) in Docker: magic, KLayout 0.30, netgen, ngspice
Connection | my [IIC-OSIC-MCP](https://github.com/AuroralDiffraction/IIC-OSIC-MCP) server ([write-up](/blog/iic-osic-mcp/)) and its analog-flow skill
PDK | IHP SG13G2 (open-source 130 nm BiCMOS), high-voltage thick-oxide MOSFETs
{{< /specs >}}

The circuit is `fd_opamp`: a fully differential folded-cascode op-amp with gain boosting. It has a PMOS
input pair, a gain-boost amplifier on each cascode, a continuous-time common-mode feedback (CMFB) loop and
its own bias generator. The netlist has 42 transistor instances (101 fingers once the `m=` multipliers are
counted) and one ideal 10 µA current source. The schematic and netlist come from Zhishuai Zhang's
(TokenZhang) Analog Canvas [@zhang-fdopamp].

![Schematic of fd_opamp and its SPICE netlist](schematic.jpg "The input: the fd_opamp schematic and its SPICE netlist for IHP SG13G2, from Zhishuai Zhang's Analog Canvas. The model only received the netlist.")

The prompt was one sentence: *"In the folder is a netlist of a fully differential gain-boosted
folded-cascode opamp using IHP SG13G2. Using IIC-OSIC-MCP, generate a layout of this circuit. You may
consult the analog flow skills."* I didn't help during the run.

{{< note title="A sky130 skill, an IHP job" >}}
The analog-flow skill was written and debugged for SKY130. IHP SG13G2 has different device generators,
layer numbers, extraction conventions and DRC decks, and this netlist uses the high-voltage devices
(`sg13_hv_nmos` / `sg13_hv_pmos`). So most of what the skill knew about magic layout didn't transfer
directly, and the model had to find the IHP equivalents itself.
{{< /note >}}

## The result

{{< specs >}}
Die | 81.46 × 107.38 µm (0.0087 mm²)
Devices | 42 multi-finger transistors: 22 PMOS, 20 NMOS, from 21 distinct device cells
Shapes | 7,389 polygons in 22 cells (10,205 flattened)
Routing | Metal 1 to Metal 4, about 2.6 mm of top-level Metal 3 and 1.3 mm of Metal 4
DRC (reported) | 0 violations on the KLayout SG13G2 deck
DRC (rechecked) | **496 violations** on the same deck, without the fill-density rules
LVS (reported) | Match in magic + netgen: 22 PMOS, 20 NMOS, 30 nets (checked on magic's database)
LVS (rechecked) | **Fails** on the exported GDS: 138 nets instead of 30 in magic, 172 in KLayout's LVS deck
{{< /specs >}}

Inside magic, the LVS summary reports 59 merged parallel devices. That is the 101 schematic fingers folding
into the 42 multi-finger cells (101 − 42 = 59). Why the exported GDS still fails is explained
[further down](#what-the-checks-really-say).

![Top view of the layout with each row labelled by circuit stage](floorplan.png "Top view rendered with LithoView. Each row holds one stage of the circuit; the dashed lines are the mirror axes the model used for the differential rows.")

The floorplan is simple: one row per stage. From the bottom, the bias generator, the 24-finger tail current
source, the CMFB amplifier, the input pair and its cascodes, the PMOS current sources and cascodes with
their gain-boost amplifiers, the NMOS cascodes with theirs, and finally the NMOS current sinks with the CMFB
sensing pairs. In every differential row, the left and right halves are mirror images about a vertical axis,
as the skill's layout method asks for.

It is still a crude layout, and here is why:

- **No matching structures.** The input pair is two separate 8-finger devices with their centres
  28.7 µm apart, and the cascodes sit between them. There is no interdigitation, no common centroid and no
  dummy fingers, so any gradient across the die turns directly into offset.
- **The mirror axes don't line up.** They sit at x = 24.3, 24.5 and 26.6 µm in the middle rows and at
  30.9 µm in the top row, so the two halves of the signal path don't share one symmetry line.
- **Lots of wire, lots of empty space.** Devices cover only 23% of the die area. The right third holds
  nothing but vertical Metal 3 "highway" columns and well-tap risers, which were added when the router
  couldn't reach 53 pins. Long Metal 3 and Metal 4 runs hang on the high-impedance gain-boost nodes,
  exactly where parasitic capacitance hurts most.
- **No guard rings, and the CMFB is split.** The CMFB sensing pairs sit next to the output current sinks at
  the top, while the CMFB amplifier is three rows further down.
- **Never simulated after layout.** The run stopped at DRC and LVS. There was no parasitic extraction and no
  post-layout simulation, and with the GDS failing LVS, there can't be one.

![The LithoView desktop viewer showing the layout in top view, 3D and a cross section](lithoview-gui.jpg "The same GDS in the LithoView desktop viewer: top view, 3D view and a cross section through the CMFB row, with the n-well and buried n-layer of the high-voltage PMOS visible.")

## Where the time went

In short: it spent around two hours figuring out the PDK before doing anything, and the main layout
work then took seven more. I did give it an analog workflow skill, but that was written for SKY130 and
had nothing on IHP SG13G2.

pi's session log has a timestamp on every message, so the run can be reconstructed exactly. It was
not one agent working for nine hours. The main agent spent the first two hours on reconnaissance,
then handed the build to sub-agents ("workers"), each with a hard time limit:

![Timeline of the run: main agent 17:34 to 19:28, worker 1 19:28 to 22:28, a stalled resume, worker 2 22:39 to 02:39, final checks until 02:49](timeline.png "The run reconstructed from the session log. Blue: the main agent. Orange: worker sub-agents. Grey: a resume that stalled, and the extra requests I made after the layout was done.")

- **17:34–19:28, main agent, reconnaissance (1 h 54 min).** 366 model turns and 419 tool calls without
  placing a single device of the final layout. It read the skill, found that SG13G2 has a `gencell` device
  generator like SKY130, generated test devices, extracted them and ran netgen on them to learn the pin
  order and bulk conventions, calibrated magic's DRC, chose the KLayout deck instead, mapped every GDS
  layer, and built a database of device cells. Then it wrote a 12,600-character brief and delegated the build. The
  brief is thorough, though it calls the CMFB sensing transistors XC1–XC4 "sampling caps", a hint that
  the model never fully worked out the circuit it was laying out.
- **19:28–22:28, worker 1 (180 min, timed out).** As the brief told it to, it adapted the skill's SKY130 layout
  script into a new SG13G2 placer and A\* maze router, and found that the device cells the main agent had generated were
  unusable for routing (more below). When time ran out, all 42 devices were placed, but nine n-well ties
  were still failing.
- **22:28–22:39, a failed resume.** pi's resume of the timed-out worker stalled on a session-restore
  error. The main agent noticed after a few minutes of empty activity logs, cancelled it and started a
  fresh worker with a brief that pointed at everything worker 1 had left on disk.
- **22:39–02:39, worker 2 (240 min, timed out near the end).** It fixed the remaining bugs, routed all
  30 nets, and got LVS to match in magic just as its time ran out.
- **02:39–02:49, main agent, verification.** It read the LVS and DRC reports, checked that the GDS
  really contains the device cells, and declared the layout done. Both verdicts were wrong, as
  [shown below](#what-the-checks-really-say).

### Twelve problems, four kinds

Over the run, the agents hit and fixed twelve distinct problems. They fall into four groups:

| Kind | Count | Examples |
|---|---:|---|
| Missing tool or PDK knowledge | 6 | The PDK's device generator ties all gates of a multi-finger device together by default (`conn_gates=1`), which blocks routing to the individual fingers. The main agent generated every cell that way; worker 1 found the problem and regenerated them all with `conn_gates=0`. Also: which DRC deck to trust, how to run magic headless, KLayout Python API quirks, magic's "189 problems" during GDS export (only feedback entries), and the ideal current source that can't have a layout. |
| Bugs in its own code | 3 | The first top-level `.mag` had no device instances at all. A descending-range bug (`range(ja, jb+1)` is empty when `ja > jb`) let two nets claim the same track and **shorted `vinp` to `vinn`**. A render script divided µm by 1000 a second time. |
| Routing geometry | 2 | 53 unreachable pins, fixed with the "highway" columns; nine n-well tie errors, fixed by moving the n-tap band. |
| Harness limits | 1 | Both workers hit their time limits, and pi's resume of the first one stalled, so the main agent had to start a fresh worker. |

The `vinp`–`vinn` short is the most telling one. The model couldn't see the short, but LVS could, and it
traced the mismatch back to a one-line bug in its router. **The tools did the checking, and the model
was good at acting on what they said.** That loop worked for every problem the tools reported while the
agents were looking. It broke at the very end, when the main agent misread the final report.

### The token budget

![pi's session statistics for the main agent](session-stats.png "pi's session statistics for the main agent. The workers' usage is reported separately.")

| | Uncached input | Cached input | Output |
|---|---:|---:|---:|
| Main agent | 2.01 M | 25.74 M | 0.93 M |
| Worker 1 | 2.57 M | 23.85 M | 1.24 M |
| Worker 2 | 4.36 M | 51.04 M | 2.30 M |
| **Total** | **8.94 M** | **100.6 M** | **4.47 M** |

The workers' numbers come from pi's completion notices (input, output, and a total that includes the
cache), with the cached part worked out from that total.

- **114 million tokens went through the model**, and 88% of them were served from the prompt cache.
  An agent resends its whole history at every step, and the cache is what makes a nine-hour run
  feasible on one consumer card. For the main agent the hit rate was 92.7%. pi counts 35 cache misses,
  which cost 1.2 M tokens of re-processing.
- **The workers wrote 79% of the output.** strata generates at about 120 tokens/s on this card. Averaged
  over the main agent's model time, prefill included, its 0.93 M output tokens (743k of them reasoning)
  came at about 100 tokens/s.
- **The context stayed small.** The largest prompt of the main agent was 144k tokens, about half of the
  262k window, because a context-compression extension kept folding finished work into summaries: 29 blocks,
  754k tokens of history compressed to 31k.

### What the checks really say {#what-the-checks-really-say}

When I reran the checks on the delivered GDS, using the same KLayout SG13G2 decks as the agents plus magic
and netgen, neither verdict held up:

- **DRC.** The agent's own final DRC run ended with *"KLayout DRC Check Failed"* and a list of 18
  violated rules, and its result file holds 505 markers. To get its number, the main agent summed the
  `count` attribute of the 1,353 rule categories in the result file. That attribute is 0 for every
  category; the violations are stored as separate items. It even called the result "suspicious", then
  concluded the 0 was genuine. Leaving out the fill-density rules, which a small block always fails,
  the deck finds 496 violations: mostly vias too close to the edge of the metal around them
  (V3.c1, V2.c1, M3.c1), plus 32 Metal 3 spacing errors (M3.b), n-well rules and small metal islands.
- **LVS.** The magic + netgen match was real, but it was run on magic's own database, not on the GDS.
  Many of the vias the router drew are narrower than the 0.2 µm magic needs for a via cut plus its
  enclosure (it flags 69 on Via 1 and 475 on Via 2), so most likely those vias get no cut when magic
  writes the GDS. Read back from the GDS,
  magic finds 138 nets instead of 30, and KLayout's LVS deck finds 172, more than half of them a single
  transistor terminal connected to nothing.

So the GDS that came out of this run is not a working op-amp. The layout in the model's own database
was connected, but it was never DRC-clean either: magic's own DRC marks 4,402 errors in it.

### Don't trust the summary, trust the tools

At the end I asked the model to summarise its own run. Besides the two verdicts above, its own
bookkeeping slipped too:

- It reported "~1,450 messages" and gave a message count for each phase. Those are the context
  manager's reference numbers, not messages. The session has 929 messages: 432 model turns, 490 tool
  results, 6 user messages and the system prompt.
- It said the time per phase wasn't recorded. Every message in the session log has a timestamp, which is
  how the timeline above was made.
- It gives the die height as 108.18 µm (from an earlier build), while the GDS is 107.38 µm, and in its
  final message it calls the netlist `fd_opamp.cir`, though the file is `fd_opamp.spice`.

Small things next to the DRC result, but they're a reminder to check the files and the logs, not the
model's description of them.

![The agent's final summary message](agent-summary.jpg "The main agent's final message at 02:49. The DRC and LVS verdicts in it are wrong for the delivered GDS.")

## What I observed

- **It spent a lot of time on problems a human would solve in minutes.** On and off through its whole
  first two hours, the main agent puzzled over the gate geometry of the generated devices: where exactly
  the poly gate overlaps the active area, and which diffusion strip is the source or the drain. Someone
  opening the cell in a layout viewer would have settled that at a glance.
- **The routing came from its own code, and so did most of the debugging.** As far as I can tell, all
  of the routing was done by the placer and maze router the worker wrote, adapted from the SKY130 example
  script in the skill. A lot of the seven build hours went into debugging that code, like the
  `range()` bug that shorted the inputs.
- **It didn't know how to make a good layout, but it knew how to keep going.** There is no sign of
  layout know-how such as matching, compactness or parasitic awareness. What it did have was the ability
  to debug, make tool calls, and iterate over and over. What it lacked at the end was care in reading
  the final reports.

## Compared with Claude Opus 5.5

For comparison, Claude Opus 5.5 laid out the same netlist in the same container and PDK. Here are both
GDS files at the same scale, checked with the same decks:

![Qwen4-35B-A3B and Claude Opus 5.5 layouts of fd_opamp side by side at the same scale, with a table of check results](comparison.png "The two layouts at 12 px/µm, with the results of the same DRC, LVS and extraction runs on both GDS files.")

{{< embed src="fd_opamp_opus.html" height="min(720px, 70vh)" width="wide" title="Interactive 3D view of the fd_opamp layout made by Claude Opus 5.5" caption="The Claude Opus 5.5 layout, exported with [LithoView](/projects/lithoview/)." >}}

Opus took a different route. Instead of magic and generated device cells, it wrote a 302-line Python
generator on KLayout's API that draws every transistor itself, in one flat cell:

- **Rows and channels.** Each row is a set of shared-diffusion finger stacks above a tap strip that doubles
  as the GND or vdd rail. Every terminal leaves upwards on Metal 1 into a routing channel where each net
  owns one Metal 2 track, and vertical Metal 3 joins the tracks of one net. Only three metals.
- **Matching.** The input pair is interdigitated (ABBA ABBA), the NMOS current sinks are split across two
  stacks in a cross-coupled pattern, the CMFB sensing pairs are interleaved, and each stack has dummy poly lines at both ends. Every
  differential pair is mirrored about one axis, x = 0, for the whole layout.
- **Verification.** It ran the official KLayout SG13G2 DRC (antenna included, density off) and LVS decks,
  magic DRC and netgen LVS on the GDS, then extracted the capacitances and simulated both versions. I reran
  DRC and LVS on its GDS: 0 violations, LVS pass.
- **Post-layout.** With capacitances extracted, the DC gain stays at 120 dB, the unity-gain frequency at
  60 MHz and the phase margin goes from 77° to 75°, with 1 pF on each output.

The Opus layout is 41% smaller, uses half the wire and puts 23% of its area under gates against 13%.
It still isn't what an experienced layout engineer would hand in, but it is a correct, verified layout
with the matching structures an analog layout needs, and the gap to the local model is large.

## What I take from it

- **A 3B-active model can drive a full-custom layout flow from netlist to a complete layout, but not to a
  correct one yet.** DRC and LVS are excellent feedback: unambiguous, local, and cheap enough to run again
  and again. They only help if the model checks the right file and reads the report correctly, and that is
  where this run failed.
- **It is not yet a layout designer.** It handles connectivity and design rules, but not the analog part
  of analog layout: matching, symmetry about one axis, parasitics on sensitive nodes, compactness.
- **Most of the cost was the environment and the plumbing, not the layout.** Two hours went into learning
  a PDK the skill didn't cover, and the build was split across two workers that both ran into their time
  limits, plus a stalled resume. A skill with SG13G2 device-cell recipes and a ready-made router, and
  workers with enough time to finish, should cut the run a lot. That is the cheapest improvement to make next.

I still think that with the right skills, tools and some fine-tuning, local models probably have the
potential to complete usable layouts of small modules. This run isn't there yet, but it is crazy that we
can get this far fully locally.

## Files

- [Interactive 3D view](fd_opamp.html) of the layout (LithoView export, 0.9 MB, needs WebGL)
- [fd_opamp.gds](fd_opamp.gds): the layout made by Qwen4-35B-A3B (0.5 MB)
- [Interactive 3D view](fd_opamp_opus.html) and [GDS](fd_opamp_opus.gds) of the Claude Opus 5.5 layout
- [fd_opamp.spice](fd_opamp.spice): the netlist they were given, from
  [Analog Canvas](https://analog-canvas.tokenzhang.com/g/emnh8tyyb8) by Zhishuai Zhang
- Earlier: [Qwen4 35B A3B on Razavi-Bench](/blog/qwen4-35b-a3b-razavi-bench/) and the
  [IIC-OSIC-MCP](/blog/iic-osic-mcp/) server used for this run
