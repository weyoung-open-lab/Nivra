"""Opt-in local model manager. Downloads can only use catalog entries."""
import volumes
import contextlib, ctypes, hashlib, http.client, json, os, shutil, subprocess, sys
import time, zipfile
from pathlib import Path
from urllib import request, error
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
CAT = json.loads((HERE/'catalog.json').read_text(encoding='utf-8'))
MODELS = ('2B','4B','9B')
DEVICES = ('cpu','cuda')
GIB = 1024**3

def memory():
    if os.name != 'nt': return (0,0)
    class Status(ctypes.Structure):
        _fields_ = [('size',ctypes.c_ulong),('load',ctypes.c_ulong)] + [
            (key,ctypes.c_ulonglong) for key in ('total','free','page','pageFree','virt','virtFree','ext')]
    info=Status()
    info.size=ctypes.sizeof(info)
    if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(info)):
        return info.total,info.free
    return (0,0)

def gpu():
    if os.name=='nt':
        for directory in (Path(os.environ['SystemRoot'])/'System32',
                          Path(os.environ['ProgramFiles'])/'NVIDIA Corporation/NVSMI'):
            exe=directory/'nvidia-smi.exe'
            if not exe.is_file(): continue
            try:
                line=subprocess.check_output([str(exe),'-i','0','--query-gpu=name,memory.total,driver_version',
                    '--format=csv,noheader,nounits'],stderr=subprocess.DEVNULL,timeout=4,
                    creationflags=subprocess.CREATE_NO_WINDOW).decode().splitlines()[0]
                name,mb,driver=map(str.strip,line.split(','))
                return dict(name=name,mb=int(mb),driver=driver)
            except (OSError,ValueError,IndexError,subprocess.SubprocessError):pass
    return dict(name='',mb=0,driver='')

def resources(home,group):
    if group not in MODELS+('photo','video'):raise ValueError('未知资源包')
    if group in MODELS:
        root=home/'models'/group
        return [(root/r[0],r) for r in CAT[group]]
    return [(home/'packs'/r[0],r) for r in CAT[group]]

def complete(home,group):
    return all(p.is_file() and p.stat().st_size==entry[3] for p,entry in resources(home,group))

def runtime(home,device):
    if device not in DEVICES:raise ValueError('未知计算设备')
    version=hashlib.sha256(json.dumps(CAT['deps']+CAT[device]).encode()).hexdigest()[:12]
    return home/'packs'/('runtime-'+device+'-'+version)

def ready(home,device):
    folder=runtime(home,device)
    return all((folder/name).is_file() for name in ['.ready','torch/__init__.py','torch/lib/torch_cpu.dll',
                'diffusers/__init__.py','transformers/__init__.py','accelerate/__init__.py'])

def total(key):return sum(r[3] for r in CAT[key])

def inventory(home):
    ram,free=memory()
    graphics=gpu()
    preset=home/'windows/edition.txt'
    edition=preset.read_text(encoding='ascii').strip() if preset.exists() else '4B'
    recommended='9B' if ram>=22*GIB else '4B' if ram>=11*GIB else '2B'
    return dict(local=[m for m in volumes.COUNTS if volumes.present(home,m)],edition=edition,ram=ram,available=free,gpu=graphics,disk=shutil.disk_usage(home).free,
        suggested=recommended,installed=[k for k in MODELS+('photo','video') if complete(home,k)],
        engines=[k for k in DEVICES if ready(home,k)],sizes={k:total(k) for k in CAT})

def checksum(file,check):
    h=hashlib.sha256()
    with file.open('rb') as src:
        while True:
            check()
            block=src.read(4*1024**2)
            if not block:break
            h.update(block)
    return h.hexdigest()

