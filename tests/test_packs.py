import hashlib,io,json,sys,tempfile,unittest,zipfile
from pathlib import Path
from unittest import mock
repo=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(repo/'windows'))
import packs,volumes

class Stub:
    stopped=False
    def __init__(self,home):self.home=home
    def send(self,**kw):pass

class Reply(io.BytesIO):
    status=206
    headers={'Content-Range':'bytes 3-5/6'}

class ManagerTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.session=Stub(self.root)
    def test_hardware_recommendations(self):
        if sys.platform=="win32":
            actual=packs.inventory(self.root)
            self.assertGreater(actual["ram"],0)
            self.assertGreater(actual["available"],0)
            self.assertGreater(actual["disk"],0)
        for gb,target in [(8,"2B"),(16,"4B"),(24,"9B"),(32,"9B")]:
            with mock.patch.object(packs,"memory",return_value=(gb*packs.GIB,gb*packs.GIB//2)),mock.patch.object(packs,"gpu",return_value={"mb":8192}):
                plan=packs.inventory(self.root)
                self.assertEqual(plan["suggested"],target)
                self.assertEqual(plan["gpu"]["mb"],8192)
                self.assertEqual(plan["installed"],[])
        s=plan["sizes"]
        for m,expected in [("4B",9.36),("9B",12.55)]:
            size=sum(s[k] for k in (m,"deps","cuda","photo","video"))
            self.assertEqual(round(size/1e9,2),expected)
    def test_allowed(self):
        for key in ('../etc','4B/../9B','big'):
            self.assertRaises(ValueError,packs.steps,self.root,key,'none','cpu')
        self.assertRaises(ValueError,packs.steps,self.root,'4B','video','../bad')
        with mock.patch('urllib.request.urlopen',side_effect=AssertionError):
            self.assertRaises(ValueError,packs.install,self.session,dict(model='9B',media='none',device='cpu'))
            self.assertRaises(ValueError,packs.install,self.session,dict(model='4B',media='none',local=True))
    def test_catalog(self):
        for entries in packs.CAT.values():
            for name,url,digest,size in entries:
                self.assertNotIn('..',name)
                self.assertTrue(url.startswith('https://'))
                self.assertEqual(len(bytes.fromhex(digest)),32)
                self.assertGreater(size,0)
        for k in ('4B','9B'):
            self.assertEqual(sum(row[-1] for row in volumes.layout(k,packs.CAT[k])),packs.total(k))
    def test_resume_and_reuse(self):
        target=self.root/'item'
        target.with_suffix('.part').write_bytes(b'abc')
        entry=['item','https://invalid.invalid/item',hashlib.sha256(b'abcdef').hexdigest(),6]
        with mock.patch('urllib.request.urlopen',return_value=Reply(b'def')) as url:
            for i in range(2):packs.download(target,entry,lambda:None,lambda n:None)
            self.assertEqual(url.call_count,1)
            self.assertEqual(url.call_args.args[0].get_header('Range'),'bytes=3-')
        self.assertEqual(target.read_bytes(),b'abcdef')
    def test_offline(self):
        for model in ['4B','9B']:
            data=[b'a'*130,b'b'*21]
            entries=[(f'{i}.gguf','https://example.invalid/',hashlib.sha256(b).hexdigest(),len(b)) for i,b in enumerate(data)]
            with mock.patch.dict(packs.CAT,{model:entries}),mock.patch('urllib.request.urlopen',side_effect=AssertionError):
                for name in volumes.names(model):
                    with zipfile.ZipFile(self.root/name,'w') as archive:
                        for pack,i,member,offset,length in volumes.layout(model,entries):
                            if pack==name:archive.writestr(member,data[i][offset:offset+length])
                self.assertIn(model,packs.inventory(self.root)['local'])
                packs.install(self.session,dict(model=model,local=True,media='none'))
                self.assertTrue(packs.complete(self.root,model))
                for i,(p,_) in enumerate(packs.resources(self.root,model)):self.assertEqual(p.read_bytes(),data[i])
                (self.root/volumes.names(model)[0]).write_bytes(b'bad')
                self.assertRaises(ValueError,packs.install,self.session,dict(model=model,local=True,media='none'))
    def test_windows_uses_matching_projector(self):
        for k in packs.MODELS:
            files=packs.resources(self.root,k)
            self.assertEqual(files[1][0].parent,self.root/'models'/k)
            self.assertIn(k,files[0][0].name)
            self.assertIn(k,files[1][1][1])
    def test_cancel_is_offline(self):
        def stop():raise InterruptedError
        with mock.patch('urllib.request.urlopen',side_effect=AssertionError):
            self.assertRaises(InterruptedError,packs.download,self.root/'file',packs.CAT['4B'][0],stop,lambda n:None)
if __name__=='__main__':unittest.main()
