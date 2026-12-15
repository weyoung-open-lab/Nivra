"""One isolated process per local diffusion request. Never loads remote code."""
import os, sys, json, subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(HERE))
from packs import runtime

def send(**row):
    print(json.dumps(row,ensure_ascii=True),flush=True)

def main(data):
    device=data['device']
    libs=runtime(ROOT,device)
    sys.path[:0]=[str(ROOT/'core'),str(libs)]
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',DIFFUSERS_OFFLINE='1',
        HF_HUB_DISABLE_TELEMETRY='1',DO_NOT_TRACK='1',TOKENIZERS_PARALLELISM='false',
        HF_HOME=str(ROOT/'packs/cache'),OMP_NUM_THREADS='4',MKL_NUM_THREADS='4')
    import torch, imageio_ffmpeg as ff
    from diffusers import StableDiffusionPipeline, AnimateDiffPipeline, UNetMotionModel
    torch.set_num_threads(min(4,max(1,(os.cpu_count() or 2)//2)))
    torch.set_num_interop_threads(1)
    if device=='cuda':
        if not torch.cuda.is_available():
            raise RuntimeError('没有可用的 CUDA 设备。请检查 NVIDIA 驱动，或在模型中心选择 CPU 版。')
        torch.ones(8,device='cuda').sum().item()
    if data.get('probe'):
        subprocess.run([ff.get_ffmpeg_exe(),'-version'],stdout=subprocess.DEVNULL,check=True)
        send(result='OK')
        return
    from engine4 import media
    os.chdir(ROOT/'packs')
    if device=='cuda':
        free,_=torch.cuda.mem_get_info()
        if free < (4 if data['mode']==1 else 6)*1024**3:
            raise RuntimeError('当前空闲显存不足，请关闭其他图形程序或切换 CPU 引擎。')
    # Translation, when needed, is completed by the parent before loading this worker.
    if not data['prompt'].isascii():raise ValueError('请尝试用简短英文描述画面')
    note=media(data,Path(data['output']),device,send)
    send(result=note)

if __name__=='__main__':
    try:main(json.load(sys.stdin))
    except Exception as exc:
        import traceback
        traceback.print_exc(file=sys.stderr)
        text=str(exc)
        if 'out of memory' in text.lower() or isinstance(exc,MemoryError):
            text='内存或显存不足。请改用标准画质、缩短时长并关闭其他应用。'
        elif 'DLL' in text or 'WinError 126' in text:
            text='引擎缺少运行库，请安装微软官方 Visual C++ x64 运行库后重试。'+text[:120]
        send(error=text[:300] or '图像引擎无法启动')
        sys.exit(1)
