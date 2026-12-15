#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ "$(uname -m)" != arm64 ]]; then echo "此版本需要 Apple 芯片。"; exit 1; fi
echo 'Nivra 1.0 · 首次安装需要联网，建议预留 30 GB。'
echo '将下载 Python 环境、Ollama、Qwen、DreamShaper、AnimateDiff 和 Real-ESRGAN。'
echo '请先阅读 THIRD_PARTY.md 中的许可与用途限制。安装目录为 ~/Library/Application Support/Nivra。'
read -r -p '确认继续安装？输入 y 后回车 ' ok
[[ "$ok" = y || "$ok" = Y ]] || exit 0
umask 077
export NIVRA_HOME="$HOME/Library/Application Support/Nivra"
mkdir -p "$NIVRA_HOME/runtime"
target="$NIVRA_HOME/runtime"
if ! [[ -x "$target/uv" ]]; then
  curl -fLsS --retry 4 https://github.com/astral-sh/uv/releases/download/0.13.15/uv-aarch64-apple-darwin.tar.gz -o "$target/uv.tar.gz"
  (cd "$target" && echo 'fd5de59c5e2bb987ee79ecfc4176973a0ad0befa8a8833e2dbf09a17678a6c21  uv.tar.gz' | shasum -c -a 256)
  tar xzf "$target/uv.tar.gz" -C "$target" --strip-components=1 uv-aarch64-apple-darwin/uv
fi
export UV_PYTHON_INSTALL_DIR="$target/pythons"
export UV_MANAGED_PYTHON=1
"$target/uv" python install 3.11 --no-bin
python=$("$target/uv" python find --managed-python 3.11)
"$python" -I setup/scripts/setup_mac.py
echo '准备完成。以后可以直接打开 Nivra.app，或将它移至应用程序。'
open Nivra.app
