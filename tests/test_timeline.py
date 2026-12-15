"""Fast checks of 5–10 s overlap and time coverage. No weights or real video generation."""
from pathlib import Path
import sys,unittest
from types import SimpleNamespace
import torch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from longfilm import render

class Scheduler:
    init_noise_sigma=1.
    def set_timesteps(self,n,device):self.timesteps=list(range(n))
    def scale_model_input(self,x,t):return x
    def step(self,noise,t,x,generator):
        # A constant prediction must survive normalized overlap everywhere.
        torch.testing.assert_close(noise,torch.ones_like(noise))
        return SimpleNamespace(prev_sample=x)

class Pipeline:
    def __init__(self):
        self.scheduler=Scheduler()
        self.video_processor=self
        self.windows=0
    def encode_prompt(self,*a):return [torch.ones(1,8,2)]
    def unet(self,tensor,t,encoder_hidden_states):
        assert tensor.shape[2]==16 and encoder_hidden_states.shape[0]==16
        self.windows+=1
        return SimpleNamespace(sample=torch.ones_like(tensor))
    def decode_latents(self,latent,decode_chunk_size):
        assert decode_chunk_size==1
        return latent
    def postprocess_video(self,video,output_type):
        return [list(video.unbind(2))]

class Timeline(unittest.TestCase):
    def test_duration_and_weighting(self):
        for seconds in range(5,11):
            with self.subTest(seconds=seconds):
                pipe=Pipeline()
                status=[]
                frames=render(pipe,'test',42,64,64,8*seconds,lambda **kw:status.append(kw),'cpu')
                self.assertEqual(len(frames),8*seconds)
                self.assertEqual(len(status),pipe.windows+2*seconds)
                self.assertFalse(torch.equal(frames[0],frames[-1]))
                self.assertTrue(all(torch.isfinite(f).all() for f in frames))

if __name__=='__main__':unittest.main()
