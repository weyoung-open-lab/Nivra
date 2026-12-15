# 安装、校验和源码构建

## Windows 1.1 快速安装

打开 [1.1 发行页](https://github.com/weyoung-open-lab/Nivra/releases/tag/v1.1.0)，选择一个启动包和 SHA256SUMS.txt。初次安装请选择当前用户专用的可写短路径，例如 `D:\Nivra`。不要从压缩包预览窗口直接运行，也不要只复制 EXE。

1. 右键 ZIP，选择“全部解压”，启动 `Nivra.exe`。界面优先使用 Edge 应用窗口，找不到时使用默认浏览器。本机访问地址使用 127.0.0.1。
2. 选好语言模型。2B 离线包已经准备好模型，4B、9B、Studio 会先打开“模型中心”。每个模型都附带匹配的视觉投影，彼此不能混用。
3. 在“图片与视频”选择矢量创作、加装写实图片，或加装写实图片与视频。若选写实，继续选择 CPU 或 NVIDIA。支持 CUDA 12.8 的 NVIDIA 显卡需要兼容驱动。写实组件的下载量如下，不含语言模型。

| 选装项目 | CPU 版 | CUDA 版 |
| --- | ---: | ---: |
| 写实图片和 2× 放大 | 约 2.40 GB | 约 5.04 GB |
| 写实图片与视频全套 | 约 3.31 GB | 约 5.95 GB |
| 已装同引擎图片组件后再加视频 | 约 0.91 GB | 约 0.91 GB |

4. 查看空间估算与 [第三方许可](../THIRD_PARTY.md)。确认后开始下载，等待哈希校验、引擎展开与自检。需要联网访问 Hugging Face、GitHub、Python 包下载站和 PyTorch 相应上游。中断后可选择同一方案继续下载。
5. 回到主界面，从输入框下方选择已安装的模型。在“生成图片”或“生成视频”模式选“写实生成”，可以调整计算设备、构图、画质、随机种子和时长。中文描述会先用所选语言模型本机翻译。生成后主动保存，退出请用左下角按钮。

<a id="offline"></a>
## 离线导入与迁移

完全离线的目标机可在另一台电脑上先下载。4B 和 9B 都需要**一个启动包**及**对应型号的全部分卷**。只要已下载 1.1 客户端，便无需重复下载启动包。

| 型号 | 启动包 | 模型分卷，保持原名，无需解压 |
| --- | --- | --- |
| 4B | [均衡版](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-Windows-x64-4B.zip) | [第 1 卷](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-Qwen3.5-4B-1of2.zip) · [第 2 卷](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-Qwen3.5-4B-2of2.zip) |
| 9B | [深思版](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-1.1.0-Windows-x64-9B.zip) | [第 1 卷](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-Qwen3.5-9B-1of4.zip) · [第 2 卷](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-Qwen3.5-9B-2of4.zip) · [第 3 卷](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-Qwen3.5-9B-3of4.zip) · [第 4 卷](https://github.com/weyoung-open-lab/Nivra/releases/download/v1.1.0/Nivra-Qwen3.5-9B-4of4.zip) |

只解压启动包。把同一行的分卷 ZIP 原样放在 `Nivra.exe` 旁边，打开或重新进入模型中心，选择相应型号。在“图片与视频”中选择“矢量创作”，点击**离线导入**。完成后语言模型和读图组件均可离线使用。导入期间分卷和还原文件同时占用磁盘，4B 建议预留 8 GB，9B 建议预留 15 GB。验证可用后可以把分卷移走存档。

**写实图片和视频组件不在语言分卷内。** 请在能联网的 Windows x64 电脑上安装所需引擎与组件，完成自检后退出，再将整个解压目录复制到兼容设备。使用 CUDA 时请在有兼容 NVIDIA 硬件的电脑上准备和验证。9B 单文件超过 4 GB，移动盘请用 exFAT 或 NTFS 等支持大文件的格式。CPU 和 CUDA 引擎可以共存，写实权重共用。

### 常见问题

- 旧版用户请解压至新目录。1.0 的模型目录结构不同，保留原包即可。两个版本可以分别启动。会话刷新、退出后清除，重要内容请及时保存。
- 未识别显卡时请先检查驱动，或选择 CPU。若出现运行库缺失，请按需从[微软官方说明](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170)安装 Visual C++ x64 运行库。请勿从第三方站点单独下载 DLL。
- 下载或安装失败时，核对目录可写、剩余磁盘空间、压缩包完整性，以及所选资源的上游是否可访问。Windows 的长路径限制可能影响深层目录安装。
- 用 PowerShell 校验 ZIP，比较输出与发行页 SHA256SUMS.txt 对应的哈希。

```powershell
Get-FileHash .\Nivra-1.1.0-Windows-x64-4B.zip -Algorithm SHA256
```

## macOS 1.0 安装

在终端里校验下载。

```sh
shasum -a 256 Nivra-1.0.0-macOS-arm64.zip
```

解压到独立目录。先查看 [第三方条款](../THIRD_PARTY.md)，在有网络时运行 `Install.command`，确认后再安装。安装器使用当前用户的应用支持目录，无需系统 Python。模型较大，建议接通电源。下载异常可重新运行安装器，已有且校验匹配的模型将复用。安装完成后可将 `Nivra.app` 移至“应用程序”。不需要覆盖任何已有的同名应用。

**系统提示。** Windows 程序没有商业签名，Mac 版采用 ad hoc 签名，尚未经过 Apple 公证。若组织策略阻止启动，请联系管理员，或审阅源码后在自己的开发环境构建。请勿关闭系统保护。

## 出发前的自测

1. 运行 `/calc (3+5)*9`，应返回 72。
2. 发送普通问题“只回复 Nivra”，确认模型真实加载。再附上一张颜色明确的图片，询问主要颜色。
3. 在插画和动画模式各做一次导出，打开文件确认能播放。需要写实模式时也请提前测试。
4. 断开网络，在新启动的应用中重复所需功能。Windows 的 `127.0.0.1` 地址始终指向本机，不需要互联网。

如果程序无法打开，请核对架构和系统版本，检查是否完整解压、是否有足够磁盘空间、内存及可用的浏览器。Windows 需要支持 AVX2 的 x64 CPU。浏览器后台冻结或设备休眠可能导致本机服务因心跳超时退出，此时请重新启动。Mac 的模型自检可发现部分缺失或损坏的运行组件。生成失败时可缩短输入、减少附件，或改用较短的动画。

## 从源码构建

从 [GitHub](https://github.com/weyoung-open-lab/Nivra) 获取 Windows 的 `v1.1.0` 或 Mac 的 `v1.0.0`。下列命令在仓库根目录执行。构建过程和运行时离线推理是两个不同阶段。

### Windows x64

构建机需要 Visual Studio 2022 C++ x64 工具链、CMake、Ninja、PowerShell 7、Go 1.22 或更高版本、Python 3.11+、pip、Git 和 curl。使用新的工作目录。运行时引擎由固定提交构建，未使用 CPU 自动探测来选择构建机专有指令集。

```powershell
git init upstream
git -C upstream remote add origin https://github.com/ggml-org/llama.cpp.git
git -C upstream fetch --depth 1 origin 2dbf557c41a1969a54e1118c9db61c1617ad84b1
git -C upstream checkout --detach FETCH_HEAD
./scripts/engine.ps1
New-Item -ItemType Directory -Force cache
Copy-Item engine cache/engine -Recurse
./scripts/portable.ps1 -Edition 4B
```

`engine.ps1` 检查动态依赖，`portable.ps1` 构建图标和启动器、下载带哈希的 Windows wheels，调用 `assemble.py` 组装嵌入版 Python、模型和资源，然后解压发行包并运行模型和启动器测试。可将 `4B` 换成 `9B`、`Studio` 或 `2B-Offline`。只有最后一种在打包时内置模型。其余版本先进行免模型自测，选装后的推理测试见 [验证工作流](../.github/workflows/validate.yml)。成品在 `dist/`。重新构建请使用干净的 `dist/`，已校验的下载可保留在 `cache/`。

维护者也可以先运行 [引擎工作流](../.github/workflows/engine.yml)，再向 [打包工作流](../.github/workflows/package.yml) 提供该次运行 ID。只有明确勾选上传草稿时才会附加 ZIP，工作流不自动公开发行版。

### macOS

在 Apple 芯片 Mac 上安装与 macOS 26 匹配的 Xcode 命令行工具。编译应用、附件读取器、图标并创建本地签名安装包。

```sh
bash scripts/build-mac.sh
```

安装包位于 `dist/Nivra-1.0.0-macOS-arm64.zip`。安装程序使用单独的两个 Python 环境隔离 MLX 与 Diffusers 的依赖，使用 `macos/models.json` 校验模型文件。Ollama 的 4B 使用 `qwen3.5:4b` 标签，模型内容可能随上游更新。源码构建的时间戳、编译器和签名可能使 ZIP 哈希与官方发行包不同。

### 开发者测试

Windows 发布用的 requirements.txt 含 Windows 专用 wheel 哈希。跨平台测试可在独立 Python 3.11+ 环境中安装对应平台版本。

```sh
python -m pip install defusedxml olefile openpyxl xlrd Pillow pypdf resvg-py
python tests/test_core.py
python tests/test_packs.py
python windows/smoke.py --quick
```

安装 Chrome、Node.js 和 Playwright 后可执行 `python tests/browser.py` 验证页面交互。本地开发运行 `python windows/app.py` 还需要将当前平台的 llama-server 放入 `engine/`，并将指定的 GGUF 与视觉投影放入 `models/4B/` 等对应目录。请勿把密钥、私有模型或真实业务文件提交到仓库。

附加测试使用 `python tests/import_browser.py` 检查浏览器中的离线导入流程，使用 `python tests/test_timeline.py` 检查 5–10 秒的窗口拼接。后者需要安装 PyTorch。

## 查看评测与样例

无需加载模型。解压后打开 `benchmarks/report.html` 或在 Windows 客户端左下角选择“测试与 GPT-4o 对比”。若浏览器限制了应用窗口弹出新标签，可直接双击 HTML 文件。联网复测步骤、原始采集脚本和评分明细见[评测说明](../benchmarks/README.md)。