def download(file,entry,check,report):
    name,url,sha,size=entry
    if urlparse(url).scheme!='https':raise ValueError('资源地址无效')
    file.parent.mkdir(parents=True,exist_ok=True)
    if file.exists() and file.stat().st_size==size and checksum(file,check)==sha:
        report(size)
        return
    part=file.with_name(file.name+'.part')
    for attempt in range(5):
        check()
        used=part.stat().st_size if part.exists() else 0
        if used>size:part.unlink();used=0
        try:
            if used<size:
                headers={'User-Agent':'Nivra-Setup/1.1','Accept-Encoding':'identity'}
                if used:headers['Range']=f'bytes={used}-'
                with request.urlopen(request.Request(url,headers=headers),timeout=45) as response:
                    if response.status==200:used=0
                    elif response.status!=206 or not response.headers.get('Content-Range','').startswith(f'bytes {used}-'):
                        raise IOError('Range')
                    with part.open('ab' if used else 'wb') as out:
                        while True:
                            check()
                            data=response.read(1024**2)
                            if not data:break
                            used+=len(data)
                            if used>size:raise IOError('Size')
                            out.write(data)
                            report(used)
            if used!=size:raise IOError('Size')
            if checksum(part,check)!=sha:
                part.unlink()
                raise IOError('SHA-256')
            part.replace(file)
            report(size)
            return
        except InterruptedError:raise
        except (OSError,http.client.HTTPException) as ex:
            if isinstance(ex,error.HTTPError) and ex.code==416:part.unlink(missing_ok=True)
            if attempt==4:
                host=urlparse(url).hostname
                raise RuntimeError(f'{name} 下载或校验失败 · {host}。检查网络、可写权限和磁盘空间后重试，可续传。') from ex
            time.sleep(1+attempt)

def dependencies(device):
    return CAT['deps']+CAT[device]

def steps(home,model,media,device):
    if model not in MODELS or media not in ('none','photo','video') or device not in DEVICES:
        raise ValueError('请重新选择模型、创作功能与设备')
    groups=[model]
    if media!='none':groups.append('photo')
    if media=='video':groups.append('video')
    return groups, media!='none' and not ready(home,device)

@contextlib.contextmanager
def install_lock(home):
    p=home/'packs'
    p.mkdir(exist_ok=True)
    with (p/'install.lock').open('a+b') as f:
        f.seek(0)
        try:
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError:raise RuntimeError('另一个窗口正在安装，请稍后重试')
        yield

def install(session,options):
    home=session.home
    model,media,device=(options.get(k) for k in ('model','media','device'))
    if options.get('local') is True:
        if model not in volumes.COUNTS or media!='none':raise ValueError('离线分卷仅包含语言模型和读图组件')
        if shutil.disk_usage(home).free < total(model)+256*1024**2:raise ValueError('可用磁盘空间不足')
        with install_lock(home):
            return volumes.restore(home,model,CAT[model],session)
    if options.get('consent') is not True:raise ValueError('请先确认下载和许可条款')
    groups,need_runtime=steps(home,model,media,device)
    def check():
        if session.stopped:raise InterruptedError
    with install_lock(home):
        dst=runtime(home,device)
        cache=home/'packs'/'downloads'
        files=[item for group in groups for item in resources(home,group)]
        wheels=[(cache/r[0],r) for r in dependencies(device)] if need_runtime else []
        extra=sum(ent[3] for p,ent in files+wheels if not p.exists())
        if need_runtime:extra+=(7 if device=='cuda' else 1.5)*GIB
        if shutil.disk_usage(home).free<extra+256*1024**2:raise ValueError('磁盘空间不足，请释放空间或选择更小的方案')
        budget=sum(ent[3] for p,ent in files+wheels)
        base=0
        last=0
        for file,entry in files+wheels:
            label=entry[0].split('/')[-1]
            session.send(status='正在准备与校验 · '+label)
            def progress(n):
                nonlocal last
                if time.monotonic()-last>.35 or n==entry[3]:
                    last=time.monotonic()
                    session.send(progress=round(91*(base+n)/budget),status=f'{label} · {n/1e6:.0f} / {entry[3]/1e6:.0f} MB')
            download(file,entry,check,progress)
            base+=entry[3]
        if need_runtime:
            session.send(status='正在展开本机创作引擎…',progress=92)
            dst.mkdir(parents=True,exist_ok=True)
            for i,(wheel,entry) in enumerate(wheels):
                session.send(status='安装 · '+entry[0],progress=92+int(5*i/len(wheels)))
                with zipfile.ZipFile(wheel) as z:
                    for part in z.infolist():
                        check()
                        z.extract(part,dst)
        if media!='none':
            session.send(status='正在离线检查绘图引擎和编码器…',progress=98)
            session.worker(dict(probe=True,device=device))
            (dst/'.ready').write_text('1',encoding='ascii')
            for p,_ in wheels:p.unlink(missing_ok=True)
        session.send(status='准备完成，可以断网使用',progress=100)
