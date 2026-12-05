---
title: "在 Razavi-Bench 上测试 Qwen4 35B A3B：完全本地运行于一张 16 GB 消费级显卡"
date: 2026-12-05
draft: false             # 发布时改为 false（或删除此行）
description: "完全在本地的一张 16 GB RTX 4070 Ti SUPER 上运行，Unsloth 的 UD-Q2_K_XL 量化版 Qwen4 35B A3B 在 xhigh 推理强度下于 Razavi-Bench 的 50 道模拟电路设计题中得到 72.3%，在 78 个已公布的模型中可排第 44 位，而这些模型全部在云端运行。"
tags: ["analog", "llm", "benchmarks"]
toc: true
original: en
cover:
  image: "leaderboard.png"
  alt: "Razavi-Bench 78 个已公布模型的得分与发布日期关系图，本地运行的 Qwen4 35B A3B 位于 2026 年 12 月，得分 72.3%（xhigh）和 64.3%（high）"
---

Qwen 于 2026 年 12 月 4 日发布了 Qwen4 35B A3B，Unsloth 随后放出了 GGUF 量化版本。我想知道，一个 2 bit 量化的模型完全跑在我自己的台式机上、只用一张 16 GB 显存的消费级显卡，还能保留多少模拟电路设计推理能力。于是我用托肯老师的 [Razavi-Bench](https://razavi-bench.tokenzhang.com/)（代码与数据见 [GitHub](https://github.com/Arcadia-1/razavi-bench)）对它进行了测试：这套基准包含 50 道电路题，取自 Behzad Razavi 的 *Analog Design Experiments With AI* 系列文章，每个回答都对照精心整理的参考答案按 0–4 分评分。

{{< note type="tip" title="完全本地，一张消费级显卡" >}}
本文中的每一个回答都是在我自己的台式机上生成的：一张 16 GB 显存的 NVIDIA GeForce RTX 4070 Ti SUPER、一颗 Intel Core i7-14700KF 和 32 GB 内存，完全没有使用云端推理。只有评分环节调用了在线模型，也就是排行榜使用的同一个评分模型。用来对比的已公布模型则全部运行在服务商的服务器上。
{{< /note >}}

{{< note title="数据来源" >}}
本文中只有两个 Qwen4 结果是我自己的本地运行结果。其余所有分数和排名均来自官方 [Razavi-Bench 排行榜](https://razavi-bench.tokenzhang.com/) 和 [Arcadia-1/razavi-bench](https://github.com/Arcadia-1/razavi-bench) 仓库，截至 2026 年 12 月 5 日。我的运行结果并非排行榜官方条目。
{{< /note >}}

## 结果一览

![Razavi-Bench 78 个已公布模型的总分与发布日期关系图，加上两次本地 Qwen4 运行；只标注了部分模型](leaderboard.png "得分与发布日期的关系，仿照 Razavi-Bench 排行榜图表的样式。已公布分数来源：razavi-bench.tokenzhang.com。只标注了部分模型，其余模型请见排行榜。星形和菱形：我在 16 GB 显卡上的本地运行结果。")

![两次本地 Qwen4 运行与部分已公布 Razavi-Bench 模型的总分对比](ranking.png "Razavi-Bench 排行榜中的部分模型，加上我的两次本地运行。已公布分数和排名来源：razavi-bench.tokenzhang.com。")

| 排名 | 模型 | 总分 | 第一部分 | 第二部分 | 推理强度 | 开放权重 |
|---:|---|---:|---:|---:|---|---|
| 1 | Gemini 4 Carbon | 98.3% | 99.7% | 96.3% | high | 否 |
| 2 | Claude Opus 5.5 | 97.7% | 100.0% | 94.2% | max | 否 |
| 19 | Qwen 4 Max | 86.7% | 97.5% | 70.4% | xhigh | 否 |
| 29 | GLM 5.4 | 81.7% | 87.5% | 72.9% | max | 否 |
| 43 | MiniMax M3.1 Flash | 72.7% | 82.2% | 58.3% | max | 是 |
| **(44)** | **Qwen4 35B A3B，UD-Q2_K_XL，本地 16 GB 显卡** | **72.3%** | **80.8%** | **59.6%** | **xhigh** | **是** |
| 44 | Qwen 3.7 Plus | 71.8% | 81.1% | 57.9% | max | 否 |
| 49 | Qwen 3.8 27B | 67.0% | 78.6% | 49.6% | xhigh | 是 |
| 51 | Qwen 3.7 Flash | 65.0% | 75.8% | 48.8% | max | 否 |
| **(52)** | **Qwen4 35B A3B，UD-Q2_K_XL，本地 16 GB 显卡** | **64.3%** | **75.3%** | **47.9%** | **high** | **是** |
| 52 | Kimi K2.7 | 64.2% | 68.6% | 57.5% | thinking | 是 |
| 60 | Gemma 4 31B IT | 51.5% | 56.4% | 44.2% | max | 是 |
| 66 | Qwen 3.5 9B | 43.2% | 49.4% | 33.8% | thinking | 是 |

排名指在 78 个已公布模型中的名次。括号中的排名是我的本地运行结果所能占据的名次。全部 78 个模型的完整列表请见 [Razavi-Bench 排行榜](https://razavi-bench.tokenzhang.com/)。

- **得分：**完全在本地一张 16 GB 消费级显卡上运行，这个 2 bit 模型在 xhigh 推理强度下得到 **72.3%**，与 MiniMax M3.1 Flash 和 Qwen 3.7 Plus 持平。在模板默认的 high 强度下得到 **64.3%**。
- **推理强度很重要：**从 high 提高到 xhigh 带来 8 个百分点的提升，超过了几次重复运行之间的波动。提升主要来自第二部分（47.9% → 59.6%），也就是更难的设计权衡类题目。
- **代价：**xhigh 每个回答生成的 token 是 high 的 4.6 倍（平均 16,941 对 3,671），150 个回答耗时 6.9 小时，high 为 1.9 小时。
- **规模：**一个 3B 激活参数、2 bit 量化的 MoE 模型，得分高于 Qwen 3.8 27B（67.0%）和 Gemma 4 31B IT（51.5%）等稠密开放模型，但明显低于 Qwen 4 Max（86.7%）和得分 97–98% 的顶尖模型。

## 关于这套基准

Razavi-Bench 共有 50 道题：30 道来自 Razavi 文章的第一部分，20 道来自第二部分，其中 46 道附有电路图。每个回答对应一次请求，只包含题目文字和电路图，不带系统提示词，也不能使用工具。排行榜对每个模型的每道题运行三次（共 150 个回答），由最高推理强度的 GPT-6 Luna 对照参考答案和公开的评分标准，按 0–4 分为每个回答评分。总分为平均分除以 4。介绍该方法的论文见 [arXiv (2611.20935)](https://arxiv.org/abs/2611.20935)。

我使用仓库自带的脚本，按同样的流程进行测试：用 `tools/run_direct_qa.py` 连接本地服务器生成回答，再用 `tools/evaluate_answers.py` 通过 OpenRouter 调用 GPT-6 Luna（max）评分。给 150 个回答评分只花了几毛钱美元。

## 运行环境

### 硬件

{{< specs >}}
显卡 | NVIDIA GeForce RTX 4070 Ti SUPER，16 GB
处理器 | Intel Core i7-14700KF，基础频率 3.40 GHz
内存 | 32 GB，6800 MT/s
操作系统 | Windows
{{< /specs >}}

模型通过 llama.cpp 的 `llama serve` 在这台电脑上运行，每次只处理一个请求。27.7 GB 的权重放不进 16 GB 显存，因此专家权重被分配到显卡和 CPU 上：

- 除 41 个模块中 24 个模块的 MoE 专家权重留在系统内存（`--n-cpu-moe 24`）外，其余所有层都放在显卡上（`-ngl all`）。3,072 MiB 的显存缓存用于存放最常用的专家。
- 体积很大的逐层词嵌入表留在 CPU 上，并从硬盘内存映射（`-ot per_layer_token_embd=CPU`）。
- 20 个 CPU 线程、启用 flash attention、q4_0 量化的 KV 缓存，上下文长度 130,000 token。

### 模型文件

{{< specs >}}
仓库 | unsloth/Qwen4-35B-A3B-GGUF（文件夹 UD-Q2_K_XL）
量化 | Unsloth Dynamic UD-Q2_K_XL，使用重要性矩阵（imatrix）校准
张量类型 | 混合：Q8_0、Q5_K、Q4_K、IQ4_XS、IQ4_NL、IQ3_S、IQ3_XXS、BF16、F32
分片 1 | 16.16 GB，911 个张量，约 359 亿个权重
分片 2 | 11.52 GB，逐层词嵌入表
视觉投影器 | mmproj-F16.gguf，0.90 GB，4.47 亿参数的编码器
架构 | 41 个模块，256 个专家、每个 token 激活 8 个，线性注意力与全注意力混合，1 个 MTP 层
原生上下文 | 1,048,576 token
{{< /specs >}}

名字里虽然写着 Q2，但模型只有一部分是 2–3 bit：Unsloth 的动态量化会把敏感的张量保留在 4–8 bit，所以文件总大小达到 27.7 GB。

### 服务器命令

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

采样参数采用模型推荐的思考模式数值。Qwen4 的对话模板提供四档推理强度：`xhigh`、`high`、`low` 和 `off`，默认为 `high`。high 那次运行没有加 `--chat-template-kwargs`，xhigh 那次运行使用上面的完整命令。模板会以一行系统消息的形式把推理强度传给模型。

{{< note type="tip" title="两个坑" >}}
基准脚本发送的 `reasoning` 字段会被 llama.cpp 忽略，所以推理强度必须在服务器端设置。另外，`--reasoning-format deepseek`（较新版本默认的 `auto` 效果相同）会把思考过程从回答中分离出来，这样评分模型只会看到最终回答。
{{< /note >}}

## 详细结果

### 各部分得分

![high 和 xhigh 推理强度下各部分的平均得分，圆点为每次运行的结果](parts.png "柱形为三次运行的平均值，圆点为单次运行结果。")

几次运行之间相差好几个百分点（high 为 59.5–68.0%，xhigh 为 68.0–74.5%），所以排行榜上相差 2–3 个百分点的模型之间的差距在噪声范围内。xhigh 带来的 8 个百分点提升大于这个波动。

### 评分分布

![每档评分（0 到 4）的回答数量](grades.png)

在 xhigh 下，150 个回答中有 82 个得到满分 4 分，high 下为 66 个。完全错误（0 分）的回答几乎没有变化，14 个对 15 个：更多的思考能把部分正确的回答变成正确回答，但很少能挽救一开始就读错电路的回答。

### 逐题变化

![每道题在 high 和 xhigh 下的平均得分，按变化排序](per-question.png "每道题三次运行的平均值。P1 = 第一部分，P2 = 第二部分。")

提升最大的是多步分析类题目（P1-25、P2-10、P2-02、P2-13、P1-10、P1-19）。有五道题得分下降，其中 P1-23 下降最多（1.33 → 0）。P1-06、P1-21 和 P1-23 这三道题在 xhigh 的每次运行中都是 0 分。

### Token 数、耗时与生成速度

![左：生成 token 数与评分。右：每个回答的耗时（分钟）与生成 token 数。](tokens-time.png)

在同一推理强度下，更长的回答并不会得到更高的分数：提升来自推理强度这一设置，而不是少数特别长的回答。由于生成速度基本恒定，耗时几乎随 token 数线性增长。

| 推理强度 | 生成速度（平均） | 最慢 / 最快回答 | 端到端速度 | MTP 草稿接受率 | 每个回答的平均 / 最多 token | 150 个回答总耗时 |
|---|---:|---:|---:|---:|---:|---:|
| high | 106 tok/s | 88 / 116 tok/s | 81 tok/s | 53% | 3,671 / 8,554 | 1.9 小时 |
| xhigh | 107 tok/s | 95 / 117 tok/s | 102 tok/s | 53% | 16,941 / 91,642 | 6.9 小时 |

生成速度是 llama.cpp 自己统计的解码速度。端到端速度是所有生成的 token 除以总耗时，其中包括提示词和图片的处理时间，回答越长，这部分的影响越小。MTP 草稿 token 大约有一半被接受。没有任何回答触及 token 上限（high 为 100k，xhigh 为 120k），全部 300 个回答都是第一次就完成。

## 注意事项

- **与排行榜并非完全可比。**已公布的条目通过 API 以全精度运行，使用各模型的最高推理强度，`max_tokens` 设为模型的输出上限。我的运行是 2 bit 量化，token 上限为 100k–120k。
- **只有三次运行。**每次运行之间相差好几个百分点，排名只能作为大致参考。
- **单一评分模型。**GPT-6 Luna 用同样的方式为每个条目评分，但这仍然是由一个模型给另一个模型打分。

## 复现方法

1. 克隆 [Arcadia-1/razavi-bench](https://github.com/Arcadia-1/razavi-bench)，并按上面的命令启动 `llama serve`。
2. 用 `tools/run_direct_qa.py --base-url http://127.0.0.1:8080/v1` 生成三次运行的回答。脚本要求设置一个 API key 环境变量，填任意值即可。
3. 用 `tools/evaluate_answers.py` 通过 OpenRouter 调用 `openai/gpt-6-luna`，并设置 `--reasoning-effort max` 进行评分。`--concurrency` 请设得低一些（2–4），设高了会触发限流。

## 参考资料

- Razavi-Bench 排行榜：[razavi-bench.tokenzhang.com](https://razavi-bench.tokenzhang.com/)
- 代码与数据：[github.com/Arcadia-1/razavi-bench](https://github.com/Arcadia-1/razavi-bench)
- Z. Zhang, O. Toomey and T. Jang, "Razavi-Bench: Tracking AI Progress in Analog Circuit Reasoning," [arXiv:2611.20935](https://arxiv.org/abs/2611.20935), 2026.
- B. Razavi, "Analog Design Experiments With AI—Part 1 [The Analog Mind]," *IEEE Solid-State Circuits Magazine*, vol. 17, no. 4, pp. 11–15, Fall 2025.
- B. Razavi, "Analog Design Experiments With AI—Part 2 [The Analog Mind]," *IEEE Solid-State Circuits Magazine*, vol. 18, no. 2, pp. 8–13, Spring 2026.
- 模型文件：Unsloth，Hugging Face 上的 Qwen4-35B-A3B-GGUF。
