"""Generate and round-trip the optional offline language/vision weights."""
from pathlib import Path
import os,sys,zipfile
repo=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(repo/'windows'))
import packs,volumes

def create(model,entries,root):
    for name in volumes.names(model):
        print('Creating',name,flush=True)
        with zipfile.ZipFile(root/name,'w',zipfile.ZIP_STORED) as out:
            for doc in ('LICENSE','NOTICE','THIRD_PARTY.md'):
                out.write(repo/doc,doc)
            out.writestr('README.txt',f'Nivra {model} | Keep the ZIPs intact. Place all volumes next to Nivra.exe, then use Model Center to import. See THIRD_PARTY.md for license and source.\n')
            for n,index,member,offset,length in volumes.layout(model,entries):
                if n!=name:continue
                with (root/entries[index][0]).open('rb') as src,out.open(member,'w') as dst:
                    src.seek(offset)
                    while length:
                        data=src.read(min(length,4*1024**2))
                        if not data:raise IOError('truncated model')
                        dst.write(data)
                        length-=len(data)
        assert (root/name).stat().st_size < 2**31

class Test:
    stopped=False
    def send(self,**kw):
        if kw.get('status'):print(kw['status'],flush=True)

if __name__=='__main__':
    model=sys.argv[1]
    if model not in volumes.COUNTS:raise ValueError(model)
    root=repo/'dist'/model
    root.mkdir(exist_ok=False,parents=True)
    entries=packs.CAT[model]
    for e in entries:
        packs.download(root/e[0],e,lambda:None,lambda n:None)
    create(model,entries,root)
    for e in entries:(root/e[0]).unlink()
    volumes.restore(root,model,entries,Test())
    assert packs.complete(root,model)
    print('Round-trip verified',model)
