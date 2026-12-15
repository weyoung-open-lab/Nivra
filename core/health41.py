from pathlib import Path
import os,json,hashlib,subprocess,sys,socket
root=Path(__file__).resolve().parent
os.chdir(root)
def check():
 data=json.load(open('integrity41.json'))
 manifest=data['sizes']
 for file,digest in data['digests'].items():
  if hashlib.sha256(Path(file).read_bytes()).hexdigest()!=digest:raise ValueError('程序文件已变更 · '+file)
 for name,size in manifest.items():
  p=Path(name)
  if not p.is_file() or p.stat().st_size!=size:raise ValueError('资源缺失或大小异常 · '+name)
 if not socket.socket().connect_ex(('192.0.2.1',443))==1:raise RuntimeError('无法确认外网隔离')
 if not os.access('reader41',os.X_OK):raise RuntimeError('附件识别组件不可用')
 sys.path.insert(0,str(root/'readlib41'))
 import openpyxl,xlrd,olefile,defusedxml
 for runtime,code in [('mediaenv','import torch,diffusers,imageio_ffmpeg as ff, resvg_py,subprocess;assert torch.backends.mps.is_available();subprocess.run([ff.get_ffmpeg_exe(),"-version"],stdout=subprocess.DEVNULL,check=True)'),('llm','import mlx.core as mx,mlx_lm;mx.eval(mx.ones(1))')]:
  try:subprocess.run([runtime+'/bin/python','-I','-c',code],check=True,timeout=90,stdout=subprocess.DEVNULL)
  except Exception:raise RuntimeError(runtime+' 组件启动失败')
 print('程序与附件组件正常 · 模型大小正常 · GPU 与编码器可用 · 外网已阻断')
try:check()
except Exception as e:print('检查失败 · '+str(e)[:160]);sys.exit(1)
