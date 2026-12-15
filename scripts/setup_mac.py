"""Network-enabled first install. Inference workers never import this module."""
import hashlib, json, os, shutil, socket, subprocess as sp, sys, time, urllib.request
from pathlib import Path
src=Path(__file__).resolve().parents[1]
home=Path(os.environ['NIVRA_HOME']).resolve()
runtime=home/'runtime'

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def get(p,url,checksum):
    print('准备',p.name,flush=True)
    if p.is_file() and sha(p)==checksum:return
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_name(p.name+'.part')
    for _ in range(2):
        rc=sp.call(['curl','-fL','--progress-bar','--retry','4','-C','-','-o',tmp,url])
        if not rc and sha(tmp)==checksum:
            tmp.replace(p)
            return
        if not rc or rc in (33,36):tmp.unlink(missing_ok=True)
    raise RuntimeError(f'{p.name} 下载不完整或校验失败，请重试')

def prepare_ollama():
    archive=runtime/'ollama-darwin.tgz'
    get(archive,'https://github.com/ollama/ollama/releases/download/v0.40.4/ollama-darwin.tgz',
        'a4ceae4b2aaf18df37ebcbfb56ba3a37a87838631112d66c2be07268693c8d58')
    root=runtime/'ollama'
    root.mkdir(exist_ok=True)
    sp.run(['tar','xzf',archive,'-C',root],check=True)
    cli=root/'ollama'
    if not cli.is_file() and (root/'bin/ollama').is_file():shutil.copy2(root/'bin/ollama',cli)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        host='127.0.0.1:'+str(sock.getsockname()[1])
    env=dict(os.environ, OLLAMA_HOST=host, OLLAMA_MODELS=str(runtime/'models'),OLLAMA_NOPRUNE='1')
    client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    p=sp.Popen([cli,'serve'],env=env)
    try:
        for i in range(180):
            if p.poll() is not None: raise RuntimeError('Ollama 启动失败')
            try:
                with client.open('http://'+host+'/api/version',timeout=1):break
            except OSError:time.sleep(.25)
        else: raise RuntimeError('Ollama 未就绪')
        sp.run([cli,'pull','qwen3.5:4b'],env=env,check=True)
        # Resolve runtime components while online. Do not send user content.
        request=urllib.request.Request('http://'+host+'/api/generate',
          json.dumps(dict(model='qwen3.5:4b',prompt='Reply OK',stream=False,think=False,
                          options=dict(num_predict=3),keep_alive=0)).encode(),{'Content-Type':'application/json'})
        with client.open(request,timeout=300) as r:
            if not json.load(r).get('done'):raise RuntimeError('4B 模型自检失败')
    finally:
        p.terminate()
        try:p.wait(timeout=10)
        except sp.TimeoutExpired:p.kill();p.wait()

def record():
    modules=[p.relative_to(home) for p in home.glob('*.py') if (src/'core'/p.name).is_file()]
    files=modules+[Path(x) for x in ('reader41','local.sb','closed.sb','x2.pth','motion.safetensors',
                 'sd/scheduler/scheduler_config.json','runtime/ollama/ollama','mediaenv/bin/python','llm/bin/python')]
    for folder in ('nine','dream','readlib41','runtime/models','runtime/ollama/lib'):
        files.extend(p.relative_to(home) for p in (home/folder).rglob('*') if p.is_file() and
                     not p.name.startswith('.') and '__pycache__' not in p.parts and p.suffix!='.pyc')
    sizes={str(p):(home/p).stat().st_size for p in files}
    digests={str(p):sha(home/p) for p in files if p.suffix in ('.py','.sb') or p.name=='reader41'}
    (home/'integrity41.json').write_text(json.dumps(dict(sizes=sizes,digests=digests)))

def main():
    home.mkdir(parents=True,exist_ok=True)
    os.chdir(home)
    (home/'作品').mkdir(exist_ok=True)
    for p in (src/'core').iterdir():
        if p.suffix in ('.py','.sb') or p.name=='reader41':shutil.copy2(p,home/p.name)
    uv=runtime/'uv'
    for name in ['mediaenv','llm']:
        python=home/name/'bin/python'
        if not python.exists():sp.run([uv,'venv','--python',sys.executable,name],check=True)
        sp.run([uv,'pip','install','--python',python,'-r',src/'macos'/(name+'.txt')],check=True)
    sp.run([uv,'pip','install','--python',sys.executable,'--target','readlib41','-r',src/'macos/readers.txt'],check=True)
    prepare_ollama()
    for file,url,checksum in json.loads((src/'macos/models.json').read_text()): get(home/file,url,checksum)
    record()
    sp.run(['/usr/bin/sandbox-exec','-f','closed.sb','mediaenv/bin/python','-I','health41.py'],check=True)

if __name__=='__main__':main()
