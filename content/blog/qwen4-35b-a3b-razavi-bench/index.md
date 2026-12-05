---
title: "Qwen4 35B A3B on Razavi-Bench, fully local on a 16 GB consumer GPU"
date: 2026-12-05
draft: false             # set to false (or delete this line) to publish
description: "Running fully locally on one 16 GB RTX 4070 Ti SUPER, Unsloth's UD-Q2_K_XL quant of Qwen4 35B A3B scores 72.3% on the 50 Razavi-Bench analog design questions at xhigh effort: 44th place among the 78 published models, all of which ran in the cloud."
tags: ["analog", "llm", "benchmarks"]
toc: true
cover:
  image: "leaderboard.png"
  alt: "Razavi-Bench score against release date for 78 published models, with the local Qwen4 35B A3B runs at 72.3% (xhigh) and 64.3% (high) in December 2026"
---

Qwen released Qwen4 35B A3B on 4 December 2026, and Unsloth's GGUF quants followed. I wanted to know how much analog design reasoning survives in a 2-bit quant running entirely on my own desktop, on a single consumer graphics card with 16 GB of memory. So I ran it through [Razavi-Bench](https://razavi-bench.tokenzhang.com/) (code and data on [GitHub](https://github.com/Arcadia-1/razavi-bench)): 50 circuit questions from Behzad Razavi's *Analog Design Experiments With AI* articles, each graded 0–4 against a curated reference answer.

{{< note type="tip" title="Fully local, on one consumer GPU" >}}
Every answer in this post was generated on my own desktop: one NVIDIA GeForce RTX 4070 Ti SUPER with 16 GB of VRAM, an Intel Core i7-14700KF and 32 GB of RAM, with no cloud inference at all. Only the grading used an online model, the same judge the leaderboard uses. Every published model it is compared with ran on a provider's servers.
{{< /note >}}

