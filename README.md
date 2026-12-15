<p align="center"><img src="assets/nivra.png" width="100" alt="Nivra"></p>
<h1 align="center">Nivra · WE YOUNG</h1>
<p align="center"><b>随身携带的离线 AI 创作工作室</b><br>在本机读文档、写代码、画图、做短片。没有网络时，也能继续工作。</p>
<p align="center"><a href="https://github.com/weyoung-open-lab/Nivra/releases/tag/v1.1.0">Windows 1.1</a>　·　<a href="https://github.com/weyoung-open-lab/Nivra/releases/tag/v1.0.0">Mac 1.0</a>　·　<a href="benchmarks/README.md">实测与 GPT-4o 对比</a>　·　<a href="docs/ARCHITECTURE.md">系统架构</a>　·　<a href="docs/BUILD.md">安装与离线迁移</a>　·　<a href="THIRD_PARTY.md">模型与许可</a></p>

## Windows 1.1 · 按电脑配置选一个包

Windows 10 / 11 x64，处理器需支持 AVX2。右键选择**全部解压**，双击 **Nivra.exe**。无需预装 Python、Ollama 或登录账号。四个包使用同一客户端，首次默认选择不同。安装后可以在右上角 **模型中心** 加装或切换组件。

| 电脑配置建议 | 下载 | 适合做什么 | 首次准备 |
| --- | --- | --- | --- |
| 8 GB 内存，轻薄本 | [2B 离线版](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-Windows-x64-2B-Offline.zip) | 日常对话、文件摘要、看图 | 约 1.98 GB，已内置模型，可直接断网 |
| 16 GB 内存，办公和编程 | [4B 均衡版](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-Windows-x64-4B.zip) | 中文写作、代码、图文理解 | 启动后安装约 3.41 GB，或导入两卷 |
| 建议 24 GB 以上内存 | [9B 深思版](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-Windows-x64-9B.zip) | 较长上下文、复杂代码和推理 | 启动后安装约 6.60 GB，或导入四卷 |
| 建议 16–32 GB 内存，NVIDIA 显存 8 GB 以上 | [Studio 写实创作版](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-Windows-x64-Studio.zip) | 选配 2B / 4B / 9B，写实图片和 5–10 秒 MP4 | 4B 加 CUDA 全套约 9.36 GB，9B 加 CUDA 全套约 12.55 GB |

**选装方式**　4B、9B、Studio 是小型启动包。客户端先读取本机内存、可用磁盘空间和能识别到的 NVIDIA 显存，显示下载量。确认后才联网下载。4B 和 9B 也支持[离线分卷导入](docs/BUILD.md#offline)。准备好后，关闭应用并将整个目录带到兼容的 Windows 电脑上使用。

**没有独立显卡也可以用。** 对话与读图在 CPU 上运行。写实创作可选 CPU 或 NVIDIA CUDA 12.8。CPU 视频生成和 9B 深思都可能等待较长时间。显存不足、驱动不兼容或使用其他品牌显卡时请选择 CPU。显存和内存建议仅用于选型，实际性能取决于硬件、画质、时长和后台负载。

![Nivra 1.1 Windows 客户端](docs/windows.png)

## 本地创作能力

| 功能 | Windows 1.1 | macOS 1.0 |
| --- | --- | --- |
| 写作、代码与读图 | Qwen3.5 2B / 4B / 9B Q4_K_M，各自匹配 F16 视觉投影，9B 可切换深思 | Qwen3.5 4B · Ollama，9B 4-bit · MLX，附图使用 4B |
| 文件 | 文字型 PDF、DOCX、XLS(X)、PPT(X)、文本与代码 | 另支持系统 OCR、扫描 PDF 和旧版 Word |
| 写实图片 | DreamShaper 8，精细模式可用 Real-ESRGAN 2× 放大 | 同一图像管线，Apple MPS 加速 |
| 扩散视频 | AnimateDiff Lightning，重叠窗口去噪，5–10 秒、8 fps、MP4 | 同一分段管线，另有短预览 |
| 矢量创作 | 插画 PNG 和图层动画 WebM | PNG 与 MP4 |
| 保存 | 刷新或退出会清除临时会话，请主动保存文件 | 对话、草稿、作品保存在应用支持目录 |

写实模式是独立的扩散推理，需先在模型中心安装。只需矢量创作时可以跳过这部分。所有模型均在本机推理，不会调用云端模型作为后备。各平台的推理引擎、量化和算力不同，结果和速度会有差异。

## 实测与旧版 GPT-4o 对比

| 型号 | 编程用例 | 整题全对 | 编程中位耗时 | AIME 2024 | 数学中位耗时 |
| --- | --- | --- | --- | --- | --- |
| 2B | 9 / 44 | 0 / 5 | 164.5 秒 | 0 / 30（0.0%） | 6.2 秒 |
| 4B | 34 / 44 | 3 / 5 | 42.8 秒 | 0 / 30（0.0%） | 13.7 秒 |
| 9B | 43 / 44 | 4 / 5 | 110.7 秒 | 0 / 30（0.0%） | 28.6 秒 |

[下载离线测试报告，内含原图和 5 秒视频](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-Benchmarks.html) · [评分方法与原始数据](benchmarks/README.md) · [10 秒 Mac 鹈鹕样片](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-Mac-Pelican-10s.mp4)

Windows 默认模式，每题一次。AIME 2024 要求直接给整数，三档默认模式都答对 0 / 30，低于旧版 GPT-4o 的公开参考值 12% 和 13.1%。9B 开启深思后，两卷首题均由错转对，未用深思跑全卷。 参考 [2024 年报告](https://openai.com/index/learning-to-reason-with-llms/)和 [2024-11-20 快照数据](https://openai.com/index/gpt-4-1/)。本次没有重新调用 GPT-4o，不能据此判断整体胜负。

Windows 托管 CPU 生成 512 × 512 图片用时 4 分 28 秒，5 秒 MP4 用时 22 分 4 秒。图片未清楚还原要求的红帆船，视频存在形变。未测 NVIDIA 实机速度。也可在客户端左下角打开 **测试与 GPT-4o 对比**。

## macOS · Apple 芯片

[下载 Mac 1.0 安装包](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.0.0/Nivra-1.0.0-macOS-arm64.zip)。建议 macOS 26、至少 16 GB 统一内存，预留 30 GB。首次运行 **Install.command** 需要网络，安装完成后可断网打开 **Nivra.app**。此次 1.1 更新仅针对 Windows。

请使用发行包，GitHub 自动提供的 Source code ZIP 只包含源码。Windows 未商业签名，Mac 采用本地签名，尚未经过 Apple 公证。下载后核对 [Windows 校验清单](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/SHA256SUMS.txt) 或 [Mac 校验清单](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.0.0/SHA256SUMS.txt)，遵守设备的安全策略。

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
