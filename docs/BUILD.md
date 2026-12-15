# 安装、校验和源码构建

## 直接使用发行包

打开 [1.0 下载页](https://github.com/weyoung-open-lab/Nivra/releases/tag/v1.0.0)，选择对应系统的 ZIP 和 SHA256SUMS.txt。请保留完整目录。Windows 版没有额外的模型下载，Mac 版首次安装时需要下载模型与运行环境。不要从第三方网站单独下载 DLL。

**Windows。** 在 PowerShell 中执行以下命令，核对结果与下载页校验文件中的该行一致。

```powershell
Get-FileHash .\Nivra-1.0.0-Windows-x64-Offline.zip -Algorithm SHA256
```

右键“全部解压”到本地短路径，例如 `D:\Nivra`。双击文件夹里的 `Nivra.exe`。不要从压缩包预览窗口直接运行，也不要只复制 EXE。启动器优先使用 Edge 应用窗口，找不到时使用默认浏览器。首次输入普通问题会按需载入本地模型。退出请使用左下角按钮。

**Mac。** 在终端里校验下载。

```sh
shasum -a 256 Nivra-1.0.0-macOS-arm64.zip
```

解压到独立目录。先查看 [第三方条款](../THIRD_PARTY.md)，在有网络时运行 `Install.command`，确认后再安装。安装器使用当前用户的应用支持目录，无需系统 Python。模型较大，建议接通电源。下载异常可重新运行安装器，已有且校验匹配的模型将复用。安装完成后可将 `Nivra.app` 移至“应用程序”。不需要覆盖任何已有的同名应用。

**系统提示。** Windows 程序没有商业签名，Mac 版采用 ad hoc 签名，尚未经过 Apple 公证。若组织策略阻止启动，请联系管理员，或审阅源码后在自己的开发环境构建。请勿关闭系统保护。

## 出发前的自测

1. 运行 `/calc (3+5)*9`，应返回 72。
2. 发送普通问题“只回复 Nivra”，确认模型真实加载。再附上一张颜色明确的图片，询问主要颜色。
3. 在插画和动画模式各做一次导出，打开文件确认能播放。Mac 需要使用扩散模式时也请提前测试。
4. 断开网络，在新启动的应用中重复所需功能。Windows 的 `127.0.0.1` 地址始终指向本机，不需要互联网。

如果程序无法打开，请核对架构和系统版本，检查是否完整解压、是否有足够磁盘空间、内存及可用的浏览器。Windows 需要支持 AVX2 的 x64 CPU。浏览器后台冻结或设备休眠可能导致本机服务因心跳超时退出，此时请重新启动。Mac 的模型自检可发现部分缺失或损坏的运行组件。生成失败时可缩短输入、减少附件，或改用较短的动画。

## 从源码构建

从 [GitHub](https://github.com/weyoung-open-lab/Nivra) 获取 `v1.0.0`。下列命令在仓库根目录执行。构建过程和运行时离线推理是两个不同阶段。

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
./scripts/portable.ps1
```

`engine.ps1` 检查动态依赖，`portable.ps1` 构建图标和启动器、下载带哈希的 Windows wheels，调用 `assemble.py` 组装嵌入版 Python、模型和资源，然后解压发行包并运行模型和启动器测试。成品在 `dist/`。重新构建请使用干净的 `dist/`，已校验的下载可保留在 `cache/`。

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
python windows/smoke.py --quick
```

安装 Chrome、Node.js 和 Playwright 后可执行 `python tests/browser.py` 验证页面交互。本地开发运行 `python windows/app.py` 还需要将当前平台的 llama-server 放入 `engine/`，并将指定的 GGUF 与视觉投影放入 `models/`。请勿把密钥、私有模型或真实业务文件提交到仓库。
