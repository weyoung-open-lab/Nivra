<p align="center"><img src="assets/nivra.png" width="100" alt="Nivra"></p>
<h1 align="center">Nivra 1.0</h1>
<p align="center"><b>WE YOUNG · 离线 AI 创作工作室</b><br>在本机读文档、写代码、画图、做短片。没有网络时，也能继续工作。</p>
<p align="center"><a href="https://github.com/weyoung-open-lab/Nivra/releases/tag/v1.0.0">下载 1.0</a>　·　<a href="docs/ARCHITECTURE.md">系统架构</a>　·　<a href="docs/BUILD.md">从源码构建</a>　·　<a href="THIRD_PARTY.md">模型与许可</a></p>

![Nivra Windows 客户端的本地界面](docs/windows.png)

## 选择下载包

| | [Windows x64 离线包 · 约 1.98 GB](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.0.0/Nivra-1.0.0-Windows-x64-Offline.zip) | [macOS Apple 芯片安装包](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.0.0/Nivra-1.0.0-macOS-arm64.zip) |
| --- | --- | --- |
| 启动 | **全部解压，双击 Nivra.exe**。模型已内置 | 解压后先运行 **Install.command**，完成后打开 **Nivra.app** |
| 联网要求 | 首次启动即可断网，无需 Python、Ollama 或注册 | 首次准备环境和模型需要联网，之后可离线 |
| 推荐配置 | Windows 10/11 x64，AVX2，8 GB 以上内存，预留 5 GB，Edge 或现代浏览器 | macOS 26，Apple Silicon，建议至少 16 GB 统一内存，预留 30 GB |
| 对话、编程 | Qwen3.5-2B Q4_K_M · CPU | Qwen3.5 4B · Ollama，9B 4-bit · MLX |
| 看图和读文件 | F16 视觉投影，文字 PDF、DOCX、XLS(X)、PPT(X)、文本与代码 | 4B 视觉模型，系统 OCR，另支持扫描 PDF 和旧版 Word |
| 出图 | 本地模型设计矢量图，导出 PNG | 矢量图、DreamShaper 8 扩散图、2× 放大 |
| 短片 | 5–10 秒矢量图层动画，WebM，24 fps | 矢量动画和 AnimateDiff Lightning 扩散短片，MP4 |
| 保存 | 本次会话在刷新或退出时清除，请主动保存文件 | 对话、草稿、作品保存在应用支持目录 |

Windows 包优先兼顾下载体积和 CPU 运行。需要照片风格或扩散视频时，请使用 Mac 版。两个版本都没有调用云端模型的回退路径。

**下载提醒**　请使用上面的发行包。GitHub 自动提供的 Source code 压缩包只包含源码。Windows 程序尚无商业代码签名，Mac 使用本地临时签名，未经 Apple 公证。请对照 [SHA256SUMS.txt](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.0.0/SHA256SUMS.txt) 校验下载，遵守设备的安全策略。更多信息见 [安装与排错](docs/BUILD.md)。

## 先试这几件事

- 拖入会议纪要或表格，输入“按负责人整理行动清单，标出原文页码或工作表行号”。一次最多 8 个文件，其中图片最多 4 张。长文会按问题摘选。
- 输入“用 Python 写一个只预览重复文件的脚本，附两个测试”，可以单独复制代码。语法检查不运行生成的程序。
- 试试 `/calc (128+72)*0.85`、`/json {"total":170}` 或 `/check print("Nivra")`。这些请求由本地工具处理，无需加载大模型。
- 选择动画模式，试试“一艘红帆船在碧蓝海面上航行，远处有山”。图层动画采用程序化运动，复杂动作或精细文字可能不准确。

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
  F --> I["Mac 扩散图像与视频"]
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
