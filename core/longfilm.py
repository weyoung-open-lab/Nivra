import math,time,torch
@torch.inference_mode()
def render(pipe,prompt,seed,w,h,n,say,device='mps'):
 device=torch.device(device)
 rng=torch.Generator().manual_seed(seed)
 cond=pipe.encode_prompt(prompt,device,1,False)[0].repeat_interleave(16,dim=0)
 sch=pipe.scheduler
 sch.set_timesteps(4,device=device)
 shape=(1,4,16,h//8,w//8)
 # Redistribute the same pool of noise across overlapping contexts while
 # adding a small independent component to each subsequent group.
 start=torch.randn(shape,generator=rng,dtype=cond.dtype)
 pieces=[start]
 for i in range(1,math.ceil(n/16)):
  perm=torch.cat([torch.randperm(4,generator=rng)+k for k in range(0,16,4)])
  pieces.append(.98*start[:,:,perm]+.199*torch.randn(shape,generator=rng,dtype=cond.dtype))
 x=torch.cat(pieces,dim=2)[:,:,:n].contiguous().to(device)*sch.init_noise_sigma
 windows=math.ceil((n-16)/12)+1
 weights=torch.tensor([min(i+1,16-i,5)/5 for i in range(16)],dtype=torch.float32,device=device).view(1,1,16,1,1)
 for step,t in enumerate(sch.timesteps):
  starts=[round((n-16)*j/(windows-1)) for j in range(windows)]
  if step%2 and n>=48: starts=[0]+[v+1 for v in starts[1:-1]]+[n-16]
  out=torch.zeros_like(x,dtype=torch.float32)
  norm=torch.zeros((1,1,n,1,1),device=device)
  model_input=sch.scale_model_input(x,t)
  for j,lo in enumerate(starts):
   say(status=f'低负载分段生成 · {step*windows+j+1} / {4*windows}')
   r=pipe.unet(model_input[:,:,lo:lo+16].contiguous(),t,encoder_hidden_states=cond).sample
   out[:,:,lo:lo+16]+=r.float()*weights
   norm[:,:,lo:lo+16]+=weights
   del r
   if device.type=='mps':
    torch.mps.synchronize();torch.mps.empty_cache()
    time.sleep(.28)
   elif device.type=='cuda':torch.cuda.synchronize()
  x=sch.step((out/norm).to(x.dtype),t,x,generator=rng).prev_sample
 frames=[]
 for i in range(0,n,4):
  say(status=f'逐帧解码 · {min(n,i+4)} / {n}')
  decoded=pipe.decode_latents(x[:,:,i:i+4],decode_chunk_size=1)
  frames.extend(pipe.video_processor.postprocess_video(video=decoded,output_type='pil')[0])
  del decoded
  if device.type=='mps':torch.mps.synchronize();torch.mps.empty_cache()
 return frames
