"""Verify Windows CUDA package resolution, import and encoder, even on a CPU-only CI host."""
import os,sys,zipfile,subprocess
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'windows'))
import packs
target=packs.runtime(root,'cuda')
for r in packs.dependencies('cuda'):
    file=root/'packs/downloads'/r[0]
    print('Verify',r[0],flush=True)
    packs.download(file,r,lambda:None,lambda n:None)
    with zipfile.ZipFile(file) as z:z.extractall(target)
    file.unlink()
sys.path.insert(0,str(target))
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
import torch,imageio_ffmpeg
from diffusers import StableDiffusionPipeline, AnimateDiffPipeline, UNetMotionModel
assert torch.version.cuda=='12.8'
print(torch.__version__,'CUDA device available',torch.cuda.is_available())
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-version'],stdout=subprocess.DEVNULL,check=True)
if torch.cuda.is_available():
    assert torch.ones(8,device='cuda').sum().item()==8
print('CUDA runtime packages and video encoder import passed')
