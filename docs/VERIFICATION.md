# Nivra 1.1 · Windows 验证记录

[完整评测和旧版 GPT-4o 对比](../benchmarks/README.md) · [逐题记录](../benchmarks/aime2024.csv) · [编程评分](../benchmarks/coding.csv)

以下是 1.1 发行前的检查。客户端验收使用合成文件，数学使用公开试题。结果用于确认特定路径能运行，不能据此比较模型排名或保证所有设备的速度。

| 范围 | 方法与结果 | GPT-4o 参考 |
| --- | --- | --- |
| [四种 Windows 包](https://github.com/weyoung-open-lab/Nivra/actions/runs/49526689236) | Windows Server 2022 上构建，解压后逐一运行启动器自测。2B 内置包实测问答和读图。4B、9B、Studio 小型启动包运行安装前的工具、页面资源和渲染自测。初次构建 10 个核心测试、6 个安装测试通过。[含报告的最终构建](https://github.com/weyoung-open-lab/Nivra/actions/runs/49537486596)通过 14 项核心检查、7 项安装与配置检查和 3 项报告检查。 | [在线 API](https://developers.openai.com/api/docs/models/gpt-4o)，不适用 |
| [4B 和 9B 推理](https://github.com/weyoung-open-lab/Nivra/actions/runs/49525377659) | 使用内嵌 Python 安装模型，核对权重和视觉投影的 SHA-256。两者都按要求返回 Nivra，均将合成红色图片识别为红色。9B 深思模式算出 23 × 17 = 391，未显示思考标签。该次 CPU 深思测试耗时约 5 分钟，日常对话建议先关闭深思。 | [支持图文输入](https://developers.openai.com/api/docs/models/gpt-4o)，未跑同题 |
| [Windows Studio 端到端](https://github.com/weyoung-open-lab/Nivra/actions/runs/49525377659) | 4B 辅助翻译，CPU 出图 512 × 512、268 秒。独立英文输入生成 384 × 384、8 fps、40 帧 MP4，用时 1,324 秒，首尾帧不同。图中未清晰出现指定的红帆船，视频存在形变。[原图](../benchmarks/samples/windows-photo.png) · [5 秒原片](../benchmarks/samples/windows-sail.mp4) | 无同规格生成数据 |
| [离线模型分卷](https://github.com/weyoung-open-lab/Nivra/actions/runs/49526064095) | 4B 两卷、9B 四卷，分别从上游文件拆分，随后只使用分卷还原两个完整文件，再次验证各自的 SHA-256 与上游一致。 | [在线 API](https://developers.openai.com/api/docs/models/gpt-4o)，不适用 |
| [CUDA 运行时](https://github.com/weyoung-open-lab/Nivra/actions/runs/49526868510) | 在 Windows 嵌入环境中校验、展开并导入 PyTorch 2.11.0+cu128、Stable Diffusion、AnimateDiff 管线，检查 FFmpeg 可用。该机器没有 CUDA 硬件，未实测 NVIDIA 加速、峰值显存和驱动兼容性。 | [在线 API](https://developers.openai.com/api/docs/models/gpt-4o)，不适用 |
| 本机操作界面 | [Chrome 交互](../tests/browser.cjs) 和[离线导入流程](../tests/import_browser.py) 通过。测试用微型合成分卷操作实际回环接口，覆盖离线导入、型号切换、9B 深思开关和缺少写实组件时的安装提示。另验证了离线报告入口、内嵌图片、5 秒视频元数据、30 行数学答案、移动与桌面宽度。 | 未测该界面 |
| 时间轴与放大 | [时间轴测试](../tests/test_timeline.py) 用轻量替身验证 5 至 10 秒逐档的帧数和重叠窗口权重。Real-ESRGAN CPU 路径在本地独立验证了 64 × 64 到 128 × 128 的 2× 放大。 | 未测该流程 |

### 数学任务与超时

[调整前的 9B 作业](https://github.com/weyoung-open-lab/Nivra/actions/runs/49528927036)在 60 分钟后中止，已归档 [8 道部分记录](../benchmarks/before-cap-9B-partial.csv)。发行版针对明确要求只输出单个整数的日常对话限制输出长度，用[新版测试](https://github.com/weyoung-open-lab/Nivra/actions/runs/49534614112)重跑三档各 30 题。9B 按卷运行，其他条件详见[测试报告](../benchmarks/README.md)。额外的两道深思检查单列，未混入总分。

### 如何看待离线验证

Windows 只在用户同意安装时拉取模型。客户端向回环地址传递请求，语言后端使用 `--offline`，扩散组件从本机目录加载。4B、9B 和 Studio 的验收在安装完成后通过 Python 审计钩子限制父进程的非回环连接。浏览器测试检查外部页面请求。这些检查未在操作系统级断开整台 Windows 虚拟机或审计每个子进程的网络包。出行前建议在目标机器上关闭网络后完整试用一次。

### 性能和兼容性边界

- 托管测试使用 Windows Server 2022 和 CPU，无法代表每种 Windows 10 / 11 设备、浏览器环境和显卡驱动。窗口交互另用 Chrome 测试，启动器在 Windows 上走 `--self-test` 分支。
- CPU 上的扩散推理和 9B 深思可能很慢。内存、显存和存储建议按资源量与运行余量估算。若在办公电脑上同时运行多个大型程序，请先尝试 4B 或矢量创作。
- 模型结果可能包含不准确的信息、闪烁、主体变形或重复动作。不同平台的推理精度与速度存在差异。

---

# Nivra 1.0 验证记录

以下记录对应首次公开发行，不代表通用能力排名或对每种设备的兼容保证。测试使用合成内容，未提交个人对话及业务文件。

| 范围 | 方法 | 实测结果 | GPT-4o 参考 |
| --- | --- | --- | --- |
| Windows 引擎 | [Windows Server 2022 编译与 DLL 检查](https://github.com/weyoung-open-lab/Nivra/actions/runs/49517528802) | 静态 CPU 引擎编译成功，直接依赖仅列出 KERNEL32、ADVAPI32 与 WS2_32 | [在线 API](https://developers.openai.com/api/docs/models/gpt-4o)，不适用 |
| Windows 离线包 | [解压、模型与启动器自测](https://github.com/weyoung-open-lab/Nivra/actions/runs/49519461831) | ZIP 解压后用内置 Python 运行测试，并通过 `Nivra.exe --self-test` 再执行一次。文本返回 Nivra，合成红色图片识别为 red | [在线 API](https://developers.openai.com/api/docs/models/gpt-4o)，不适用 |
| 离线推理 | 在 Apple Silicon 上运行相同 2B GGUF、视觉投影和适配代码，使用原生架构的同版 llama-server，并用系统沙箱限制外连 | 问答、图片识别、本地工具、会话校验和渲染通过 | [支持图文输入](https://developers.openai.com/api/docs/models/gpt-4o)，未跑同题 |
| 文件与工具 | [10 个自动化测试](../tests/test_core.py) | 四则运算、拒绝非法工具输入、文件边界、DOCX、PPTX、PDF、XLSX、长文定位、上下文与语法检查、拒绝危险 SVG 标签通过 | 未跑同题 |
| 图像与动画 | 真实 2B 模型生成插画和帆船图层，使用 Windows 共用的渲染代码。通过独立解码器检查视频 | 导出 PNG 与 WebM。5 秒短片可解码为 640 × 640、24 fps、120 帧 | 无同规格生成数据 |
| 界面 | [Chrome 本机交互测试](../tests/browser.cjs)，使用独立测试会话 | 工具结果、安全文本渲染、切换模式、选择 10 秒、附件添加与移除通过。受测页面没有发出外部请求 | 本地功能不适用 |
| Mac | 编译应用和读取器，核验签名，使用独立测试目录和已安装的模型环境运行自检 | 外连限制、模型文件、GPU、编码组件、计算器和 4B 普通问答通过 | [在线 API](https://developers.openai.com/api/docs/models/gpt-4o)，不适用 |

## 尚未覆盖

- Windows 托管运行器没有代替所有零售版 Windows 10/11 设备实测。图形启动器走自测分支，窗口交互采用独立 Chrome 测试。未验证每种 CPU、Edge 策略或安全软件组合。
- Mac 使用已有模型和依赖验证运行路径，尚未在全新 Mac 上从零完成全部联网下载。大文件下载、上游标签变化和系统安全提示仍可能影响首次安装。
- 图像、代码及短片的主观质量没有做跨模型排名。示例只验证指定输入及导出路径。
