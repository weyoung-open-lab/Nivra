<p align="center"><img src="assets/nivra.png" width="92" alt="Nivra"></p>
<h1 align="center">Nivra 1.0 · WE YOUNG</h1>
<p align="center"><b>随身携带的离线 AI 创作工作室</b><br>在本机读文档、写代码、画图、做短片。装好所需组件后，断网也能继续工作。</p>
<p align="center"><a href="https://github.com/weyoung-open-lab/Nivra/releases/tag/model-v1.0.0"><b>下载 Nivra 1.0</b></a>　·　<a href="MODEL_CARD.md">模型说明</a>　·　<a href="#humaneval">编程评测</a>　·　<a href="#aime-2024">数学推理</a>　·　<a href="#samples">图片与视频</a>　·　<a href="docs/BUILD.md">离线安装</a>　·　<a href="docs/ARCHITECTURE.md">系统架构</a></p>

<a id="film"></a>
<p align="center"><a href="https://github.com/weyoung-open-lab/Nivra/releases/download/model-v1.0.0/Nivra-1.0-Official-Film.mp4"><img width="100%" src="assets/nivra-technical-film.webp" alt="Nivra 技术宣传片《断网之后，AI 还能做什么？》节选。点击下载完整版"></a></p>
<p align="center"><a href="https://github.com/weyoung-open-lab/Nivra/releases/download/model-v1.0.0/Nivra-1.0-Official-Film.mp4"><b>下载完整技术宣传片</b></a>　·　1080p　·　1 分 03 秒　·　MP4</p>

