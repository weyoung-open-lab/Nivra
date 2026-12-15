"""Small offline regression suite. No large weights or network required."""
import base64, io, json, os, sys, tempfile, unittest, zipfile
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'windows'))
from inference import Session, native, upload, reader, localtools4, coder41

def attachment(name,data):
    return {'name':name,'data':base64.b64encode(data).decode()}

def extract(name,data):
    payload=dict(prompt='提取要点',attachments=[attachment(name,data)])
    reader.prepare(payload,lambda **kw:None,upload,native)
    return payload['files']

def zipped(entries):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for name,value in entries.items():z.writestr(name,value)
    return buf.getvalue()

class CoreTests(unittest.TestCase):
    def test_numeric(self):
        for prompt,value in [('/calc 0.1+0.2','0.3'),('（5＋3）×2','16'),('/calc 1/4','0.25')]:
            self.assertEqual(localtools4.dispatch({'prompt':prompt})[0],value)
    def test_tools(self):
        for prompt in ['/calc 1/0','/calc print(1)','/json {"x":1,"x":2}','/check def x(:']:
            self.assertIn('无法完成检查',localtools4.dispatch({'prompt':prompt})[0])
        self.assertIn('通过',localtools4.dispatch({'prompt':'/check raise RuntimeError()'})[0])
        self.assertIsNone(localtools4.dispatch({'prompt':'2026-12-15'}))
    def test_file_boundaries(self):
        self.assertRaises(reader.Problem,upload,attachment('large.txt',b'x'*(2*1024**2+1)))
        self.assertRaises(reader.Problem,extract,'empty.pdf',b'')
        self.assertRaises(reader.Problem,extract,'bad.docx',b'unknown data')
        self.assertRaises(KeyError,upload,{'name':'bad.txt','path':'/etc/passwd'})
        self.assertRaises(reader.Problem,extract,'old.doc',b'no')
        self.assertEqual(reader.selected_pages('检查第 3 至 5 页以及第 8 页'),{3,4,5,8})
    def test_docx(self):
        xml='<w:document xmlns:w="urn:word"><w:body><w:p><w:r><w:t>Nivra 123</w:t></w:r></w:p></w:body></w:document>'
        self.assertIn('Nivra 123',extract('note.docx',zipped({'word/document.xml':xml})))
    def test_slides(self):
        xml='<p:sld xmlns:p="urn:p" xmlns:a="urn:a"><a:p><a:r><a:t>Project 426</a:t></a:r></a:p></p:sld>'
        self.assertIn('Project 426',extract('note.pptx',zipped({'ppt/slides/slide1.xml':xml})))
    def test_pdf(self):
        from pypdf import PdfWriter
        from pypdf.generic import NameObject as N, DictionaryObject as D, DecodedStreamObject
        writer=PdfWriter()
        page=writer.add_blank_page(width=200,height=100)
        font=D({N('/Type'):N('/Font'),N('/Subtype'):N('/Type1'),N('/BaseFont'):N('/Helvetica')})
        page[N('/Resources')]=D({N('/Font'):D({N('/F1'):font})})
        stream=DecodedStreamObject()
        stream.set_data(b'BT /F1 14 Tf 12 60 Td (Nivra 943) Tj ET')
        page[N('/Contents')]=writer._add_object(stream)
        buf=io.BytesIO()
        writer.write(buf)
        self.assertIn('Nivra 943',extract('note.pdf',buf.getvalue()))
    def test_excel(self):
        import openpyxl
        book=openpyxl.Workbook()
        book.active.append(['Nivra',60,'=B1*2'])
        buf=io.BytesIO()
        book.save(buf)
        result=extract('table.xlsx',buf.getvalue())
        self.assertIn('Nivra',result)
        self.assertIn('B1*2',result)
    def test_long_read(self):
        text='other\n'*4000+'result 735'
        d=dict(prompt='请读取最后一行',attachments=[attachment('text.md',text.encode())])
        reader.prepare(d,lambda **kw:None,upload,native)
        self.assertIn('result 735',d['files'])
    def test_context_and_syntax(self):
        calls=[]
        s=Session(lambda **kw:calls.append(kw))
        def fake(messages,stream):
            self.assertIn('BLUE',messages[-1]['content'])
            return '```python\ndef x(:\n```'
        s.ask=fake
        s.run({'prompt':'检查附件 Python','attachments':[attachment('x.txt',b'BLUE')]})
        self.assertIn('语法检查未通过',calls[-1]['check'])
    def test_svg(self):
        import vector
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/'unsafe.png'
            with self.assertRaises(ValueError):
                vector.draw('scene',False,target,lambda *a:'<svg><script>alert()</script></svg>',
                            lambda *a:[],lambda **kw:None)
            self.assertFalse(target.exists())

if __name__=='__main__':unittest.main()
