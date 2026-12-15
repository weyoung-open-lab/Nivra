import os,sys,json,time,subprocess as sp,socket,urllib.request as req,signal,random,re,traceback
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',PYTORCH_ENABLE_MPS_FALLBACK='1',OLLAMA_NOPRUNE='1',OLLAMA_NO_CLOUD='1',TOKENIZERS_PARALLELISM='false')
from engine2 import ask,chat,say
def media(d,path,device='mps',say=say):
 import gc
 prompt=d['prompt'].strip()
 video=d['mode']==2
 high=d['quality']
 if re.search('[\u3400-\u9fff]',prompt):
  say(status='本机翻译画面描述…')
  prompt=ask(chat('Translate the visual description to concise English image tags. Keep subject, action, color, camera angle and art style. No explanations or added subjects. Write strictly under 43 English words.',prompt),110).strip().strip('"')
 tag=d.get('styleTag','').strip()
 if tag:prompt=prompt.rstrip(', .')+', '+tag
 if not video and not re.search('landscape|wide shot|full body|panorama|aerial|from above|top.down|close.up|macro|portrait|headshot',prompt,re.I):
  prompt='wide shot, entire subject in frame, balanced composition, '+prompt
 say(status='载入动作模型…' if video else '载入 DreamShaper 8…')
 import torch, numpy as np
 from diffusers import StableDiffusionPipeline,DPMSolverMultistepScheduler,AnimateDiffPipeline,MotionAdapter,EulerDiscreteScheduler
 from safetensors.torch import load_file
 dtype=torch.float32 if device=='cpu' else torch.float16
 def clear():
  if device=='mps':torch.mps.empty_cache()
  elif device=='cuda':torch.cuda.empty_cache()
 ratio=d.get('ratio',0)
 sizes=([(448,448),(512,384),(384,512)] if high else [(384,384),(448,320),(320,448)]) if video else ([(576,576),(704,512),(512,704)] if high else [(512,512),(640,448),(448,640)])
 w,h=sizes[ratio]
 fixed=str(d.get('seed','')).strip()
 seed=int(fixed) if fixed else random.randrange(2**32)
 pipe=StableDiffusionPipeline.from_pretrained('./dream',local_files_only=True,variant='fp16',use_safetensors=True,torch_dtype=dtype,safety_checker=None,feature_extractor=None,requires_safety_checker=False)
 if len(pipe.tokenizer(prompt,truncation=False).input_ids)>pipe.tokenizer.model_max_length:
  say(status="描述较长，画面将优先保留开头的内容…")
 if video:
  import imageio_ffmpeg as ff
  from accelerate import init_empty_weights
  from diffusers import UNetMotionModel
  with init_empty_weights():
   adapter=MotionAdapter()
  adapter.load_state_dict(load_file("motion.safetensors"),assign=True)
  with init_empty_weights():
   motion=UNetMotionModel.from_unet2d(pipe.unet,adapter,load_weights=False)
  motion.load_state_dict({**pipe.unet.state_dict(),**adapter.state_dict()},assign=True)
  motion.to(dtype=dtype).eval()
  scheduler=EulerDiscreteScheduler.from_pretrained('./sd',subfolder='scheduler',local_files_only=True,timestep_spacing='trailing',beta_schedule='linear')
  pipe=AnimateDiffPipeline(vae=pipe.vae,text_encoder=pipe.text_encoder,tokenizer=pipe.tokenizer,unet=motion,motion_adapter=None,scheduler=scheduler)
  del adapter,motion
  pipe.enable_vae_slicing()
  from diffusers.models.attention_processor import Attention
  def flush(module,inputs,result):
   torch.mps.synchronize()
   if torch.mps.driver_allocated_memory()>4200*1024**2:torch.mps.empty_cache()
  for name,module in pipe.unet.named_modules():
   if 'motion_modules' not in name and device=='mps':
    if isinstance(module,Attention) and name.endswith('attn1'):module.set_attention_slice(2)
    if hasattr(module,'set_chunk_feed_forward'):module.set_chunk_feed_forward(chunk_size=4,dim=0)
   if device=='mps' and type(module).__name__ in ('Transformer2DModel','AnimateDiffTransformer3D','DownBlockMotion','CrossAttnDownBlockMotion','CrossAttnUpBlockMotion','UpBlockMotion'):
    module.register_forward_hook(flush)
  steps=4
 else:
  pipe.scheduler=DPMSolverMultistepScheduler.from_config(pipe.scheduler.config,algorithm_type='dpmsolver++',solver_type='midpoint',use_karras_sigmas=True)
  steps=26 if high else 16
  if device=='mps':pipe.enable_attention_slicing(4)
  pipe.enable_vae_slicing()
 pipe.set_progress_bar_config(disable=True)
 torch.set_grad_enabled(False)
 if device=='cuda' and torch.cuda.get_device_properties(0).total_memory<10*1024**3:
  pipe.enable_model_cpu_offload(gpu_id=0)
 else:pipe.to(device)
 gc.collect();clear()
 def progress(p,i,t,kw):
  if video and device=='mps':
   torch.mps.synchronize()
   clear()
  say(status=f'正在生成 · {i+1} / {steps} 步' if i+1<steps else '正在解码…')
  return kw
 say(status=f'正在生成 · 0 / {steps} 步')
 opts=dict(prompt=prompt,height=h,width=w,num_inference_steps=steps,callback_on_step_end=progress)
 if video:
  from longfilm import render
  seconds=int(d.get('seconds',2))
  assert seconds in (2,5,6,7,8,9,10)
  n=seconds*8
  attempts=1 if fixed or seconds>2 else 2
  for attempt in range(attempts):
   frames=render(pipe,prompt,seed,w,h,n,say,device) if n>16 else pipe(**opts,generator=torch.Generator().manual_seed(seed),num_frames=16,guidance_scale=1.,decode_chunk_size=1).frames[0]
   a=np.array(frames)
   clip=((a<6)|(a>249)).mean()
   change=np.mean([np.abs(l.astype(np.int16)-r).mean() for l,r in zip(a,a[1:])])
   if a.std()>4 and not (clip>.25 and change>46) and change<94:break
   if attempt+1==attempts:raise RuntimeError('检测到严重闪烁或异常色块，未导出。请更换种子或使用精细模式。')
   seed=random.randrange(2**32)
   say(status='检测到异常帧，正在换种子重试…')
   clear()
  say(status='编码 MP4…')
  tmp=path.with_suffix('.partial.mp4')
  writer=ff.write_frames(str(tmp),(w,h),fps=8,codec='libx264',pix_fmt_out='yuv420p',quality=9)
  writer.send(None)
  try:
   for frame in frames:writer.send(frame.convert('RGB').tobytes())
  finally:writer.close()
  check=ff.read_frames(str(tmp))
  meta=next(check)
  if meta['size']!=(w,h) or sum(1 for _ in check)!=n:raise ValueError('视频校验失败，请重试')
  tmp.replace(path)
 else:
  neg='cropped, cut off, out of frame, watermark, signature, text, jpeg artifacts, low resolution, blurry, bad anatomy, duplicate subjects, deformed hands'
  img=pipe(**opts,generator=torch.Generator().manual_seed(seed),guidance_scale=6.5,negative_prompt=neg).images[0]
  if high:
   del pipe
   gc.collect();clear()
   from enhance import double
   img=double(img,say,device)
  if np.asarray(img).std()<2:raise ValueError('输出近乎纯色，请更换种子重试')
  img.save(path)
 return f'{prompt}\nDreamShaper 8 | {w} × {h} | {steps} steps | seed {seed}\n'+(f'AnimateDiff Lightning · {n} frames · {seconds}s' if video else 'Real-ESRGAN ×2' if high else 'PNG')
def main():
 d=json.load(sys.stdin);mode=d['mode'];prompt=d['prompt']
 root=Path('trial' if d.get('test') else '作品').resolve();root.mkdir(exist_ok=True)
 base=root/(time.strftime('%Y%m%d-%H%M%S')+'-'+['','图片','视频'][mode]+os.urandom(2).hex())
 path=base.with_suffix('.png' if mode==1 else '.mp4')
 if d.get('vector'):
  from vector import draw
  info=draw(prompt,mode==2,path,ask,chat,say,d.get('seconds',4))
 else:info=media(d,path)
 if not path.exists() or path.stat().st_size<200:raise RuntimeError('未能导出文件')
 base.with_suffix('.txt').write_text(prompt+'\n\n'+info)
 say(path=str(path))
signal.signal(signal.SIGTERM,lambda *_:sys.exit(1))
if __name__=='__main__':
 try:main()
 except Exception as e:
  traceback.print_exc();say(error=str(e)[:280]);sys.exit(1)
