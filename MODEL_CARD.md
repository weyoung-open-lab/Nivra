# Nivra 1.0 · 模型说明

We Young Open Lab 于 2026 年 12 月 17 日发布，持续优化中。

Nivra 是一套在个人电脑上运行的离线 AI 系统。它把本地模型、文档读取、编程工具和图像视频生成放在一个桌面客户端里。1.0 是模型系统首版，客户端和内部工程版各自使用独立版本号。

[技术宣传片 · 1080p](https://github.com/weyoung-open-lab/Nivra/releases/download/model-v1.0.0/Nivra-1.0-Official-Film.mp4) · [下载首版](https://github.com/weyoung-open-lab/Nivra/releases/tag/model-v1.0.0) · [系统架构](https://github.com/weyoung-open-lab/Nivra/blob/model-v1.0.0/docs/ARCHITECTURE.md) · [安装说明](https://github.com/weyoung-open-lab/Nivra/blob/model-v1.0.0/docs/BUILD.md) · [报告与逐题数据](https://github.com/weyoung-open-lab/Nivra/tree/model-v1.0.0/benchmarks)

## 这个版本包含什么

- **Windows 10 / 11 x64**　沿用 Windows 1.1 Studio 客户端，要求处理器支持 AVX2。通过模型中心选择 Qwen3.5 的 2B、4B 或 9B 量化模型，也可选装图片和视频组件。初次配置时先查看下载量。4B 建议 16 GB 内存，9B 建议 24 GB 或以上。
- **Apple 芯片 Mac**　沿用 macOS 1.0 客户端。建议 macOS 26、至少 16 GB 统一内存并预留 30 GB 磁盘空间。4B 使用 Ollama，9B 使用 MLX。读图由 4B 处理。
- **创作工具**　DreamShaper 8 生成图像，Real-ESRGAN 可用于放大，AnimateDiff Lightning 用于短片。生成视频需要较多内存和时间，建议提前试跑。
- **离线资料**　完整解压后，打开 Start.html 查看操作步骤、技术报告和逐题数据。报告中的图片、样片和成绩表可离线查看。外部文献链接需要联网。

Nivra 1.0 复用公开的基础模型和推理引擎。本次发布没有新增自训练基础权重。公开工作包括桌面交互、文件处理、任务分配、模型管理与创作工具。首版发行包保留原有客户端程序，新增使用指南、模型说明和评测资料。

## 出行前如何验证

1. 在有网络的环境完成所需模型和组件的准备。启动客户端，确认能正常回答一个简短问题。
2. 断开网络，重新打开客户端，读一份不含隐私的测试文档并请求摘要。
3. 需要写代码时，生成一个小函数，再用已知输入核对结果。需要图片或视频时，先生成一张图片或一段短片并保存。
4. 退出应用，检查导出的文件能否在本机打开。Windows 用户请在退出前保存会话中需要的内容。

## 从实测看适用场景

**公开客户端 · 日常编程**　Windows 1.1 的 9B 在 5 道 Python 题中通过 **43/44 个用例**，其中 4 道题通过了所有用例。4B 通过 34/44 个用例，单题中位耗时为 42.8 秒。两个档位都能在本机运行，较小的 4B 在这组测试中等待时间更短。[平台验证](docs/VERIFICATION.md)

**Mac 4.5 工程版 · 代码复核**　在 Apple M5、16 GB 统一内存的 Mac 上，9B 独立完成全部 164 道 HumanEval 函数题。复核保留了首答通过的 145 题，另改对 11 题，最终通过 **156/164（95.1%）**。4B 未调用 9B，验算后通过 **149/164（90.9%）**。验算包含额外推理和本地代码执行。[首答、复核与 GPT-4o 历史对照](benchmarks/humaneval.md)

**早期 Mac 9B 原型 · 数学推理**　AIME 2024 两轮均完成 30 题。提高思考上限后，成绩从 1/30 升至 **9/30（30.0%）**，单题中位耗时从 53.8 秒增至 220.2 秒。Windows 默认模式三档各为 0/30。Windows 9B 深思仅复测两卷首题，答对 2/2。Mac 4.5 工程版暂无全卷成绩。[逐题结果与 GPT-4o 历史对照](benchmarks/README.md#aime-results)

工程版和早期原型分别计分。公开包不含内部专有验算功能，不能用内部数据预测下载版表现。公开的逐题记录可用于复算统计，专有实现、调参配置和原始回答只保留在本地。

## 局限与维护

模型可能误读文字、遗漏长文内容或生成错误代码。请核对重要结论，在隔离环境中测试生成的代码。首次下载、更新组件与打开外部链接需要网络。离线推理不依赖云端模型账号。

我们将持续优化首答质量、响应速度、内存占用、文档读取与图像视频生成。欢迎在 [Issues](https://github.com/weyoung-open-lab/Nivra/issues) 附上平台、版本、内存配置、复现步骤和预期结果。请先移除个人信息、密钥及业务文件。

公开仓库中的原创代码采用 [Apache-2.0](https://github.com/weyoung-open-lab/Nivra/blob/model-v1.0.0/LICENSE)。模型、推理引擎和其他组件遵循[各自许可](https://github.com/weyoung-open-lab/Nivra/blob/model-v1.0.0/THIRD_PARTY.md)。
