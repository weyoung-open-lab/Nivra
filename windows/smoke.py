"""Offline release checks, also available via Nivra.exe --self-test."""
import base64, io, json, os, sys, threading
from urllib import request, error
from pathlib import Path
from PIL import Image, features
from app import Desktop
from inference import Session, ROOT

def run(home=ROOT, full=True, model="2B"):
    assert features.check('webp')
    import resvg_py, openpyxl, olefile, xlrd, pypdf, defusedxml
    events=[]
    send=lambda **kw: events.append(kw)
    job=Session(send,home)
    job.run(dict(prompt='/calc 0.1+0.2'))
    assert events[-1]['token']=='0.3'
    print('Local arithmetic OK',flush=True)
    s=Desktop()
    t=threading.Thread(target=s.loop,daemon=True)
    t.start()
    opener=request.build_opener(request.ProxyHandler({}))
    try:
        for route in ['/', '/report', '/app.js','/style.css','/nivra.png']:
            with opener.open(s.origin+route) as r: assert r.status==200 and len(r.read())>200
        for route,body in [('/run',b'{}'),('/../core/coder41.py',None)]:
            try: opener.open(s.origin+route,body)
            except error.HTTPError as ex: assert ex.code in (403,404)
            else: raise AssertionError('Access should have been rejected')
        req=request.Request(s.origin+'/run',json.dumps({'prompt':'/calc 72/8'}).encode(),
                            {'Origin':s.origin,'X-Nivra':s.key})
        with opener.open(req) as r:
            results=[json.loads(line) for line in r]
            assert results[0]['token']=='9' and results[-1]['done']
        print('HTTP, session guard and UI assets OK',flush=True)
    finally:
        s.quitting=True
        t.join(timeout=3)
    for mode in ('image','video'):
        events.clear()
        fake=Session(send,home)
        fake.ask=lambda *a,**k: '<svg viewBox="0 0 640 640"><rect width="640" height="640" fill="skyblue"/><g id="move"><circle cx="200" cy="200" r="95" fill="orange"/></g></svg>'
        fake.run(dict(mode=mode,seconds=5,prompt='sun'))
        data=base64.b64decode(events[-1]['media'])
        if mode=='image': assert Image.open(io.BytesIO(data)).size==(1280,1280)
        else: assert data[:4]==bytes.fromhex('1a45dfa3') and len(data)>10000
        print(mode,'renderer OK',flush=True)
    if not full:return
    def answer(**payload):
        events.clear()
        job.run(dict(payload,model=model))
        return ''.join(e.get('token','') for e in events).strip()
    out=answer(prompt='Reply with the single word Nivra.')
    print('Text model:',out[:100],flush=True)
    assert 'nivra' in out.lower(), out[:100]
    img=Image.new('RGB',(336,336),'red')
    buf=io.BytesIO()
    img.save(buf,'PNG')
    out=answer(prompt='What color fills this image? Choose red, blue or green. One English word.',
               attachments=[dict(name='sample.png',data=base64.b64encode(buf.getvalue()).decode())])
    print('Vision model:',out[:100],flush=True)
    assert 'red' in out.lower() or '红' in out,out[:100]

if __name__=='__main__':
    import packs
    installed=packs.inventory(ROOT)['installed']
    run(full='--quick' not in sys.argv and bool(set(installed)&set(packs.MODELS)),
        model=next((k for k in packs.MODELS if k in installed),'2B'))
