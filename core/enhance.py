import torch,numpy as np
from PIL import Image
from torch.nn import functional as F
@torch.inference_mode()
def double(img,report,device='mps'):
 dtype=torch.float32 if device=='cpu' else torch.float16
 state=torch.load('x2.pth',map_location='cpu',weights_only=True)
 state=state.get('params_ema',state)
 weights={k:v.to(device,dtype) for k,v in state.items()}
 def conv(k,x,active=False):
  out=F.conv2d(x,weights[k+'.weight'],weights[k+'.bias'],padding=1)
  return F.leaky_relu(out,.2) if active else out
 x=torch.tensor(np.array(img.convert('RGB')),device=device,dtype=dtype).permute(2,0,1).unsqueeze(0)/255
 x=conv('conv_first',F.pixel_unshuffle(x,2))
 orig=x
 for i in range(23):
  base=x
  for j in range(1,4):
   prefix=f'body.{i}.rdb{j}.conv'
   cat=x
   for k in range(1,5):cat=torch.cat((cat,conv(prefix+str(k),cat,True)),dim=1)
   x=x+.2*conv(prefix+'5',cat)
  x=base+.2*x
  if i%5==0:
   if device=='mps':torch.mps.synchronize()
   report(status=f'AI 放大 · {i+1} / 23 层')
 x=orig+conv('conv_body',x)
 for k in ('conv_up1','conv_up2'):x=conv(k,F.interpolate(x,scale_factor=2,mode='nearest'),True)
 x=conv('conv_last',conv('conv_hr',x,True))
 if not torch.isfinite(x).all():raise ValueError('放大失败，请尝试快速模式')
 return Image.fromarray((x[0].permute(1,2,0).float().clamp(0,1)*255).round().byte().cpu().numpy())