{{< note title="Where the numbers come from" >}}
The two Qwen4 results in this post are my own local runs. Every other score and rank comes from the official [Razavi-Bench leaderboard](https://razavi-bench.tokenzhang.com/) and the [Arcadia-1/razavi-bench](https://github.com/Arcadia-1/razavi-bench) repository, as of 5 December 2026. My runs are not an official leaderboard entry.
{{< /note >}}

## Results at a glance

![Razavi-Bench overall score against release date for 78 published models, with the two local Qwen4 runs; only selected models are labelled](leaderboard.png "Score against release date, in the style of the Razavi-Bench leaderboard chart. Published scores: razavi-bench.tokenzhang.com. Only selected models are labelled; see the leaderboard for the rest. Star and diamond: my local runs on a 16 GB GPU.")

![Overall score of the two local Qwen4 runs next to selected published Razavi-Bench models](ranking.png "Selected models from the Razavi-Bench leaderboard with my two local runs added. Published scores and ranks: razavi-bench.tokenzhang.com.")

| Rank | Model | Overall | Part 1 | Part 2 | Effort | Open weights |
|---:|---|---:|---:|---:|---|---|
| 1 | Gemini 4 Carbon | 98.3% | 99.7% | 96.3% | high | no |
| 2 | Claude Opus 5.5 | 97.7% | 100.0% | 94.2% | max | no |
| 19 | Qwen 4 Max | 86.7% | 97.5% | 70.4% | xhigh | no |
| 29 | GLM 5.4 | 81.7% | 87.5% | 72.9% | max | no |
| 43 | MiniMax M3.1 Flash | 72.7% | 82.2% | 58.3% | max | yes |
| **(44)** | **Qwen4 35B A3B, UD-Q2_K_XL, local on 16 GB GPU** | **72.3%** | **80.8%** | **59.6%** | **xhigh** | **yes** |
| 44 | Qwen 3.7 Plus | 71.8% | 81.1% | 57.9% | max | no |
| 49 | Qwen 3.8 27B | 67.0% | 78.6% | 49.6% | xhigh | yes |
| 51 | Qwen 3.7 Flash | 65.0% | 75.8% | 48.8% | max | no |
| **(52)** | **Qwen4 35B A3B, UD-Q2_K_XL, local on 16 GB GPU** | **64.3%** | **75.3%** | **47.9%** | **high** | **yes** |
| 52 | Kimi K2.7 | 64.2% | 68.6% | 57.5% | thinking | yes |
| 60 | Gemma 4 31B IT | 51.5% | 56.4% | 44.2% | max | yes |
| 66 | Qwen 3.5 9B | 43.2% | 49.4% | 33.8% | thinking | yes |

Ranks are places among the 78 published models. A rank in brackets is the place my local run would take. The full list of all 78 models is on the [Razavi-Bench leaderboard](https://razavi-bench.tokenzhang.com/).

- **Score:** running fully locally on a 16 GB consumer GPU, at xhigh reasoning effort the 2-bit model scores **72.3%**, level with MiniMax M3.1 Flash and Qwen 3.7 Plus. At the template's default (high) it scores **64.3%**.
- **Effort matters:** going from high to xhigh adds 8 points, more than the spread between rollouts. Most of it is on Part 2 (47.9% → 59.6%), the harder design-tradeoff questions.
- **Cost:** xhigh writes 4.6× as many tokens per answer (16,941 on average against 3,671) and took 6.9 hours for 150 answers against 1.9.
- **Size:** a 3B-active MoE at 2 bits lands above dense open models like Qwen 3.8 27B (67.0%) and Gemma 4 31B IT (51.5%), but well below Qwen 4 Max (86.7%) and the top models at 97–98%.

## The benchmark

Razavi-Bench has 50 questions: 30 from Part 1 and 20 from Part 2 of Razavi's articles. 46 of them come with a circuit figure. Each answer is one request with the question text and the figure, no system prompt and no tools. The leaderboard runs every model three times per question (150 answers) and has GPT-6 Luna at maximum reasoning effort grade each answer from 0 to 4 against the reference solution and a public rubric. The score is the mean grade divided by 4. The paper describing the method is on [arXiv (2611.20935)](https://arxiv.org/abs/2611.20935).

I followed the same protocol with the repository's own scripts: `tools/run_direct_qa.py` against my local server for the answers, and `tools/evaluate_answers.py` with GPT-6 Luna (max) through OpenRouter for the grading. Grading 150 answers cost a few tens of cents.

## Setup

### Hardware

{{< specs >}}
GPU | NVIDIA GeForce RTX 4070 Ti SUPER, 16 GB
CPU | Intel Core i7-14700KF, 3.40 GHz base
RAM | 32 GB at 6800 MT/s
OS | Windows
{{< /specs >}}

The model ran on this PC with llama.cpp's `llama serve`, one request at a time. The 27.7 GB of weights don't fit in 16 GB of VRAM, so the expert weights are split between GPU and CPU:

- All layers on the GPU (`-ngl all`) except the MoE expert weights of 24 of the 41 blocks, which stay in system RAM (`--n-cpu-moe 24`). A 3,072 MiB GPU cache holds the most used experts.
- The large per-layer token-embedding table stays on the CPU and is memory-mapped from disk (`-ot per_layer_token_embd=CPU`).
- 20 CPU threads, flash attention, and a q4_0 KV cache with a 130,000-token context.

### Model files

{{< specs >}}
Repository | unsloth/Qwen4-35B-A3B-GGUF (folder UD-Q2_K_XL)
Quant | Unsloth Dynamic UD-Q2_K_XL, importance-matrix calibrated
Tensor types | mixed: Q8_0, Q5_K, Q4_K, IQ4_XS, IQ4_NL, IQ3_S, IQ3_XXS, BF16, F32
Shard 1 | 16.16 GB, 911 tensors, about 35.9B weights
Shard 2 | 11.52 GB, the per-layer token-embedding table
Vision projector | mmproj-F16.gguf, 0.90 GB, 447M-parameter encoder
Architecture | 41 blocks, 256 experts with 8 active, hybrid linear and full attention, 1 MTP layer
Native context | 1,048,576 tokens
{{< /specs >}}

The name says Q2, but only part of the model is at 2–3 bits: Unsloth's dynamic quants keep sensitive tensors at 4–8 bits, which is why the files add up to 27.7 GB.

### Server command

```powershell
llama serve `
  -m "Qwen4-35B-A3B-UD-Q2_K_XL-00001-of-00002.gguf" `
  --mmproj "mmproj-F16.gguf" `
  -ngl all `
  --n-cpu-moe 24 `
  --moe-cache-mib 3072 `
  --load-mode mmap `
  --lazy-mode on `
  -ot "per_layer_token_embd=CPU" `
  -fa on `
  -ctk q4_0 -ctv q4_0 `
  -c 130000 `
  -b 2048 -ub 512 `
  -t 20 -tb 20 `
  --spec-type draft-mtp `
  --spec-draft-n-max 2 `
  --jinja `
  --chat-template-kwargs '{\"reasoning_effort\":\"xhigh\"}' `
  --parallel 1 `
  --host 127.0.0.1 `
  --port 8080 `
  --temp 1.0 `
  --top-p 0.95 `
  --top-k 20 `
  --min-p 0.01 `
  --alias Qwen4-35B-A3B
```

The sampling settings follow the model's recommended thinking-mode values. Qwen4's chat template has four effort levels: `xhigh`, `high`, `low` and `off`, with `high` as the default. The high run used the command without `--chat-template-kwargs`; the xhigh run used it as shown. The template passes the effort to the model as a one-line system message.

{{< note type="tip" title="Two gotchas" >}}
The `reasoning` field that the benchmark runner sends is ignored by llama.cpp, so the effort has to be set on the server. And `--reasoning-format deepseek` (or the `auto` default in recent builds) keeps the thinking out of the answer, so the judge only grades the final text.
{{< /note >}}

## Results in detail

### Score by part

![Mean score by part for high and xhigh effort, with individual rollouts as dots](parts.png "Bars are the mean of three rollouts; dots are the single rollouts.")

The rollouts spread by several points (59.5–68.0% at high, 68.0–74.5% at xhigh), so differences of 2–3 points between models on the leaderboard are within noise. The 8-point gain from xhigh is larger than that spread.

### How answers were graded

![Number of answers at each grade from 0 to 4](grades.png)

At xhigh, 82 of 150 answers got the full grade of 4, up from 66 at high. Fully wrong answers (grade 0) barely changed, 14 against 15: the extra thinking turns partly right answers into right ones, but rarely rescues an answer whose reading of the circuit was wrong from the start.

### Per-question change

![Mean grade per question at high and xhigh effort, sorted by change](per-question.png "Mean of three rollouts per question. P1 = Part 1, P2 = Part 2.")

The biggest gains are on multi-step analysis questions (P1-25, P2-10, P2-02, P2-13, P1-10, P1-19). Five questions got worse, P1-23 most of all (1.33 → 0). Three questions, P1-06, P1-21 and P1-23, score 0 in every xhigh rollout.

### Tokens, time and generation speed

![Left: completion tokens against grade. Right: minutes per answer against completion tokens.](tokens-time.png)

Within one effort level, longer answers aren't graded higher: the gain comes from the effort setting, not from a few very long answers. Time grows almost linearly with tokens because generation speed stays flat.

| Effort | Generation speed (mean) | Slowest / fastest answer | End-to-end speed | MTP draft acceptance | Mean / max tokens per answer | Wall time for 150 answers |
|---|---:|---:|---:|---:|---:|---:|
| high | 106 tok/s | 88 / 116 tok/s | 81 tok/s | 53% | 3,671 / 8,554 | 1.9 h |
| xhigh | 107 tok/s | 95 / 117 tok/s | 102 tok/s | 53% | 16,941 / 91,642 | 6.9 h |

Generation speed is llama.cpp's own decode figure. End-to-end speed divides all generated tokens by total time, including prompt and image processing, which matters less when answers are long. About half of the MTP draft tokens are accepted. No answer hit the token limit (100k at high, 120k at xhigh), and all 300 finished on the first try.

## Caveats

- **Not like-for-like with the leaderboard.** Published entries run through APIs at full precision and each model's highest effort, with `max_tokens` at the model's output limit. My runs are a 2-bit quant with a 100k–120k token cap.
- **Three rollouts.** Rollout-to-rollout spread is several points, so treat the rank as approximate.
- **One judge.** GPT-6 Luna grades every entry the same way, but it is still a model grading a model.

## Reproduce it

1. Clone [Arcadia-1/razavi-bench](https://github.com/Arcadia-1/razavi-bench) and start `llama serve` as above.
2. Generate answers with `tools/run_direct_qa.py --base-url http://127.0.0.1:8080/v1` and three rollouts. The script needs some API key variable set, even a dummy one.
3. Grade them with `tools/evaluate_answers.py` against `openai/gpt-6-luna` on OpenRouter with `--reasoning-effort max`. Keep `--concurrency` low (2–4); higher values hit rate limits.

## References

- Razavi-Bench leaderboard: [razavi-bench.tokenzhang.com](https://razavi-bench.tokenzhang.com/)
- Code and data: [github.com/Arcadia-1/razavi-bench](https://github.com/Arcadia-1/razavi-bench)
- Z. Zhang, O. Toomey and T. Jang, "Razavi-Bench: Tracking AI Progress in Analog Circuit Reasoning," [arXiv:2611.20935](https://arxiv.org/abs/2611.20935), 2026.
- B. Razavi, "Analog Design Experiments With AI—Part 1 [The Analog Mind]," *IEEE Solid-State Circuits Magazine*, vol. 17, no. 4, pp. 11–15, Fall 2025.
- B. Razavi, "Analog Design Experiments With AI—Part 2 [The Analog Mind]," *IEEE Solid-State Circuits Magazine*, vol. 18, no. 2, pp. 8–13, Spring 2026.
- Model files: Unsloth, Qwen4-35B-A3B-GGUF on Hugging Face.
