# 第三方组件与模型

Nivra 的原创应用代码采用 [Apache License 2.0](LICENSE)。集成不改变各组件原有授权。以下列出来源和分发方式，修改、商用或再次分发前请查阅对应版本的条款与包内许可文件。

## Windows 1.1 · x64

| 组件 | 用途与来源 | 许可与随包文件 |
| --- | --- | --- |
| [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) · Qwen 团队 | [Unsloth GGUF 指定版本](https://huggingface.co/unsloth/Qwen3.5-2B-GGUF/tree/f6d5376be1edb4d416d56da11e5397a961aca8ae)，Q4_K_M 和 F16 视觉投影，原样分发 | Apache-2.0，见根目录 LICENSE。量化由上游提供，Nivra 未训练或修改权重 |
| [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) | [Unsloth 4B GGUF](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/tree/e87f176479d0855a907a41277aca2f8ee7a09523)，Q4_K_M 和 F16 视觉投影 | Apache-2.0，分卷按字节拆分，导入后与上游文件哈希一致 |
| [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B) | [Unsloth 9B GGUF](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/tree/3885219b6810b007914f3a7950a8d1b469d598a5)，Q4_K_M 和 F16 视觉投影 | Apache-2.0，分卷按字节拆分，导入后与上游文件哈希一致 |
| [llama.cpp](https://github.com/ggml-org/llama.cpp/tree/2dbf557c41a1969a54e1118c9db61c1617ad84b1) | b13304，编译为 CPU 服务器，关闭内置网页和 TLS | MIT，见 engine/LICENSE-llama.cpp 及 engine/licenses |
| [Python 3.12.10 嵌入版](https://www.python.org/downloads/release/python-31210/) | 增加本地模块搜索路径，保留原始二进制 | PSF 与所含组件的条款，见 python/LICENSE.txt |
| [Go](https://go.dev/LICENSE) | 编译 Windows 启动器 | BSD-3-Clause，包内 LICENSE-Go |
| [Pillow](https://github.com/python-pillow/Pillow)、[resvg-py](https://github.com/baseplate-admin/resvg-py) | 本地图像处理与矢量光栅化 | MIT-CMU、MIT，含上游编解码与渲染库 |
| [pypdf](https://github.com/py-pdf/pypdf)、[openpyxl](https://openpyxl.readthedocs.io/)、et_xmlfile、[xlrd](https://github.com/python-excel/xlrd)、[olefile](https://github.com/decalage2/olefile)、[defusedxml](https://github.com/tiran/defusedxml)、typing_extensions | 只读附件提取及辅助依赖 | BSD、MIT、PSF 等，版本和哈希见 windows/requirements.txt |

Windows Python 组件的原始说明与许可保留在 `python/Lib/site-packages/` 的包目录或相应 `.dist-info` 目录。原始权重和第三方二进制仅放入发行包，不提交进 Git 历史。

## Windows 写实组件 · 用户选择后从上游安装

语言分卷只分发 Qwen GGUF 及视觉投影。写实创作资源不随分卷或客户端压缩包分发。对应文件、来源、大小和校验值见 [windows/catalog.json](windows/catalog.json)，本地发行包内可直接打开同名文件。

- [DreamShaper 8](https://huggingface.co/Lykon/dreamshaper-8)、[AnimateDiff Lightning](https://huggingface.co/ByteDance/AnimateDiff-Lightning) 与 [Stable Diffusion v1.5 调度配置](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5) 适用 CreativeML Open RAIL-M。请先阅读对应模型卡及其[许可与用途限制](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5/blob/main/LICENSE)。请勿用于侵犯隐私、制作伤害性欺骗内容或其他被禁止的用途。
- [Real-ESRGAN x2plus](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.1) 用于精细模式的图片放大，见上游项目条款。
- [PyTorch](https://pytorch.org/get-started/previous-versions/) 2.11.0，选择 CPU 或 CUDA 12.8 运行时。后者包含 NVIDIA 组件，适用相应[软件许可](https://docs.nvidia.com/cuda/eula/index.html)。使用时需有兼容驱动。
- Diffusers、Accelerate、Transformers、NumPy、safetensors、imageio-ffmpeg 等按来源文件安装在解压目录下的 `packs/runtime-*`，各组件的许可与元数据随原始 wheel 保存。FFmpeg 具体条款依构建而定，请在再次分发前查阅安装的二进制和[上游说明](https://ffmpeg.org/legal.html)。

## Mac 安装阶段另行获取

| 组件 | 用途 | 上游条款 |
| --- | --- | --- |
| [Ollama](https://github.com/ollama/ollama)、[Qwen3.5 4B](https://ollama.com/library/qwen3.5:4b) | 轻量对话与图片理解 | 运行时及模型分别遵守各自条款 |
| [MLX LM](https://github.com/ml-explore/mlx-lm)、[Qwen3.5 9B MLX 4-bit](https://huggingface.co/mlx-community/Qwen3.5-9B-4bit) | 代码与深度推理 | MIT、模型卡许可 |
| [DreamShaper 8](https://huggingface.co/Lykon/dreamshaper-8)、[AnimateDiff Lightning](https://huggingface.co/ByteDance/AnimateDiff-Lightning) | 扩散图像和视频生成 | CreativeML Open RAIL-M，包含用途限制，请阅读模型卡 |
| [Stable Diffusion v1.5](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5) | 调度器配置 | 见模型卡 |
| [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) | 可选的高质量模式 2× 放大 | 见上游项目与权重说明 |
| [PyTorch](https://pytorch.org/)、[Diffusers](https://github.com/huggingface/diffusers)、[Transformers](https://github.com/huggingface/transformers)、[imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg)、[FFmpeg](https://ffmpeg.org/legal.html) 等 | 推理、编码输出 | 版本见 macos 目录的依赖文件，FFmpeg 具体条款依构建而定 |

Mac 压缩包不分发这些模型权重、Python 环境或 FFmpeg。初次安装会从上游拉取依赖，请在有网络时完成。在 Mac 上打包或转发完整环境时需要另行核对相应许可。
