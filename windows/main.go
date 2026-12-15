//go:build windows

package main

import (
	"os"
	"os/exec"
	"path/filepath"
	"syscall"
	"unsafe"
)

func alert(s string) {
	msg, _ := syscall.UTF16PtrFromString(s)
	title, _ := syscall.UTF16PtrFromString("Nivra 1.0 · WE YOUNG")
	syscall.NewLazyDLL("user32.dll").NewProc("MessageBoxW").Call(0, uintptr(unsafe.Pointer(msg)), uintptr(unsafe.Pointer(title)), 16)
}
func main() {
	exe, err := os.Executable()
	if err != nil {
		alert("无法定位程序。请完整解压压缩包。")
		os.Exit(1)
	}
	root := filepath.Dir(exe)
	for _, f := range []string{"python/python.exe", "windows/app.py", "engine/llama-server.exe", "models/Qwen3.5-2B-Q4_K_M.gguf", "models/mmproj-F16.gguf"} {
		if info, err := os.Stat(filepath.Join(root, f)); err != nil || info.Size() == 0 {
			alert("缺少 " + f + "。请把整个 ZIP 解压到本地目录后启动 Nivra.exe。")
			os.Exit(1)
		}
	}
	args := []string{"-I", "-B", "-X", "utf8", filepath.Join(root, "windows", "app.py")}
	if len(os.Args) == 2 && os.Args[1] == "--self-test" {
		args[4] = filepath.Join(root, "windows", "smoke.py")
	}
	cmd := exec.Command(filepath.Join(root, "python", "python.exe"), args...)
	cmd.Dir = root
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true, CreationFlags: 0x08000000}
	if err := cmd.Run(); err != nil {
		if len(os.Args) == 1 {
			alert("启动失败。请确认压缩包已完整解压，系统可打开 Edge 或默认浏览器。")
		}
		os.Exit(1)
	}
}
