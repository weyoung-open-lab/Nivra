"""Import verified offline model volumes without unpacking arbitrary ZIP members."""
import hashlib
from pathlib import Path
import zipfile

COUNTS={'4B':2,'9B':4}

def names(model):
    count=COUNTS[model]
    return [f'Nivra-Qwen3.5-{model}-{i+1}of{count}.zip' for i in range(count)]

def present(home,model):
    return model in COUNTS and all((home/name).is_file() for name in names(model))

def layout(model,entries):
    """Fixed logical offsets across language model followed by the visual projector."""
    n=COUNTS[model]
    total=sum(item[3] for item in entries)
    for volume,name in enumerate(names(model)):
        start,end=total*volume//n,total*(volume+1)//n
        offset=0
        for index,(file,_,_,size) in enumerate(entries):
            low,high=max(start,offset),min(end,offset+size)
            if high>low:
                yield name,index,file+'.chunk',low-offset,high-low
            offset+=size

def restore(home,model,entries,session):
    if not present(home,model):raise ValueError('请将该型号的全部分卷放入 Nivra.exe 所在文件夹')
    total=sum(e[3] for e in entries)
    done=0
    base=home/'models'/model
    base.mkdir(exist_ok=True,parents=True)
    for idx,(filename,_,sha,size) in enumerate(entries):
        final=base/filename
        tmp=final.with_name(filename+'.import')
        digest=hashlib.sha256()
        try:
            with tmp.open('wb') as out:
                for name,index,member,offset,length in layout(model,entries):
                    if index!=idx:continue
                    session.send(status='正在离线导入 · '+name)
                    with zipfile.ZipFile(home/name) as z:
                        info=z.getinfo(member)
                        if info.file_size!=length or info.compress_type!=zipfile.ZIP_STORED or out.tell()!=offset:
                            raise ValueError('离线分卷内容不完整，请核对文件')
                        with z.open(info) as inp:
                            while True:
                                if session.stopped:raise InterruptedError
                                data=inp.read(4*1024**2)
                                if not data:break
                                digest.update(data)
                                out.write(data)
                                done+=len(data)
                                session.send(progress=int(done*99/total))
            if digest.hexdigest()!=sha or tmp.stat().st_size!=size:
                raise ValueError('离线分卷校验失败，请重新下载该模型分卷')
            tmp.replace(final)
        except (KeyError,zipfile.BadZipFile,EOFError) as ex:
            raise ValueError('分卷损坏或不匹配，请重新下载') from ex
        finally:
            tmp.unlink(missing_ok=True)
    session.send(status='已校验语言模型和视觉投影，可以离线使用',progress=100)
