---
title: "Qwen4-35B-A3B Local Model Generation Tests"
date: 2026-12-06
draft: true             # set to false (or delete this line) to publish
description: "How local models handle a few common prompts: speed, settings and what they made."
tags: ["llm", "benchmarks"]
toc: true
---

<!-- Written by tools/model-tests/run_tests.py. The results live in model-tests/results.json
     next to this file; the shortcodes below show them. Write anything you like around them. -->

An introduction: which models, which hardware, what you wanted to find out.

## Results at a glance

{{< model-tests summary="true" >}}

## SVG: a pelican riding a bike

{{< model-tests prompt="pelican-svg" >}}

## Three.js: a voxel dragonrider aerie

{{< model-tests prompt="dragonrider-aerie" >}}

<!-- model-tests:end  (new prompts are added above this line) -->

## How the tests were run

Each prompt was sent once, on its own, through the [pi](https://pi.dev/) coding agent connected to
a local `llama serve`. Prefill and decode speeds are llama.cpp's own timings for all requests of
that prompt. The exact server command and settings are under **Settings** on each result.