一片雷雨挡住航线，飞机怎么绕过去？看 Nivra 4B 在本机修复 A* 寻路代码，再看它生成鹈鹕骑车的短片。片尾展示了 9B 在 164 道 HumanEval 编程题上的首答和复核结果，并列出 GPT-4o、Claude 和 DeepSeek 等模型的公开成绩。[查看测试条件与数据来源](#humaneval)

**2026 年 12 月 17 日 · Nivra 1.0 正式发布，持续优化中。** 这是 We Young Open Lab 的首个 Nivra 模型系统版本。我们会继续提高代码首答准确率，缩短等待时间，降低内存占用，并改进文档读取、图片和视频生成。后续实测结果会更新在[技术报告](benchmarks/README.md)中。欢迎通过 [Issues](https://github.com/weyoung-open-lab/Nivra/issues) 反馈使用体验。

**下载首版**　[Windows x64 · Studio](https://github.com/weyoung-open-lab/Nivra/releases/download/model-v1.0.0/Nivra-1.0-Windows-x64-Studio.zip)　·　[Mac · Apple 芯片](https://github.com/weyoung-open-lab/Nivra/releases/download/model-v1.0.0/Nivra-1.0-macOS-arm64.zip)　·　[只下载离线评测包](https://github.com/weyoung-open-lab/Nivra/releases/download/model-v1.0.0/Nivra-1.0-Report.zip)　·　[校验文件](https://github.com/weyoung-open-lab/Nivra/releases/download/model-v1.0.0/SHA256SUMS.txt)

完整解压后打开 `Start.html`。首版沿用 Windows 1.1 和 macOS 1.0 公开客户端。首次使用需联网准备模型，Windows 也可[选用内置 2B 的离线包或分卷导入](#windows-11--按电脑配置选一个包)。[Mac 安装说明](#macos--apple-芯片)

Nivra 使用 **Qwen3.5** 处理对话、编程和读图，使用 **DreamShaper 8** 与 **AnimateDiff Lightning** 生成图片和短片。下方 HumanEval 成绩来自内部 Mac 4.5 工程版。公开包不含该版的专有验算功能，不能用这些分数代表下载版表现。

<a name="实测与旧版-gpt-4o-对比"></a>

## Benchmarks

**公开客户端**　Windows 1.1 的 9B 在 5 道编程题中通过 43/44 个用例，其中 4 道题通过了所有用例。4B 通过 34/44 个用例，单题中位耗时 42.8 秒。[逐题看代码表现](#coding)

**本机研究结果**　在 16 GB 内存的 Mac 上，4.5 工程版 9B 复核后通过 **95.1%** 的 HumanEval 题目。早期 9B 原型在 [AIME 2024](#aime-2024) 长推理全卷中答对 **9/30（30.0%）**，Windows 默认模式为 0/30。各版本分别计分。

### HumanEval

#### 离线编程与公开模型对照

一台 **16 GB Mac** 跑完 164 道 Python 题。Nivra 9B 首答通过 **145** 题，本机验算和复核后通过 **156** 题，原先答对的题全部保留。

| 模型 | HumanEval | 测试说明 |
| --- | ---: | --- |
| **Nivra 9B · 4.5** | **88.4% → 95.1%** | 首答 → 本机复核 |
| Nivra 4B · 4.5 | 86.6% → 90.9% | 首答 → 本机验算 |
| GPT-4o | 91.0% | 2024-05-13 · [Simple Evals](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/README.md#benchmark-results) |
| GPT-4.1 | 94.5% | 2025-04-14 · [Simple Evals](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/README.md#benchmark-results) |
| GPT-5 | 95.73% | 第三方零样本 · [论文表 3](https://arxiv.org/html/2512.09679v1#S5.T3) |
| o4-mini | 97.3% | 标准档 · [Simple Evals](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/README.md#benchmark-results) |
| Claude 3 Opus | 84.9% | 初代 · [Simple Evals](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/README.md#benchmark-results) |
| Claude 3.5 Sonnet | 92.0% | 3.5 · [Simple Evals](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/README.md#benchmark-results) |
| DeepSeek-V3 | 91.5% | 原版题集 · [EvalPlus](https://github.com/evalplus/evalplus.github.io/blob/87418456d3a8c2bc6265f24ff91d2dd0e7993f4b/results.json#L302-L313) |
| Qwen2.5-Coder | 92.1% | 32B-Instruct · [EvalPlus](https://github.com/evalplus/evalplus.github.io/blob/87418456d3a8c2bc6265f24ff91d2dd0e7993f4b/results.json#L206-L217) |
| Gemini 1.5 Pro | 89.0% | 002 · [EvalPlus](https://github.com/evalplus/evalplus.github.io/blob/87418456d3a8c2bc6265f24ff91d2dd0e7993f4b/results.json#L326-L337) |

Nivra 数据来自内部工程版，复核会使用额外推理和本地代码执行。公开客户端不含该功能。外部成绩来自不同测评，只供参考，不能据此判断整体能力排名。

[查看 32 组外部成绩与出处](benchmarks/humaneval.md#其他模型的公开成绩) · [逐题核对 Nivra 9B](benchmarks/humaneval-45-review.csv) · [下载参考数据 CSV](benchmarks/humaneval-references.csv)

#### 4.5 · 9B 和 4B 函数验算

2026-12-16 至 2026-12-17 · Mac 工程版 · Apple M5 / 16 GB · Python 3.11 · 每组 164 题

**9B 复核版**　在 164 道 Python 函数题中，首答通过 145 题。复核保留了这 145 题，另改对 11 题，最终通过 **156/164（95.1%）**。与 4.4 相比，首答多通过 12 题，最终多通过 1 题。单题总耗时中位数从 78.7 秒降至 58.7 秒，缩短 25.4%。首答中位耗时从 7.2 秒增至 37.7 秒。

**4B**　全程只用 4B，首答通过 142 题，验算后通过 **149/164（90.9%）**。单题总耗时中位数为 44.3 秒，比 9B 复核版短 14.4 秒。验算改对 11 题，改错 4 题，净增 7 题。

| Nivra · Mac | 首答通过 | 验算后通过 | 单题总耗时 | 比 GPT-4o 首发版¹ |
| --- | ---: | ---: | ---: | ---: |
| 9B · 4.4 | 133 题（81.1%） | 155 题（94.5%） | 78.7 秒 | +3.5 |
| 9B · 4.5 | 145 题（88.4%） | 154 题（93.9%） | 74.1 秒 | +2.9 |
| 9B · 4.5 复核 | 145 题（88.4%） | 156 题（95.1%） | 58.7 秒 | +4.1 |
| 4B · 4.5 | 142 题（86.6%） | 149 题（90.9%） | 44.3 秒 | -0.1 |

¹ 差值按验算通过率减去 GPT-4o 首发版的 91.0% 计算，单位为百分点。总耗时取单题中位数，已含首答。

GPT-4o 首发版为 91.0%，2024 年 11 月版为 90.2%。分数来自 [OpenAI Simple Evals](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/README.md#benchmark-results)。Nivra 验算时可追加推理并在本机运行代码，外部模型的提示和计算预算不同，分数只供参考。

9B 复核版达到三个预设目标，设为 4.5 工程版的函数验算默认选项。4.4 和 4.5 标准版仍可选。三轮均使用相同的公开题。独立重跑可以检查结果能否复现，不能替代对未见题目的测试。运行负载和调度不同，时间差仅供本机参考。

<details>
<summary>复测前的补充实验</summary>

9B 追加复核后通过 156/164 题（95.1%）。与 4.5 原结果相比，改对 2 题，改错 0 题。沿用同一批首答，单独计分。[逐题记录](benchmarks/humaneval-45-extra.csv)

</details>

[完整报告与 16 组模型参考](benchmarks/humaneval.md) · [复核版逐题成绩](benchmarks/humaneval-45-review.csv) · [标准版逐题成绩](benchmarks/humaneval-45.csv) · [补充实验](benchmarks/humaneval-45-extra.csv) · [离线报告原文件，另存为 HTML](https://github.com/weyoung-open-lab/Nivra/raw/refs/heads/main/benchmarks/report.html) · [查看原报告存档](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-4.5-HumanEval-Report.html)

<details>
<summary>查看 4.4 验算和 4.2 权重实验</summary>

#### 9B 函数验算 · 4.4

2026-12-16 · Apple M5 · 16 GB · 本机工程版。三组均使用同一份 Qwen3.5-9B 4 位权重。

**验算后通过 155/164（94.5%），高于两版 GPT-4o 的历史公开值。与原版首答相比，多通过 15 题。** 新首答为 133/164（81.1%），比原版首答少通过 7 题。验算把 24 道错误首答改对，也把 2 道正确首答改错。单题中位耗时从新首答的 7.2 秒增至 78.7 秒。

| Nivra 9B · Mac | 通过 | 通过率 | 对 GPT-4o 首发版 | 对 GPT-4o 11 月版 | 对初代 Opus | 中位耗时 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.2 · 原版首答 | 140 / 164 | 85.4% | -5.6 | -4.8 | +0.5 | 12.6 秒 |
| 4.4 · 新首答 | 133 / 164 | 81.1% | -9.9 | -9.1 | -3.8 | 7.2 秒 |
| 4.4 · 验算后 | 155 / 164 | 94.5% | +3.5 | +4.3 | +9.6 | 78.7 秒 |

“验算后”记录的是额外推理和本地执行后的系统成绩。每道题只提交一份最终实现，未依据正式测试结果选择答案。 首发 GPT-4o（2024-05-13）为 91.0%，GPT-4o（2024-11-20）为 90.2%，初代 Claude 3 Opus 为 84.9%。来源为 [OpenAI Simple Evals](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/README.md)。差值单位为百分点。在线模型未在本机重跑，提示、采样、运行环境和计算预算不同。 结果只描述这份公开 Python 题库上的表现，不能证明整体能力领先。公开题目可能出现在预训练数据中。

[技术报告](benchmarks/humaneval.md) · [逐题记录](benchmarks/verified-9b.csv) · [下载新版离线报告](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-4.4-HumanEval-9B-Report.html)

#### 4.2 权重调整实验 · 历史记录

Apple M5 · 16 GB · Python 3.11。Nivra 4.2 本地工程版的两档编程后端各跑两轮，每轮 164 题，共 656 份首答。

**原版 9B 通过 140 题（85.4%），比初代 Opus 的公开值高 0.5 个百分点，比 11 月版和首发版 GPT-4o 分别低 4.8 和 5.6 个百分点。调整后两个档位的中位用时都缩短了，但各少通过 12 题。客户端保留原权重。**

| Nivra · Mac | 通过 | 通过率 | 对初代 Opus | 对 GPT-4o 11 月版 | 对 GPT-4o 首发版 | 耗时中位数 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4B · 调整前 | 132 / 164 | 80.5% | -4.4 | -9.7 | -10.5 | 29.6 秒 |
| 4B · 调整后 | 120 / 164 | 73.2% | -11.7 | -17.0 | -17.8 | 16.9 秒 |
| 9B · 调整前 | 140 / 164 | 85.4% | +0.5 | -4.8 | -5.6 | 12.6 秒 |
| 9B · 调整后 | 128 / 164 | 78.0% | -6.9 | -12.2 | -13.0 | 7.3 秒 |

初代 Claude 3 Opus 为 84.9%，GPT-4o 2024-11-20 为 90.2%，首发 GPT-4o 2024-05-13 为 91.0%。数据来自 [OpenAI Simple Evals 汇总表](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/README.md)。差值单位为百分点，按表中一位小数计算。在线模型仅引用历史成绩，未在本机同条件重测。

这是本机工程版的单函数编程测试。公开安装包、完整 Agent、图片和视频能力都不在本次结论范围内。候选权重和训练配置仅在本地保留。

[技术报告与逐题变化](benchmarks/humaneval.md) · [164 题 × 4 轮记录](benchmarks/humaneval.csv) · [下载 4.2 实验报告](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-HumanEval-164-Report.html)

</details>

### 修复预演

团队为 Nivra 开发了「修复预演」。它会先在断网副本里试验小改动，核对原有测试，再把可用方案放到差异预览中。如果两种改法都通过，客户端会尝试用一个具体输入展示行为差异。用户选定并确认后才会写入。

| 本机流程 | 验证通过 | 项目中位用时 | 8 个项目总用时 |
| --- | ---: | ---: | ---: |
| 4.2 · 4B 模型修复 | 7 / 8 | 12.40 秒 | 115.18 秒 |
| 4.3 · 仅预演 | 6 / 8 | 0.42 秒 | 3.29 秒 |
| 4.3 · 预演后按需调用 4B | 7 / 8 | 0.28 秒 | 46.48 秒 |
| GPT-4o | 未跑同题 | 无同机数据 | 无同机数据 |

在这 8 个自编项目中，旧版和新组合流程均通过 7 个。总耗时从 115.18 秒降到 46.48 秒，减少 59.6%。其中 6 个项目仅靠预演完成，金额单位转换需要模型接手，两种完整流程都没修好字段解析。 [逐项目数据](benchmarks/repair.csv) · [评测方法](benchmarks/humaneval.md#修复预演)

本组为 Mac 4.3 工程版的专项测试，未计入 HumanEval。样本量小，耗时变化只适用于本轮项目。

### Windows 1.1

**2026 年 12 月 15 日 · Windows 1.1**　同一组 5 道 Python 题、44 个固定用例、30 道 AIME 2024 数学题。每题新建会话，关闭深思，只评首次回答。计时包含启动和载入模型，排除下载时间。

| 模型 | 编程用例 | 整题全对 | 编程中位耗时 | AIME 2024 · 默认 | 数学中位耗时 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2B | 9 / 44 | 0 / 5 | 164.5 秒 | 0 / 30 | 6.2 秒 |
| 4B | 34 / 44 | 3 / 5 | **42.8 秒** | 0 / 30 | 13.7 秒 |
| 9B | **43 / 44** | 4 / 5 | 110.7 秒 | 0 / 30 | 28.6 秒 |
| GPT-4o · 2024-11-20 | 未跑同题 | 未跑同题 | 无同机数据 | [13.1%](https://openai.com/index/gpt-4-1/) | 无同机数据 |

**怎么选**　日常编程可以从 4B 开始，本轮单题中位耗时最短。内存充足、重视边界条件时可选 9B。2B 有三次没能写完代码块，更适合轻量问答。三档分别使用 Windows Server 2022 托管 CPU 测试机，实际用时会随硬件和负载变化。

**开启深思后**　Windows 9B 在两卷首题上从 0/2 变为 2/2，只复测了这两题。完整的 30 题长推理记录来自 Mac 9B 原型，详见 [AIME 2024 与 GPT-4o 历史参考](#aime-2024)。

[编程](#coding) · [数学与 GPT-4o](#aime-2024) · [鹈鹕骑车](#svg) · [写实创作](#samples) · [功能与离线验证](#verification) · [下载 Windows 1.1 原始报告 · HTML](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-GPT-4o-Report.html)

### 在线模型历史参考

| 基准 | Nivra · 各平台 | GPT-4o · 2024-11-20 | Claude 3 Opus · 初代 | Gemini 1.5 Pro |
| --- | --- | --- | --- | --- |
| [HumanEval · Python](benchmarks/humaneval.md) | Mac 4.5 验算后 4B 90.9% / 9B 复核 95.1% · Windows 未测 | 90.2% | 84.9% | 71.9% |
| [AIME 2024](#aime-2024) | Mac 9B 原型长推理 30.0% · Windows 默认 0.0% · 4.5 未测 | [13.1%](https://openai.com/index/gpt-4-1/) | 此处未列 | 此处未列 |
| MATH · 数学 | 未测 | 68.5% | 60.1% | 58.5% |
| MMLU · 综合知识 | 未测 | 85.7% | 86.8% | 81.9% |
| MGSM · 多语言数学 | 未测 | 90.3% | 90.7% | 88.7% |

AIME 参考值见该行链接，其余在线模型数值取自 OpenAI 的 [Simple Evals 汇总表](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/README.md#benchmark-results)。Claude 和 Gemini 为表中转引的历史报告值，提示方式可能不同。Nivra 的 44 个编程用例和 AIME 2024 分别独立计分，不能代替 HumanEval 和 MATH。未测项不计零分，也不参与排名。

### Coding

每格列出通过的用例数与单题用时。Mac 列来自公开发行前的 9B 原型，采用了规划和复核步骤。

| 任务 | 2B | 4B | 9B | Mac 原型 9B | GPT-4o 参考 |
| --- | ---: | ---: | ---: | ---: | --- |
| 区间合并修复 | 3 / 10 · 21.7 秒 | 4 / 10 · 42.8 秒 | 10 / 10 · 109.5 秒 | 10 / 10 · 46.7 秒 | 未跑同题 |
| 稳定去重 | 0 / 6 · 166.9 秒 | 2 / 6 · 74.0 秒 | 6 / 6 · 157.2 秒 | 5 / 6 · 89.5 秒 | 未跑同题 |
| 中文字符串窗口 | 0 / 10 · 166.0 秒 | 10 / 10 · 36.4 秒 | 9 / 10 · 81.8 秒 | 10 / 10 · 60.4 秒 | 未跑同题 |
| 最少会议室 | 0 / 8 · 164.5 秒 | 8 / 8 · 37.4 秒 | 8 / 8 · 130.8 秒 | 8 / 8 · 38.7 秒 | 未跑同题 |
| 最短路径 | 6 / 10 · 27.7 秒 | 10 / 10 · 47.0 秒 | 10 / 10 · 110.7 秒 | 10 / 10 · 32.4 秒 | 未跑同题 |
| **合计** | **9 / 44** | **34 / 44** | **43 / 44** | **43 / 44** | 未跑同题 |

- **2B** 的去重、字符串窗口和会议室三题缺少完整代码块，按该题全错处理。
- **4B** 合并区间时尝试修改元组，去重时解包的字段数不一致。
- **9B** 只漏掉一个空字符串用例，返回 `None`，用例要求返回 `""`。Mac 原型漏掉的则是同一 ID 和时间戳下保留最后一行的情况。

<details>
<summary><b>逐项查看 44 个用例的通过情况与判分规则</b></summary>

从左到右与[用例列表](benchmarks/cases.py)的顺序相同。✓ 表示通过，× 表示失败。

| 函数 | 2B | 4B | 9B | GPT-4o 参考 |
| --- | ---: | ---: | ---: | --- |
| merge_intervals | `✓×✓××✓××××` | `✓×✓××✓✓×××` | `✓✓✓✓✓✓✓✓✓✓` | 未跑同题 |
| latest | `××××××` | `✓✓××××` | `✓✓✓✓✓✓` | 未跑同题 |
| unique_span | `××××××××××` | `✓✓✓✓✓✓✓✓✓✓` | `×✓✓✓✓✓✓✓✓✓` | 未跑同题 |
| rooms | `××××××××` | `✓✓✓✓✓✓✓✓` | `✓✓✓✓✓✓✓✓` | 未跑同题 |
| distance | `✓✓✓××✓✓✓××` | `✓✓✓✓✓✓✓✓✓✓` | `✓✓✓✓✓✓✓✓✓✓` | 未跑同题 |

第一题提供待修复的合成文件，其余题只给题面。用例没有传给模型。取第一个完整的 Python 代码块，检查输出值、外层返回类型和输入是否保持不变。代码经检查后在限制文件、网络和 CPU 时间的独立进程中评分，未手动修改模型答案。

这些题用于开发回归，不代表复杂工程的完成率。OpenAI 在 [SWE-bench Verified 上给出的 GPT-4o（2024-11-20）成绩为 33.2%](https://openai.com/index/gpt-4-1/)，测试的是修复真实仓库问题的能力，不能与上面的 44 个用例直接换算。

[首轮代码与判分](benchmarks/responses.json) · [分项 CSV](benchmarks/coding.csv) · [采集脚本](benchmarks/windows.py) · [Windows 运行记录](https://github.com/weyoung-open-lab/Nivra/actions/runs/49528739096)

</details>

### AIME 2024

**Mac 9B 原型在 16 GB 内存上完成两轮全卷，长推理多答对 8 题。** 思考上限从 1,024 增至 4,096 个词元后，正确率从 3.3% 升到 **30.0%**，单题中位耗时从 53.8 秒增至 220.2 秒。格式错误也从 4 题增至 10 题。

Windows 2B、4B、9B 默认模式各为 **0/30**。Windows 9B 深思仅复测两题，Mac 4.5 工程版 4B 和 9B 均无 AIME 全卷成绩。

两卷各 15 题。只接受规定格式的 0 至 999 整数，格式错误也计入总题数。

| 版本与思考预算 | I 卷 | II 卷 | 合计 | 正确率 | 格式错误 | 中位耗时 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mac 原型 9B · 4,096 | 4 / 15 | 5 / 15 | 9 / 30 | 30.0% | 10 | 220.2 秒 |
| Mac 原型 9B · 1,024 | 1 / 15 | 0 / 15 | 1 / 30 | 3.3% | 4 | 53.8 秒 |
| Windows 2B | 0 / 15 | 0 / 15 | 0 / 30 | 0.0% | 10 | 6.2 秒 |
| Windows 4B | 0 / 15 | 0 / 15 | 0 / 30 | 0.0% | 6 | 13.7 秒 |
| Windows 9B | 0 / 15 | 0 / 15 | 0 / 30 | 0.0% | 14 | 28.6 秒 |
| GPT-4o · 2024 年报告 | 未列 | 未列 | 仅均值 | [12%](https://openai.com/index/learning-to-reason-with-llms/) | 未列 | 未列 |
| GPT-4o · 2024-11-20 | 未列 | 未列 | 仅比例 | [13.1%](https://openai.com/index/gpt-4-1/) | 未列 | 未列 |

Mac 9B 原型长推理的 30.0% 比 [GPT-4o 2024-11-20 的历史值 13.1%](https://openai.com/index/gpt-4-1/) 高 16.9 个百分点。提示、计算预算、抽样和计分方式不同，未在同一条件下对测。

**多答对了哪些题？**　长推理保留了短推理答对的 I 卷第 2 题，另外答对 I 卷第 1、6、7 题和 II 卷第 1、2、3、4、13 题。两轮都计入全部 30 题，各自独立评分。 [逐题成绩](benchmarks/aime2024.csv)

**默认模式的限制**　Windows 默认模式关闭深思，每题直接回答一次，输出上限为 128 个词元。三档合计 90 次作答，其中 60 次整数数值错误，30 次格式不符。仅修正输出格式无法解决全部问题。

**9B 深思复测**　取两卷第一题，分别使用最多 2,048 个思考词元。结果单列，不并入默认成绩。

| 题号 | 答案 | 9B 默认 | 用时 | 9B 深思 | 用时 | GPT-4o 参考 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| I · 1 | 204 | 90 | 32.1 秒 | **204 ✓** | 553.1 秒 | 无逐题记录 |
| II · 1 | 73 | 142 | 19.8 秒 | **73 ✓** | 431.5 秒 | 无逐题记录 |

**数学评测计划**　计划让 4B 和 9B 分别完成两卷 30 题。先记录独立推导的首答，再用本地工具复算，通过多条解题路径交叉检查，提交前校验整数格式。届时将分别报告首答和最终成绩、改对和改错的题数、格式错误和等待时间。**9B 的目标为 15/30（50%），尚未实测。**

[测试方法和时间对照](benchmarks/README.md#aime-results) · [两题深思记录](benchmarks/reasoning.csv)

<details>
<summary><b>展开全部 30 道题的答案与用时</b></summary>

每格为“回答 · 秒数”。✓ 表示答对，— 表示格式无效。点击题号可查看原题。

**I 卷**

| 题号 | 答案 | 2B | 4B | 9B | Mac 1,024 | Mac 4,096 | GPT-4o 参考 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [1](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_1) | 204 | — · 12.4 | 120 · 14.8 | 90 · 32.1 | 144 · 70.6 | **✓ 204** · 183.8 | 无逐题记录 |
| [2](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_2) | 25 | — · 5.4 | — · 12.5 | 50 · 25.5 | **✓ 25** · 62.3 | **✓ 25** · 216.2 | 无逐题记录 |
| [3](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_3) | 809 | 162 · 6.3 | — · 14.2 | — · 29.0 | 168 · 50.1 | — · 222.1 | 无逐题记录 |
| [4](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_4) | 116 | — · 12.0 | 14 · 15.0 | — · 47.9 | 15 · 51.5 | — · 224.0 | 无逐题记录 |
| [5](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_5) | 104 | — · 11.6 | 45 · 13.3 | 13 · 27.7 | 16 · 52.3 | 107 · 223.8 | 无逐题记录 |
| [6](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_6) | 294 | — · 5.4 | — · 12.8 | 120 · 25.8 | 150 · 52.1 | **✓ 294** · 213.0 | 无逐题记录 |
| [7](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_7) | 540 | 138 · 5.3 | — · 12.5 | — · 55.4 | 150 · 50.4 | **✓ 540** · 219.1 | 无逐题记录 |
| [8](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_8) | 197 | — · 12.0 | — · 13.7 | 8 · 28.7 | 125 · 52.5 | — · 231.6 | 无逐题记录 |
| [9](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_9) | 480 | 240 · 6.2 | 192 · 13.3 | 960 · 28.5 | — · 59.5 | — · 220.9 | 无逐题记录 |
| [10](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_10) | 113 | 13 · 6.1 | 29 · 14.0 | — · 59.9 | 17 · 61.2 | 11 · 215.9 | 无逐题记录 |
| [11](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_11) | 371 | 200 · 5.6 | 16 · 13.2 | — · 58.1 | 17 · 60.1 | 128 · 216.6 | 无逐题记录 |
| [12](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_12) | 385 | 2 · 5.7 | 12 · 13.2 | 4 · 27.3 | 16 · 59.9 | 12 · 223.2 | 无逐题记录 |
| [13](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_13) | 110 | 1 · 5.5 | 1 · 12.8 | 4 · 26.3 | 17 · 60.2 | — · 232.8 | 无逐题记录 |
| [14](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_14) | 104 | — · 12.4 | 42 · 15.6 | — · 63.2 | 15 · 61.1 | — · 223.9 | 无逐题记录 |
| [15](https://artofproblemsolving.com/wiki/index.php/2024_AIME_I_Problems/Problem_15) | 721 | — · 11.8 | 22 · 14.2 | — · 59.2 | 152 · 63.3 | 657 · 227.3 | 无逐题记录 |

**II 卷**

| 题号 | 答案 | 2B | 4B | 9B | Mac 1,024 | Mac 4,096 | GPT-4o 参考 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [1](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_1) | 73 | 195 · 6.2 | 12 · 14.8 | 142 · 19.8 | 195 · 51.7 | **✓ 73** · 224.3 | 无逐题记录 |
| [2](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_2) | 236 | 105 · 5.8 | — · 13.7 | 117 · 18.2 | 180 · 52.2 | **✓ 236** · 213.0 | 无逐题记录 |
| [3](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_3) | 45 | 1 · 6.5 | 12 · 15.2 | — · 41.3 | 1 · 53.8 | **✓ 45** · 212.7 | 无逐题记录 |
| [4](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_4) | 33 | — · 12.3 | 15 · 15.5 | 3 · 21.1 | 1 · 53.2 | **✓ 33** · 214.3 | 无逐题记录 |
| [5](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_5) | 80 | 100 · 5.4 | 40 · 12.3 | 100 · 18.0 | — · 58.6 | 100 · 215.1 | 无逐题记录 |
| [6](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_6) | 55 | — · 5.6 | 12 · 12.4 | — · 35.7 | 15 · 52.6 | — · 222.9 | 无逐题记录 |
| [7](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_7) | 699 | 999 · 5.6 | 12 · 12.8 | — · 17.5 | 1 · 52.9 | — · 222.7 | 无逐题记录 |
| [8](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_8) | 127 | 1 · 9.8 | 125 · 24.5 | — · 42.9 | 1 · 54.0 | 10 · 220.3 | 无逐题记录 |
| [9](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_9) | 902 | 125 · 6.2 | 125 · 13.8 | 4 · 18.9 | 1 · 54.0 | 1 · 219.0 | 无逐题记录 |
| [10](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_10) | 468 | 13 · 5.6 | 104 · 12.7 | 60 · 17.0 | 169 · 51.4 | 240 · 220.0 | 无逐题记录 |
| [11](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_11) | 601 | 1 · 5.8 | 1 · 13.4 | — · 37.4 | 1 · 52.1 | 101 · 214.0 | 无逐题记录 |
| [12](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_12) | 23 | 13 · 7.3 | 15 · 17.1 | — · 43.0 | — · 60.5 | — · 221.1 | 无逐题记录 |
| [13](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_13) | 321 | 80 · 5.7 | 800 · 12.9 | 768 · 17.9 | 999 · 52.5 | **✓ 321** · 214.3 | 无逐题记录 |
| [14](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_14) | 211 | 10 · 6.7 | 10 · 15.7 | — · 40.2 | — · 58.0 | — · 219.4 | 无逐题记录 |
| [15](https://artofproblemsolving.com/wiki/index.php/2024_AIME_II_Problems/Problem_15) | 315 | 15 · 7.1 | 12 · 16.5 | 14 · 22.9 | 12 · 53.9 | 15 · 221.8 | 无逐题记录 |

每次只传入固定指令与题干，不附解答、参考答案、历史对话或工具。Windows 使用 Q4_K_M、llama.cpp CPU、最多 4 线程、温度 0.32，未固定文字采样种子。9B 按卷运行。Mac 原型使用 Apple M5、16 GB 内存。

[公开题库](https://huggingface.co/datasets/HuggingFaceH4/aime_2024) · [逐题 CSV](benchmarks/aime2024.csv) · [深思 CSV](benchmarks/reasoning.csv) · [评分脚本](benchmarks/math_eval.py) · [默认模式运行记录](https://github.com/weyoung-open-lab/Nivra/actions/runs/49534614112) · [深思运行记录](https://github.com/weyoung-open-lab/Nivra/actions/runs/49531000777)

</details>

<details>
<summary><b>输出长度调整前后与超时记录</b></summary>

初测时，2B 有 8 道题耗时超过 200 秒且未返回合规整数。1.1 对普通模式中明确要求单个整数的请求采用 128 个输出词元上限。调整后重新测试全部三档。两次运行的机器与采样结果可能有差异。

| 型号 | 调整前累计 | 本版累计 | 原最慢单题 | 本版最慢单题 | 答对题数 | GPT-4o 参考 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2B | 1,836.9 秒 | 225.3 秒 | 214.0 秒 | 12.4 秒 | 0 → 0 | 无同机数据 |
| 4B | 514.5 秒 | 428.4 秒 | 29.0 秒 | 24.5 秒 | 0 → 0 | 无同机数据 |

调整前的 9B 作业到达 60 分钟时限，只有 8 道记录，其中 2 道格式无效，单题最长用时 1,695.4 秒。其余 22 题没有结果，不计算整卷成绩。调整后 9B 已完成两卷 30 题。

**调整前逐题记录**　每格为“回答 · 秒数”。— 表示格式无效。

| 题号 | 答案 | 原 2B | 原 4B | 原 9B | GPT-4o 参考 |
| --- | ---: | ---: | ---: | ---: | --- |
| I · 1 | 204 | 360 · 7.9 | 108 · 18.5 | 未完成 | 无逐题记录 |
| I · 2 | 25 | 100 · 6.4 | — · 14.7 | 未完成 | 无逐题记录 |
| I · 3 | 809 | — · 7.7 | 574 · 16.3 | 未完成 | 无逐题记录 |
| I · 4 | 116 | — · 209.6 | 10 · 17.6 | 未完成 | 无逐题记录 |
| I · 5 | 104 | 107 · 7.2 | 10 · 15.8 | 未完成 | 无逐题记录 |
| I · 6 | 294 | 100 · 7.0 | — · 15.2 | 未完成 | 无逐题记录 |
| I · 7 | 540 | — · 206.9 | 104 · 14.8 | 未完成 | 无逐题记录 |
| I · 8 | 197 | — · 208.3 | — · 16.7 | 未完成 | 无逐题记录 |
| I · 9 | 480 | 120 · 6.9 | 96 · 16.0 | 未完成 | 无逐题记录 |
| I · 10 | 113 | 14 · 7.2 | 101 · 17.5 | 未完成 | 无逐题记录 |
| I · 11 | 371 | 100 · 7.1 | 11 · 15.9 | 未完成 | 无逐题记录 |
| I · 12 | 385 | 1 · 6.8 | 24 · 16.4 | 未完成 | 无逐题记录 |
| I · 13 | 110 | 1 · 6.5 | 1 · 15.6 | 未完成 | 无逐题记录 |
| I · 14 | 104 | 102 · 7.9 | 10 · 19.0 | 未完成 | 无逐题记录 |
| I · 15 | 721 | — · 208.1 | 20 · 16.8 | 未完成 | 无逐题记录 |
| II · 1 | 73 | 18 · 7.6 | 102 · 17.5 | — · 354.1 | 无逐题记录 |
| II · 2 | 236 | 75 · 6.8 | 270 · 15.7 | 135 · 27.7 | 无逐题记录 |
| II · 3 | 45 | 1 · 8.1 | 10 · 18.5 | 未完成 | 无逐题记录 |
| II · 4 | 33 | — · 208.1 | 12 · 18.5 | 未完成 | 无逐题记录 |
| II · 5 | 80 | 200 · 6.7 | 120 · 15.0 | 未完成 | 无逐题记录 |
| II · 6 | 55 | — · 6.8 | 128 · 15.2 | 未完成 | 无逐题记录 |
| II · 7 | 699 | 999 · 6.7 | 3 · 15.6 | 未完成 | 无逐题记录 |
| II · 8 | 127 | — · 214.0 | 18 · 29.0 | 未完成 | 无逐题记录 |
| II · 9 | 902 | 25 · 7.2 | 125 · 17.2 | 未完成 | 无逐题记录 |
| II · 10 | 468 | 13 · 6.9 | 210 · 15.2 | 112 · 26.1 | 无逐题记录 |
| II · 11 | 601 | 10 · 7.8 | 3 · 15.7 | — · 1,695.4 | 无逐题记录 |
| II · 12 | 23 | — · 213.0 | 19 · 20.4 | 13 · 37.8 | 无逐题记录 |
| II · 13 | 321 | — · 208.9 | 728 · 15.4 | 200 · 26.7 | 无逐题记录 |
| II · 14 | 211 | 13 · 8.1 | 10 · 18.5 | 11 · 33.2 | 无逐题记录 |
| II · 15 | 315 | 10 · 8.7 | 132 · 20.3 | 42 · 35.1 | 无逐题记录 |

[2B 与 4B 初测](benchmarks/before-cap.csv) · [9B 部分记录](benchmarks/before-cap-9B-partial.csv) · [原始任务](https://github.com/weyoung-open-lab/Nivra/actions/runs/49528927036)

</details>

### SVG

[鹈鹕骑车测试](https://github.com/simonw/pelican-bicycle)要求语言模型写 SVG 代码。三档收到相同的提示词，取首个完整 SVG 做静态渲染，不补写缺失的图形。

> `Generate an SVG of a pelican riding a bicycle`

| 4B · 126.5 秒 | 9B · 277.1 秒 | GPT-4o · 2024 年样例 |
| :---: | :---: | --- |
| <img src="benchmarks/samples/4B-bike.png" width="350" alt="4B 画出的正面小鸟和双轮"> | <img src="benchmarks/samples/9B-bike.png" width="350" alt="9B 画出的长喙、双轮和方形红车身"> | [看同题原作](https://github.com/simonw/pelican-bicycle/blob/d1e52fb889513a67b583ccce6535d80339220bd8/gpt-4o.svg) |
| 正面小鸟和双轮清楚，喙偏短，车架不完整。 | 有长喙，车身像方块，脚和踏板没有清楚接上。 | 双轮和车架可辨，腿与踏板衔接不清。 |

**2B · 162.5 秒**　路径坐标中途截断，缺少 SVG 结束标签，未得到完整静态图。[查看三档用时和校验值](benchmarks/svg.csv)

**[GPT-4o 同题原作 ↗](https://github.com/simonw/pelican-bicycle/blob/d1e52fb889513a67b583ccce6535d80339220bd8/gpt-4o.svg)**　Simon Willison 保存的 2024 年样例能看出双轮、三角车架和有翅膀的鸟，腿与踏板衔接不清。来源未标明具体快照。这里只比较图形代码，不能据此评价后来发布的 [4o 原生图片生成](https://openai.com/index/introducing-4o-image-generation/)。

还可查看同一提示词下的 [Claude 3 Opus](https://github.com/simonw/pelican-bicycle#claude-3-opus) 和 [Gemini 1.5 Pro 002](https://github.com/simonw/pelican-bicycle#gemini-15-pro-002)。这些作品只供目视比较，不计作图片生成或视频得分。

### Samples

**图片与视频**　点击图片查看原图，点击视频截帧可打开或下载 MP4。Windows 的海岸图和帆船视频分别使用不同的提示词。

| Windows · 4B 辅助翻译的写实图片 | Windows · 5 秒视频 | GPT-4o 参考 |
| :---: | :---: | --- |
| <a href="benchmarks/samples/windows-photo.png"><img src="benchmarks/samples/windows-photo.png" width="345" alt="Windows 生成的海岸、红色岩石与浪花"></a> | <a href="https://raw.githubusercontent.com/weyoung-open-lab/Nivra/v1.1.0/benchmarks/samples/windows-sail.mp4"><img src="docs/windows-sail-frame.png" width="345" alt="Windows 帆船样片截帧，点击打开 5 秒视频"></a> | [ChatGPT 图像示例](https://openai.com/index/introducing-4o-image-generation/)，无同题样图 |
| [海岸原图](benchmarks/samples/windows-photo.png) · 512 × 512 PNG<br>CPU 用时 **4 分 28 秒** | [▶ 帆船原片](https://raw.githubusercontent.com/weyoung-open-lab/Nivra/v1.1.0/benchmarks/samples/windows-sail.mp4) · 384 × 384 MP4<br>CPU 用时 **22 分 4 秒** · 40 帧 | [GPT-4o API 不支持视频](https://developers.openai.com/api/docs/models/gpt-4o) |
| 要求画红帆船，海岸和浪花清晰，但没有清楚可辨的红帆船。 | 帆船和远山可辨，船身、桅杆和山体轮廓会变化。 | 无同机速度与同规格质量数据 |

| Mac 原型 · 鹈鹕骑车图片 | Mac 原型 · 10 秒视频 | GPT-4o 参考 |
| :---: | :---: | --- |
| <a href="benchmarks/samples/pelican.png"><img src="benchmarks/samples/pelican.png" width="345" alt="海边的白色鹈鹕和橙色自行车"></a> | <a href="https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-Mac-Pelican-10s.mp4"><img src="docs/mac-pelican-frame.png" width="345" alt="鹈鹕骑车样片截帧，点击打开 10 秒视频"></a> | [ChatGPT 图像示例](https://openai.com/index/introducing-4o-image-generation/)，无同题样图 |
| [鹈鹕样图](benchmarks/samples/pelican.png) · 鸟和车轮清楚，车座空着，脚踏接触不清。 | [▶ 鹈鹕骑车原片](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-Mac-Pelican-10s.mp4) · 448 × 320 MP4<br>8 fps · 80 帧 | [GPT-4o API 不支持视频](https://developers.openai.com/api/docs/models/gpt-4o) |

Windows 已实际生成 5 秒扩散视频。6 至 10 秒逐档检查了帧数和窗口拼接，尚未完成 10 秒全流程生成实测。Mac 原型另有 5 秒、40 帧的鹈鹕短片，实测用时 47 秒。没有同规格的 GPT-4o 视频可作对照。

<details>
<summary><b>查看生成参数、提示词与 Mac 原型耗时</b></summary>

- Windows 图片使用标准画质和种子 87。4B 将“一艘红色小帆船在蓝色海面上航行，阳光，海岸山脉”译成英文，DreamShaper 8 生成 16 步。
- Windows 视频使用种子 87，AnimateDiff Lightning 生成 4 步，16 帧重叠窗口。输入为 `a sailboat on a calm ocean, blue sky and distant mountains, daylight, cinematic, wide shot`。8 fps，解码得到 40 帧，首尾帧不同。
- Mac 原型两段视频均为 448 × 320、8 fps。其他单次测试中，4B 简短问答耗时 2.1 秒，中文描述转水彩图耗时 16.3 秒，本地工具计算 13 × 19 得到 247，约用 0.07 秒。这些输入和 Windows 测试不同，无法计算跨平台加速比。

[测试脚本](tests/installed.py) · [Windows 运行记录](https://github.com/weyoung-open-lab/Nivra/actions/runs/49525377659) · [原始样例目录](benchmarks/samples)

</details>

### Verification

**Windows 最终构建通过 24 项自动检查**，包括 14 项核心功能、7 项安装与配置、3 项报告一致性检查。[构建与校验日志](https://github.com/weyoung-open-lab/Nivra/actions/runs/49537486596)

| 项目 | 实际验证范围 | GPT-4o 参考 |
| --- | --- | --- |
| 对话与读图 | 2B、4B、9B 都按要求回复 Nivra，并正确识别纯红色测试图。该项只检查图像输入和基本识别。 | [支持图文输入](https://developers.openai.com/api/docs/models/gpt-4o)，未跑同题 |
| 9B 深思 | 23 × 17 得到 391，托管 CPU 约用 296 秒，界面未显示思考标签。 | 无同设置结果 |
| 图片与文件 | [14 项检查](tests/test_core.py)覆盖文字型 PDF、DOCX、XLSX、PPTX、长文、混合附件、JPEG / PNG / TIFF / WebP、空白与加密 PDF、本地工具、语法和错误处理。 | 无同文件测试 |
| 安装与配置 | [7 项检查](tests/test_packs.py)覆盖模拟内存推荐、下载量、目录与下载授权、断点续传、视觉组件、取消和离线导入。4B 两卷、9B 四卷重组后的哈希与上游一致。[分卷验证](https://github.com/weyoung-open-lab/Nivra/actions/runs/49526064095) | [在线 API](https://developers.openai.com/api/docs/models/gpt-4o)，不适用 |
| 浏览器与离线报告 | [页面交互](tests/browser.cjs)、[离线导入与切换](tests/import_browser.py)、[3 项数据核对](tests/test_report.py)通过。独立报告断网后可以展开 30 道题并播放 5 秒视频。 | 本机功能不适用 |
| 创作组件 | [时间轴](tests/test_timeline.py)验证 5 至 10 秒的窗口与帧数。Real-ESRGAN 在 CPU 上将 64 × 64 放大到 128 × 128。CUDA 12.8 只验证安装、导入和 FFmpeg 可用，[未测 NVIDIA 实机性能](https://github.com/weyoung-open-lab/Nivra/actions/runs/49526868510)。 | 未跑同题 |

<details>
<summary><b>离线验证边界与 1.0 历史验收</b></summary>

安装后启用本地推理。测试限制了 Windows 父进程的非回环连接，浏览器测试未发现外部页面请求。这些检查未在操作系统级断开整台 Windows 虚拟机，也未逐一审计所有子进程。出行前建议在目标机器上关闭网络后完整试用。

1.0 的 Windows 2B 离线版通过启动器、文本、读图和工具检查，另用矢量图层导出可解码的 640 × 640、24 fps、5 秒 WebM，共 120 帧。Mac 1.0 在已有模型的环境完成编译、签名检查、GPU、编码组件、计算器和 4B 问答自检，未在全新 Mac 上重走所有下载步骤。

[完整验证记录](docs/VERIFICATION.md) · [安全与隐私](SECURITY.md) · [测试方法与全部数据](benchmarks/README.md)

</details>

[↑ 回到评测概览](#benchmarks) · [离线报告，含图片与视频](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-GPT-4o-Report.html)

---

## Windows 1.1 · 按电脑配置选一个包

Windows 10 / 11 x64，处理器需支持 AVX2。右键选择**全部解压**，双击 **Nivra.exe**。无需预装 Python、Ollama 或登录账号。四个包使用同一客户端，首次默认选择不同。安装后可以在右上角 **模型中心** 加装或切换组件。

| 电脑配置建议 | 下载 | 适合做什么 | 首次准备 |
| --- | --- | --- | --- |
| 8 GB 内存，轻薄本 | [2B 离线版](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-Windows-x64-2B-Offline.zip) | 日常对话、文件摘要、看图 | 约 1.98 GB，已内置模型，可直接断网 |
| 16 GB 内存，办公和编程 | [4B 均衡版](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-Windows-x64-4B.zip) | 中文写作、代码、图文理解 | 启动后安装约 3.41 GB，或导入两卷 |
| 建议 24 GB 以上内存 | [9B 深思版](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-Windows-x64-9B.zip) | 较长上下文、复杂代码和推理 | 启动后安装约 6.60 GB，或导入四卷 |
| 建议 16–32 GB 内存，NVIDIA 显存 8 GB 以上 | [Studio 写实创作版](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-Windows-x64-Studio.zip) | 选配 2B / 4B / 9B，写实图片和 5–10 秒 MP4 | 4B 加 CUDA 全套约 9.36 GB，9B 加 CUDA 全套约 12.55 GB |
| GPT-4o · 参考 | [在线服务](https://developers.openai.com/api/docs/models/gpt-4o) | 不提供 Nivra 离线包 | 无对应本地配置 |

**选装方式**　4B、9B、Studio 启动包各约 30 MB。客户端先读取本机内存、可用磁盘空间和能识别到的 NVIDIA 显存，显示下载量。确认后才联网下载。4B 和 9B 也支持[离线分卷导入](docs/BUILD.md#offline)。准备好后，关闭应用并将整个目录带到兼容的 Windows 电脑上使用。

**没有独立显卡也可以用。** 对话与读图在 CPU 上运行。写实创作可选 CPU 或 NVIDIA CUDA 12.8。CPU 视频生成和 9B 深思都可能等待较长时间。显存不足、驱动不兼容或使用其他品牌显卡时请选择 CPU。显存和内存建议仅用于选型，实际性能取决于硬件、画质、时长和后台负载。

<details>
<summary>查看 Windows 1.1 客户端界面</summary>

![Nivra 1.1 Windows 客户端](docs/windows.png)

</details>

## macOS · Apple 芯片

[下载 Mac 1.0 安装包](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.0.0/Nivra-1.0.0-macOS-arm64.zip)。建议 macOS 26、至少 16 GB 统一内存，预留 30 GB。首次运行 **Install.command** 需要网络，安装完成后可断网打开 **Nivra.app**。此次 1.1 更新仅针对 Windows。

请使用发行包，GitHub 自动提供的 Source code ZIP 只包含源码。Windows 未商业签名，Mac 采用本地签名，尚未经过 Apple 公证。下载后核对 [Windows 校验清单](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/SHA256SUMS.txt) 或 [Mac 校验清单](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.0.0/SHA256SUMS.txt)，遵守设备的安全策略。

## 本地创作能力

| 功能 | Windows 1.1 | macOS 1.0 | GPT-4o 参考 |
| --- | --- | --- | --- |
| 写作、代码与读图 | Qwen3.5 2B / 4B / 9B Q4_K_M，各自匹配 F16 视觉投影，9B 可切换深思 | Qwen3.5 4B · Ollama，9B 4-bit · MLX，附图使用 4B | [支持图文输入](https://developers.openai.com/api/docs/models/gpt-4o)，未跑同题 |
| 文件 | 文字型 PDF、DOCX、XLS(X)、PPT(X)、文本与代码 | 另支持系统 OCR、扫描 PDF 和旧版 Word | 未测同一文档流程 |
| 写实图片 | DreamShaper 8，精细模式可用 Real-ESRGAN 2× 放大 | 同一图像管线，Apple MPS 加速 | [ChatGPT 后续图像能力](https://openai.com/index/introducing-4o-image-generation/) |
| 扩散视频 | AnimateDiff Lightning，重叠窗口去噪，5–10 秒、8 fps、MP4 | 同一分段管线，另有短预览 | [API 不支持视频](https://developers.openai.com/api/docs/models/gpt-4o) |
| 矢量创作 | 插画 PNG 和图层动画 WebM | PNG 与 MP4 | [看同题原作](https://github.com/simonw/pelican-bicycle/blob/d1e52fb889513a67b583ccce6535d80339220bd8/gpt-4o.svg) |
| 保存 | 刷新或退出会清除临时会话，请主动保存文件 | 对话、草稿、作品保存在应用支持目录 | 本地客户端功能不适用 |

写实模式是独立的扩散推理，需先在模型中心安装。只需矢量创作时可以跳过这部分。所有模型均在本机推理，不会调用云端模型作为后备。各平台的推理引擎、量化和算力不同，结果和速度会有差异。

## 先试这几件事

- 拖入会议纪要或表格，输入“按负责人整理行动清单，标出原文页码或工作表行号”。一次最多 8 个文件，其中图片最多 4 张。长文会按问题摘选。
- 输入“用 Python 写一个只预览重复文件的脚本，附两个测试”，可以单独复制代码。语法检查不运行生成的程序。
- 试试 `/calc (128+72)*0.85`、`/json {"total":170}` 或 `/check print("Nivra")`。这些请求由本地工具处理，无需加载大模型。
- 选择生成视频和矢量创作模式，试试“一艘红帆船在碧蓝海面上航行，远处有山”。图层动画采用程序化运动，复杂动作或精细文字可能不准确。

出行前，断开网络后打开应用，分别试一次普通问答、图片理解和你需要的创作模式。计算器能工作只说明工具可用，不能代替模型测试。

## Nivra 做了什么

Nivra 是一个独立的桌面应用和本地推理系统。原创部分包括交互界面、任务分流、文档摘选、代码复核、资源调度、图层动画与长视频分段处理。基础模型来自 Qwen 等开源或开放权重项目。开发过程使用了 AI 编程辅助。

```mermaid
flowchart TD
  A["macOS · SwiftUI"] --> C["本地任务与输入路由"]
  B["Windows · Go 启动器与本机界面"] --> C
  C --> D["文件与图像预处理"]
  C --> E["计算器 / JSON / 语法检查"]
  C --> F["创作任务"]
  D --> G["Qwen3.5 本地推理"]
  F --> H["SVG 白名单与图层渲染"]
  F --> I["DreamShaper / AnimateDiff"]
  G --> J["流式回答与本地导出"]
  E --> J
  H --> J
  I --> J
```

[架构文档](docs/ARCHITECTURE.md) 描述两个平台各自的进程边界、请求格式、模型加载、内存策略和数据保存位置。另见 [安全与隐私](SECURITY.md) 和 [验证记录](docs/VERIFICATION.md)。

## 署名与授权

**WE YOUNG · We Young Open Lab**

杭州未泱纪元科技有限公司　·　四川永霜学术网络科技有限公司　·　宜宾永霜医学实验室有限公司

原创代码采用 [Apache-2.0](LICENSE)，保留 [NOTICE](NOTICE)。模型、编解码器、推理引擎和依赖适用[各自的许可](THIRD_PARTY.md)。
