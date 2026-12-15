"""Exercise the actual local web bridge and file importer with tiny synthetic weights."""
from pathlib import Path
import tempfile,hashlib,zipfile,subprocess,sys,threading

repo=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(repo/'windows'))
import app, packs, volumes

with tempfile.TemporaryDirectory() as folder:
    home=Path(folder)
    app.ROOT=home
    original=app.Session
    app.Session=lambda emit:original(emit,home)
    for model in ('4B','9B'):
        parts=[b'test-weights'*30000,b'sample-visual'*8000]
        entries=[(f'{i}.gguf','https://invalid.invalid',hashlib.sha256(data).hexdigest(),len(data))
                 for i,data in enumerate(parts)]
        packs.CAT[model]=entries
        for name in volumes.names(model):
            with zipfile.ZipFile(home/name,'w') as archive:
                for volume,index,item,offset,size in volumes.layout(model,entries):
                    if name==volume:archive.writestr(item,parts[index][offset:offset+size])
    def reject(*args,**kwargs):raise AssertionError('Network prohibited during import')
    packs.request.urlopen=reject
    desktop=app.Desktop()
    thread=threading.Thread(target=desktop.loop,daemon=True)
    thread.start()
    try:
        subprocess.run(['node',repo/'tests/import_browser.cjs'],
          input=(desktop.origin+'/#'+desktop.key).encode(),check=True)
        for k in ('4B','9B'):assert packs.complete(home,k)
    finally:
        desktop.quitting=True
        thread.join(timeout=3)
