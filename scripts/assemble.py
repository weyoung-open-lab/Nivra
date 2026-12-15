"""Assemble the x64 portable distribution using only explicitly selected files."""
import hashlib, os, pathlib, shutil, subprocess as sp, sys, zipfile, re
P = pathlib.Path
repo=P(__file__).resolve().parents[1]
cache=P(os.environ.get('NIVRA_CACHE',repo/'cache')).resolve()
dist=repo/'dist'
app=dist/'Nivra'
def digest(file):
    h=hashlib.sha256()
    with file.open('rb') as f:
        for part in iter(lambda:f.read(4*1024**2),b''): h.update(part)
    return h.hexdigest()
def get(name,url,expected):
    f=cache/name
    f.parent.mkdir(parents=True,exist_ok=True)
    if not f.exists():
        print('Fetching',name,flush=True)
        tmp=f.with_suffix(f.suffix+'.tmp')
        sp.run(['curl','-fLsS','--retry','4','--retry-all-errors','--connect-timeout','30','--max-time','1200',
                '--output',str(tmp),url],check=True)
        if digest(tmp)!=expected: raise ValueError('checksum failed: '+name)
        tmp.replace(f)
    if digest(f)!=expected:raise ValueError('checksum failed: '+name)
    return f
def copy(src,dst):
    target=app/dst
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,target)
def assemble():
    if app.exists(): raise FileExistsError('Build into a clean dist/Nivra directory')
    for name in ['benchmarks/report.html','windows/volumes.py','windows/packs.py','windows/catalog.json','windows/render_win.py',
                 'core/engine2.py','core/engine4.py','core/longfilm.py','core/enhance.py','NOTICE','LICENSE','THIRD_PARTY.md','assets/nivra.png',
                 'windows/app.py','windows/inference.py','windows/smoke.py','windows/webm.py',
                 'windows/app.js','windows/index.html','windows/style.css',
                 'core/coder41.py','core/localtools4.py','core/vector.py','core/readparts41.py']:
        copy(repo/name,name)
    copy(repo/'windows/使用说明.txt','使用说明.txt')
    copy(cache/'Nivra.exe','Nivra.exe')
    copy(cache/'LICENSE-Go','LICENSE-Go')
    engine=cache/'engine'
    for name in ['llama-server.exe','LICENSE-llama.cpp']: copy(engine/name,'engine/'+name)
    if (engine/'licenses').is_dir():shutil.copytree(engine/'licenses',app/'engine/licenses')
    py=get('python.zip','https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip',
           '4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3')
    with zipfile.ZipFile(py) as z:z.extractall(app/'python')
    (app/'python/python312._pth').write_text('python312.zip\n.\nLib/site-packages\n../windows\n../core\n',encoding='ascii')
    hashes=set(re.findall(r'sha256:([a-f0-9]{64})',(repo/'windows/requirements.txt').read_text()))
    for wheel in sorted((cache/'wheels').glob('*.whl')):
        h=digest(wheel)
        if h not in hashes: continue
        hashes.remove(h)
        with zipfile.ZipFile(wheel) as z:z.extractall(app/'python/Lib/site-packages')
    if hashes: raise ValueError('missing or altered Python wheel')
    print('Portable directory ready',flush=True)

def pack(edition):
    if edition not in ('2B-Offline','4B','9B','Studio'):raise ValueError(edition)
    output=dist/f'Nivra-1.1.0-Windows-x64-{edition}.zip'
    entries={}
    if edition=='2B-Offline':
        import json
        for name,url,h,size in json.loads((repo/'windows/catalog.json').read_text(encoding='utf-8'))['2B']:
            entries['Nivra/models/2B/'+name]=get('models/'+name,url,h)
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        z.writestr('Nivra/windows/edition.txt',edition)
        for dest,model in entries.items():z.write(model,dest,compress_type=zipfile.ZIP_STORED)
        for f in sorted(app.rglob('*')):
            if not f.is_file() or '__pycache__' in f.parts or f.name=='.DS_Store':continue
            if f.suffix in ('.log','.pyc') or f.is_symlink():raise ValueError(f.name)
            z.write(f,f.relative_to(dist),compress_type=zipfile.ZIP_STORED if f.suffix=='.gguf' else zipfile.ZIP_DEFLATED)
    if output.stat().st_size>=2**31:raise ValueError('Exceeds GitHub release file size limit')
    print(output.name,output.stat().st_size,digest(output),flush=True)
if __name__=='__main__':
    if '--pack' in sys.argv: pack(sys.argv[2])
    else: assemble()
