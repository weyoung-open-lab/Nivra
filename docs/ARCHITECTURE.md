# Nivra 1.0 系统架构

Nivra 把桌面交互、任务调度、模型运行和导出分开。两个客户端共用 Python 层的文本处理、附件抽取、工具和矢量绘制。平台特有的加速器、文件权限和窗口生命周期由各自的适配代码处理。

## 1. 从点击发送到看到第一个字

```mermaid
sequenceDiagram
    actor U as 用户
    participant UI as 桌面界面
    participant R as 本机路由
    participant P as 附件与工具
    participant M as 推理后端
    U->>UI: 问题、文件、创作模式
    UI->>R: Mac 标准输入 JSON / Windows 回环请求
    alt 无附件且命中确定性工具
        R->>P: 受限表达式、JSON 或 Python 源码
        P-->>UI: 结果和检查说明
    else 普通问答与编程
        opt 携带附件
            R->>P: 检查大小和格式、解析、按问题摘选
            P-->>R: 带来源的文本与压缩图像
        end
        R->>M: 系统指令、有限历史、只读资料、问题
        loop 生成期间
            M-->>R: 文本增量
            R-->>UI: JSON 行
        end
        R-->>UI: 语法检查结果或错误
    end
    UI-->>U: 展示回答，允许复制或保存
```

以“分析表格并写 Python”为例，表格解析器先取工作表、行号和单元格值。路由器把摘选结果连同问题交给本机模型。输出的 Python 代码块会做编译级语法检查，没有执行权限。语法正确不保证算法或业务结论正确。

## 2. 平台边界

| 模块 | macOS | Windows |
| --- | --- | --- |
| 界面 | [Nivra.swift](../macos/Nivra.swift)、[Chat.swift](../macos/Chat.swift)、[Attachments.swift](../macos/Attachments.swift) | [index.html](../windows/index.html)、[app.js](../windows/app.js)、[style.css](../windows/style.css)，本地静态资源 |
| 启动 | [State.swift](../macos/State.swift) 调用 sandbox-exec 与独立 Python 进程 | [main.go](../windows/main.go) 从 EXE 所在目录启动内嵌 CPython，隐藏控制台 |
| 任务管理 | [launch41.py](../core/launch41.py) 使用文件锁、进程组和内存监控 | [app.py](../windows/app.py) 仅监听 127.0.0.1 随机端口，校验 Host、Origin 和随机会话密钥，一次一个任务 |
| 语言模型 | 4B 使用 [engine2.py](../core/engine2.py) 拉起 Ollama，9B 在隔离进程中使用 MLX | [inference.py](../windows/inference.py) 启动独立 llama-server，使用另一随机端口和密钥，通过本机兼容接口流式取字 |
| 关闭 | 用户取消时向任务组发出终止信号，必要时强制回收 | 取消会停止模型进程，渲染在下次进度回调时中止。退出按钮关闭服务，关闭浏览窗口后约 100 秒无心跳自动退出 |

Mac 的 `closed.sb` 禁止网络，供 9B、预览和自检使用。`local.sb` 允许回环及 Unix socket，供 Ollama 路径使用。Windows 以 `--offline` 加载本地文件，关闭内置网页和代理，客户端无 CDN 资源。浏览器和操作系统仍有自己的联网行为，详见[隐私边界](../SECURITY.md)。

## 3. 输入、工具和回答

- [readparts41.py](../core/readparts41.py) 对文件类型、压缩包和大小做限制。按页、工作表行号、段落组织资料，使用关键词和位置分配上下文预算。长文只发送部分片段，界面显示摘选提示。附件没有写回路径。
- [Read41.swift](../macos/Read41.swift) 使用 PDFKit、Vision 等系统组件，从标准输入接收字节。Windows 适配器使用 Pillow 重新编码图片、pypdf 抽取文字。Windows 界面只传文件内容和显示名，无法通过接口指定要读取的服务器路径。
- [localtools4.py](../core/localtools4.py) 解析固定命令。四则运算只接受受限的语法树和 Decimal，JSON 检查重复键，Python 语法检查使用 compile。工具清单固定，模型无任意 shell 或插件执行接口。
- [coder41.py](../core/coder41.py) 负责组装指令、控制历史长度、按模型预算裁剪文本、流式输出和代码围栏检查。Mac 9B 对部分编程请求增加设计和修订步骤。含图片的 Mac 请求走 4B 视觉路径，Windows 按需载入视觉投影。
- 进度、文本、替换、检查与错误采用一行一个 JSON 对象，例如 `{"status":"正在本机推理…" }` 和 `{"token":"你好"}`。Mac 回传本地作品路径，Windows 以 Base64 传回生成媒体，浏览器按用户选择保存。

## 4. 图像和视频如何产生

**共用矢量路径。** 本地语言模型按描述生成 SVG。[vector.py](../core/vector.py) 解析 XML，限制标签、属性和本地渐变引用，通过 resvg 渲染 PNG。动画优先使用标记的主体和背景图层，按时间改变位移。Windows 用 [webm.py](../windows/webm.py) 封装 VP8 关键帧，640 × 640、24 fps，5 秒为 120 帧。Mac 使用 FFmpeg 编码 MP4。模型可能生成不完整的 SVG，适合简单场景和插画。

**Mac 扩散路径。** [engine4.py](../core/engine4.py) 在需要时先用本地 4B 转换中文描述，再释放语言模型。DreamShaper 8 使用本地 FP16 权重和 MPS。高质量图片在释放扩散管线后使用 [enhance.py](../core/enhance.py) 的 Real-ESRGAN 2× 放大。视频使用 AnimateDiff Lightning 四步动作适配器。

[longfilm.py](../core/longfilm.py) 按每秒 8 帧构造时间轴，5–10 秒对应 40–80 帧。每个去噪步骤处理重叠的 16 帧窗口，给边缘预测较低权重并归一化融合，再统一推进调度器。解码按 4 帧分组，编码前检查极端颜色与帧间跳变，编码后核对分辨率和帧数。该策略降低单次计算的峰值，长片仍可能出现动作重复和闪烁。

## 5. 性能与落盘

Mac 重任务运行前检查内存压力，运行中跟踪交换区增长，超过阈值时主动停止。对话、草稿、最后任务日志和作品放在 `~/Library/Application Support/Nivra/`。Windows 以低于普通进程的优先级加载 CPU 模型，推理线程至多 4 个，每次请求结束回收模型服务，代价是下次需要重新加载。Windows 的会话仅存在当前页面内存，刷新前请保存。两端都未提供跨设备同步。

源码中部分模块名保留了原型开发时的数字后缀。公开版本以 Git 标签 `v1.0.0`、界面与发行包版本为准。
