"""End-to-end tests on an extracted Windows distribution, never on a developer environment."""
import base64, io, json, os, sys, tempfile, time
from pathlib import Path
home=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(home/'windows'))
import packs, inference, smoke
from PIL import Image, ImageStat

def event(**kw):
    if 'media' in kw:
        media.append(base64.b64decode(kw['media']))
    elif 'status' in kw and 'progress' not in kw:
        print(kw['status'],flush=True)
    if 'token' in kw:tokens.append(kw['token'])

def offline(event,args):
    if event=='socket.connect' and (not isinstance(args[1],tuple) or args[1][0]!='127.0.0.1'):
        raise AssertionError('Network access during inference')

def run():
    model=sys.argv[2]
    studio=model=='Studio'
    model='4B' if studio else model
    job=inference.Session(event,home)
    start=time.monotonic()
    packs.install(job,dict(model=model,device='cpu',media='video' if studio else 'none',consent=True))
    print('Verified installer and file hashes',model,round(time.monotonic()-start),flush=True)
    sys.addaudithook(offline)
    if not studio:
        smoke.run(home,True,model)
        if model=='9B':
            tokens.clear()
            job.run(dict(model=model,prompt='What is 23 times 17? Return only the number.',reason=True))
            answer=''.join(tokens)
            print('9B reasoning answer',answer[:40],flush=True)
            assert '391' in answer and '<think>' not in answer
        return
    for mode in ('image','video'):
        start=time.monotonic()
        media.clear()
        job.run(dict(model=model,mode=mode,render='diffusion',device='cpu',quality=False,
                     prompt='一艘红色小帆船在蓝色海面上航行，阳光，海岸山脉' if mode=='image' else
                     'a sailboat on a calm ocean, blue sky and distant mountains, daylight, cinematic, wide shot',
                     seconds=5,seed='87'))
        sample=media[0]
        if mode=='image':
            im=Image.open(io.BytesIO(sample))
            assert im.format=='PNG' and im.size==(512,512) and max(ImageStat.Stat(im).stddev)>5
        else:
            assert sample[4:8]==b'ftyp' and len(sample)>1024
            sys.path.insert(0,str(packs.runtime(home,'cpu')))
            import imageio_ffmpeg as ff
            with tempfile.TemporaryDirectory() as tmp:
                f=Path(tmp)/'movie.mp4'
                f.write_bytes(sample)
                it=ff.read_frames(str(f))
                meta=next(it)
                frames=list(it)
                assert meta['fps']==8 and meta['size']==(384,384) and len(frames)==40 and frames[0]!=frames[-1]
                print('MP4 check',meta['size'],meta['fps'],len(frames),flush=True)
        print(mode,len(sample),'bytes',round(time.monotonic()-start),'seconds',flush=True)
        out=Path(os.environ['NIVRA_PREVIEW'])
        out.mkdir(exist_ok=True,parents=True)
        (out/('photo.png' if mode=='image' else 'sail.mp4')).write_bytes(sample)

media,tokens=[],[]
if __name__=='__main__':run()
