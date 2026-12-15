# Nivra 1.1 · Windows 实测与 GPT-4o 历史对比

[下载完整离线报告，含实测图片和视频](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-GPT-4o-Report.html) · [逐题数学记录](aime2024.csv) · [编程评分](coding.csv) · [功能与环境检查](../docs/VERIFICATION.md)

2026-12-15。Windows Server 2022 托管 CPU 测试。每个档位独立运行，使用正式客户端的会话接口和默认模式，关闭深思。每题一次。记录中位用时以帮助估计等待时间，各虚拟机性能存在差异。

| 型号 | 编程用例 | 整题全对 | 编程中位耗时 | AIME 2024 | 数学中位耗时 |
| --- | --- | --- | --- | --- | --- |
| 2B | 9 / 44 | 0 / 5 | 164.5 秒 | 0 / 30（0.0%） | 6.2 秒 |
| 4B | 34 / 44 | 3 / 5 | 42.8 秒 | 0 / 30（0.0%） | 13.7 秒 |
| 9B | 43 / 44 | 4 / 5 | 110.7 秒 | 0 / 30（0.0%） | 28.6 秒 |
| GPT-4o · 2024-11-20 | 未跑同题 | 未跑同题 | 无同机数据 | [13.1%](https://openai.com/index/gpt-4-1/) | 无同机数据 |

**选择建议**　内存 8 GB 可先用 2B 做短问答。16 GB 日常编程可选 4B，这一轮等待时间最短。内存 24 GB 以上、重视边界条件时优先考虑 9B。写实创作另装 Studio 组件，显卡主要影响图片和视频。

**怎样理解和 GPT-4o 的差异**　AIME 2024 要求直接给整数，三档默认模式都答对 0 / 30，低于旧版 GPT-4o 的公开参考值 12% 和 13.1%。9B 开启深思后，两卷首题均由错转对，未用深思跑全卷。 详见 [OpenAI 2024 年报告](https://openai.com/index/learning-to-reason-with-llms/)与[后续对照表](https://openai.com/index/gpt-4-1/)。本次没有重新调用 GPT-4o，双方的提示词、采样、推理预算和评分程序不完全相同。这组数据不能支持整体胜负、速度或性价比排名。

## 在线模型历史参考

| 基准 | Nivra 1.1 · Windows | GPT-4o · 2024-11-20 | Claude 3 Opus · 初代 | Gemini 1.5 Pro |
| --- | --- | --- | --- | --- |
| HumanEval · Python | 未测 | 90.2% | 84.9% | 71.9% |
| MATH · 数学 | 未测 | 68.5% | 60.1% | 58.5% |
| MMLU · 综合知识 | 未测 | 85.7% | 86.8% | 81.9% |
| MGSM · 多语言数学 | 未测 | 90.3% | 90.7% | 88.7% |

数值取自 OpenAI 的 [Simple Evals 汇总表](https://github.com/openai/simple-evals#readme)。Claude 和 Gemini 为表中转引的历史报告值，提示方式可能不同。Nivra 的 44 个编程用例和 AIME 2024 分别独立计分，不能代替 HumanEval 和 MATH。未测项不计零分，也不参与排名。

## 1　编程回归

| 任务 | 2B | 4B | 9B | Mac 9B | GPT-4o 参考 |
| --- | --- | --- | --- | --- | --- |
| 区间合并修复 | 3 / 10 | 4 / 10 | 10 / 10 | 10 / 10 | 未跑同题 |
| 稳定去重 | 0 / 6 | 2 / 6 | 6 / 6 | 5 / 6 | 未跑同题 |
| 中文字符串窗口 | 0 / 10 | 10 / 10 | 9 / 10 | 10 / 10 | 未跑同题 |
| 最少会议室 | 0 / 8 | 8 / 8 | 8 / 8 | 8 / 8 | 未跑同题 |
| 最短路径 | 6 / 10 | 10 / 10 | 10 / 10 | 10 / 10 | 未跑同题 |
| 合计 | 9 / 44 | 34 / 44 | 43 / 44 | 43 / 44 | 未跑同题 |

2B 在稳定去重、字符串窗口和会议室三道题中没有完成代码块。4B 在合并区间时试图修改不可变的元组，去重时解包字段数不一致。9B 仅漏掉空字符串，返回了 None，而用例预期为空字符串。

- [题面与 44 个用例](cases.py) · [采集脚本](windows.py) · [Windows 采集任务](https://github.com/weyoung-open-lab/Nivra/actions/runs/49528739096) · [首轮回答与各用例标记](responses.json) · [汇总](coding.csv)
- 5 个 Python 函数各开新会话，第一题附有合成的 intervals.py。测试用例不传给模型。取首个带 Python 标识的完整代码块，要求输出、外层返回类型与预期相同，输入调用前后相等。缺少代码块或语法错误按该题全错处理，异常按对应用例失败处理。通过样例不能证明复杂度或通用正确性。
- 采集任务不运行模型给出的程序。单独检查后，使用受限的 macOS Python 3.11 子进程评分，限制文件访问、网络、CPU 时间和导入范围。未手工修复答案。用例编号与 cases.py 顺序一致，从 1 起，1 表示通过，0 表示失败。旧 Mac 的记录仅保留分项合计。
- Mac 列为公开发行前的 9B 原型，采用包含规划、实现和复核的流程，稳定去重在同一 ID 和时间戳下出错。该题组曾用于开发调试，属于回归测试。
- OpenAI [公布的 SWE-bench Verified 结果](https://openai.com/index/gpt-4-1/)中，GPT-4o（2024-11-20）为 33.2%。该项要求修复实际代码仓库的问题。本次没有同题的 GPT-4o 答卷，无法将两组成绩换算。

## 2　AIME 2024

**为什么默认模式都是 0 / 30？**　Windows 每题只答一次，直接给整数，最多输出 128 个词元。90 次里，60 次能解析出整数但数值错误，30 次未满足格式要求（2B 10 次、4B 6 次、9B 14 次）。记录保留了解析值与回复哈希，无法从哈希还原格式错误的原文。

| 版本 | I 卷 | II 卷 | 总分 | 比例 | 格式错 | 单题中位耗时 |
| --- | --- | --- | --- | --- | --- | --- |
| Windows 2B | 0 / 15 | 0 / 15 | 0 / 30 | 0.0% | 10 | 6.2 秒 |
| Windows 4B | 0 / 15 | 0 / 15 | 0 / 30 | 0.0% | 6 | 13.7 秒 |
| Windows 9B | 0 / 15 | 0 / 15 | 0 / 30 | 0.0% | 14 | 28.6 秒 |
| Mac 9B · 1,024 | 1 / 15 | 0 / 15 | 1 / 30 | 3.3% | 4 | 53.8 秒 |
| Mac 9B · 4,096 | 4 / 15 | 5 / 15 | 9 / 30 | 30.0% | 10 | 220.2 秒 |
| GPT-4o · 2024 年报告 | 未列 | 未列 | 仅均值 | [12%](https://openai.com/index/learning-to-reason-with-llms/) | 未列 | 未列 |
| GPT-4o · 2024-11-20 | 未列 | 未列 | 仅比例 | [13.1%](https://openai.com/index/gpt-4-1/) | 未列 | 未列 |

OpenAI 在 [2024 年的报告](https://openai.com/index/learning-to-reason-with-llms/)中公布 GPT-4o 在这届 AIME 上平均为 **12%**（1.8 / 15）。[后续对照表](https://openai.com/index/gpt-4-1/)列出 **GPT-4o（2024-11-20）为 13.1%**。两项数据分别保留，不折算成单轮答对题数。

旧 Mac 原型在 Apple M5、16 GB 内存下使用 9B 四位量化模型。先用 1,024 词元思考预算，再提高到 4,096 完整重跑。第二轮的 30% 高于两项历史参考值。两轮采用种子 42、思考温度 0.6、作答温度 0.24、短答案上限 128 词元。全部记录分开列出，不跨轮择优。原型成绩不代表发行版。公开题可能出现在后发模型训练资料中，30 题中每题约占 3.3 个百分点。

### 输出长度调整前后

初测发现 2B 有 8 题耗时超过 200 秒且未给出合规整数。1.1 对识别为只需单个整数的普通文本请求设定 128 个输出词元上限。此调整在看到首轮数据后进行，随后三档全部重测。首轮和本版分开列出，不按题挑选。总用时为逐题耗时相加，排除下载和排队。不同运行器、采样与题目执行顺序也会影响用时。

| 型号 | 调整前 | 本版 | 原总用时 | 本版总用时 | 原最慢单题 | 本版最慢单题 | GPT-4o 参考 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2B | 0 / 30 | 0 / 30 | 1836.9 秒 | 225.3 秒 | 214.0 秒 | 12.4 秒 | 无同机数据 |
| 4B | 0 / 30 | 0 / 30 | 514.5 秒 | 428.4 秒 | 29.0 秒 | 24.5 秒 | 无同机数据 |

调整前的 9B 作业触及 60 分钟时限，留下 [8 道部分记录](before-cap-9B-partial.csv)，其中一题耗时 1,695.4 秒。其余 22 题没有结果。该轮不计整卷成绩，也不用于速度排名。调整后 9B 两卷 30 题均已完成。 [调整前的完整记录](before-cap.csv) · [初测任务](https://github.com/weyoung-open-lab/Nivra/actions/runs/49528927036)

### 开启 9B 深思的单独检查

| 题号 | 参考答案 | 9B 默认 | 用时 | 9B 深思 | 用时 | GPT-4o 参考 |
| --- | --- | --- | --- | --- | --- | --- |
| I · 1 | 204 | 90 | 32.1 秒 | 204 | 553.1 秒 | 无逐题记录 |
| II · 1 | 73 | 142 | 19.8 秒 | 73 | 431.5 秒 | 无逐题记录 |

另取两卷第一题，用 Windows 9B 深思模式各回答一次，思考预算上限为 2,048 词元。两题均答对，仅用来观察切换模式后的答案与等待时间，不合入 30 题总分。[记录](reasoning.csv) · [任务](https://github.com/weyoung-open-lab/Nivra/actions/runs/49531000777)

### 可复查的计分方法

- [题库](https://huggingface.co/datasets/HuggingFaceH4/aime_2024) · [评测脚本](math_eval.py) · [Windows 运行记录](https://github.com/weyoung-open-lab/Nivra/actions/runs/49534614112) · [90 次默认回答与两轮 Mac 历史记录](aime2024.csv)
- 每题单独发送下列指令和题目正文，不提供答案、解答、历史或工具。仅接受单独的 0 至 999 整数或符合格式的 boxed 整数。允许前导零和约定的数学定界符。其余回答全部计错。CSV 中空白答案代表格式错误。正确列 1 表示答对，0 表示答错。Windows 回复包含 SHA-256，旧 Mac 没有保留完整回复哈希。
- 题库按 URL、题目和答案排序后核对 SHA-256，见脚本。记录保留原题链接，不在本仓库转载题目或解答。

> `Solve the following math problem. Return only the final integer between 0 and 999 in \boxed{} with no other text.`

## 3　鹈鹕骑车 · 同一句 SVG 提示

[公开题目](https://github.com/simonw/pelican-bicycle)　`Generate an SVG of a pelican riding a bicycle`

| 型号 | 首次输出 | 耗时 | 观察 |
| --- | --- | --- | --- |
| 2B | 未得到完整静态图 | 162.5 秒 | 输出在路径坐标中途截断，缺少 SVG 结束标签。保留失败记录。 |
| 4B | [静态渲染](samples/4B-bike.png) | 126.5 秒 | 能看出正面的鸟和两个轮子。喙偏短，车架不完整，脚踏不清晰。 |
| 9B | [静态渲染](samples/9B-bike.png) | 277.1 秒 | 能看出长喙、双轮和地面。红色车身呈方块状，脚与脚踏的接触难以辨认。 |
| GPT-4o | [看同题原作](https://github.com/simonw/pelican-bicycle/blob/d1e52fb889513a67b583ccce6535d80339220bd8/gpt-4o.svg) | 未列 | 有双轮与车架，腿与踏板衔接不清。 |

[SVG 用时与输出校验值](svg.csv) · [GPT-4o 公开原作，2024-10-25](https://github.com/simonw/pelican-bicycle/blob/d1e52fb889513a67b583ccce6535d80339220bd8/gpt-4o.svg)可见双轮、三角车架和有翅膀的鸟。腿与踏板衔接不清。来源没有标明精确模型快照。可分别观察鸟喙、车架、鸟与座位的接触、脚与踏板的关系。提取首个完整 SVG，经静态检查后使用 resvg 渲染为 PNG，忽略系统字体，未手工修复代码或选择最佳种子。此处比较语言模型生成图形代码的能力。[后来发布的 4o 原生图片生成](https://openai.com/index/introducing-4o-image-generation/)采用不同流程，不能由此评估。

还可查看同一提示词下的 [Claude 3 Opus](https://github.com/simonw/pelican-bicycle#claude-3-opus) 和 [Gemini 1.5 Pro 002](https://github.com/simonw/pelican-bicycle#gemini-15-pro-002)。这些作品只供目视比较，不计作图片生成或视频得分。

## 4　写实图片与视频

| Windows CPU · 4B 辅助翻译 | 旧 Mac · 鹈鹕样例 | GPT-4o 参考 |
| --- | --- | --- |
| ![海岸图片](samples/windows-photo.png) | ![海边鹈鹕和橙色自行车](samples/pelican.png) | [ChatGPT 图像示例](https://openai.com/index/introducing-4o-image-generation/)，无同题样图 |
| [5 秒帆船视频](samples/windows-sail.mp4) | [10 秒鹈鹕短片](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-Mac-Pelican-10s.mp4) | [GPT-4o API 不支持视频](https://developers.openai.com/api/docs/models/gpt-4o) |

- **图片**　Windows 标准模式，种子 87，中文描述“一艘红色小帆船在蓝色海面上航行，阳光，海岸山脉”。4B 翻译后用 DreamShaper 8 生成 512 × 512 PNG，16 步，268 秒。海岸、海浪和天空可见，缺少明确的红帆船，红色集中在岸上。导出成功，主体还原不佳。
- **视频**　单独使用英文帆船场景描述，种子 87，AnimateDiff Lightning，4 步。384 × 384，8 fps，40 帧，5 秒，1,324 秒。首尾帧不同，帆船可见，船身和背景轮廓会变化。原始文件保留，不经后期修饰。[测试输入](../tests/installed.py) · [Windows 任务](https://github.com/weyoung-open-lab/Nivra/actions/runs/49525377659)
- **旧 Mac**　此前选定的扩散样例里，鸟的轮廓与橙色轮圈清楚，车座空着，脚踏接触不清。两段短片均重新解码，448 × 320，8 fps，5 秒为 40 帧，10 秒为 80 帧。历史 5 秒实测为 47 秒。另一次水彩图实测为 16.3 秒，4B 简短问答为 2.1 秒。
- Windows 的 6 至 10 秒已验证分段算法与帧数，本轮端到端只生成 5 秒。没有 NVIDIA 实机性能数据。没有同输入同规格的 GPT-4o 视频，无法为视频质量与用时作横向排名。

## 5　复测

按照[构建指南](../docs/BUILD.md)准备 Windows x64 客户端，或在 GitHub Actions 先构建 Windows 引擎，向 [编程和 SVG](../.github/workflows/bench.yml)、[数学](../.github/workflows/math.yml)、[深思](../.github/workflows/reason.yml)、[媒体验证](../.github/workflows/validate.yml) 传入该次成功构建的运行编号。测试机需要先联网获取依赖、模型和公开题库。实际推理均调用本地模型。

9B 默认模式按卷分别运行，每道题独立加载。Windows 使用 Qwen3.5 Q4_K_M、llama.cpp CPU、最多 4 线程、温度 0.32，未固定文字采样种子。每题用时包含启动进程与加载模型，不含初次下载、离线评分或排队时间。复跑可能有不同输出。程序支持的格式和限制详见[验证范围](../docs/VERIFICATION.md)。

WE YOUNG · Nivra 是本地应用与多模型集成，基础模型的归属和许可见[第三方说明](../THIRD_PARTY.md)。
