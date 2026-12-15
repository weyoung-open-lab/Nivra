"""Verify the frozen public 1.1 measurements and bundled report without network or model inference."""
import base64, csv, hashlib, json, re, sys, unittest
from pathlib import Path
from html.parser import HTMLParser
base=Path(__file__).resolve().parents[1]/'benchmarks'
sys.path.insert(0,str(base))
from cases import specs

def read(name):
    with (base/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.reader(f))[1:]

class Content(HTMLParser):
    def __init__(self):
        super().__init__()
        self.internal=[]
        self.remote=[]
        self.messages=[]
    def handle_starttag(self,tag,attrs):
        if tag in ('script','iframe','object','embed','form'):
            self.messages.append(tag)
        for k,v in attrs:
            if k.startswith('on'):self.messages.append(k)
            if k=='href' and not v.startswith(('#','https://')):self.messages.append(v[:40])
            if k=='src':
                if not v.startswith(('data:image/png;base64,','data:video/mp4;base64,')):
                    self.remote.append(v[:40])
                    continue
                self.internal.append(hashlib.sha256(base64.b64decode(v.split(',',1)[1],validate=True)).hexdigest())

class Report(unittest.TestCase):
    def test_historical_references(self):
        for path in (base.parent/'README.md',base/'README.md',base.parent/'docs/VERIFICATION.md'):
            tables=re.findall(r'(?:^\|.*\n)+',path.read_text(encoding='utf-8'),re.M)
            self.assertTrue(tables)
            for table in tables:
                self.assertIn('GPT-4o',table)
                self.assertEqual(len({line.count('|') for line in table.splitlines()}),1)
        report=(base/'report.html').read_text(encoding='utf-8')
        for table in re.findall(r'<table\b.*?</table>',report,re.S):
            self.assertIn('GPT-4o',table)
        for label in ('Claude 3 Opus','Gemini 1.5 Pro','HumanEval','未跑同题','无逐题记录','无同机数据'):
            self.assertIn(label,report)
        self.assertIn('GPT-4o 未跑同题',(base.parent/'windows/index.html').read_text(encoding='utf-8'))

    def test_examples(self):
        html=(base/'report.html').read_text(encoding='utf-8')
        self.assertNotIn('数据采集中',html)
        self.assertIn('GPT-4o',html)
        p=Content()
        p.feed(html)
        self.assertEqual(p.messages+p.remote,[])
        samples=sorted(hashlib.sha256(f.read_bytes()).hexdigest() for f in (base/'samples').iterdir() if f.suffix in ('.png','.mp4'))
        self.assertGreaterEqual(len(samples),3)
        self.assertEqual(sorted(p.internal),samples)
    def test_math(self):
        rows=read('aime2024.csv')
        self.assertEqual({(r[0],int(r[1])) for r in rows},{(p,i) for p in ['I','II'] for i in range(1,16)})
        self.assertEqual(len(rows),30)
        for r in rows:
            self.assertEqual(len(r),24)
            for i in range(5):
                ans,correct,elapsed,digest=r[3+i*4:7+i*4]
                self.assertEqual(int(correct),int(ans==r[2]))
                self.assertGreater(float(elapsed),0)
                if i<3:self.assertRegex(digest,r'^[0-9a-f]{64}$')
        checks=read('reasoning.csv')
        self.assertEqual(len(checks),2)
        for paper,r in zip(('I','II'),checks):
            q=next(x for x in rows if x[:2]==[paper,'1'])
            self.assertEqual(r[:4],[paper+' · 1',q[2],q[11],q[13]])
            self.assertGreater(float(r[5]),0)
            self.assertRegex(r[6],r'^[0-9a-f]{64}$')
    def test_coding(self):
        results=json.loads((base/'responses.json').read_text(encoding='utf-8'))
        rows=read('coding.csv')
        self.assertEqual(set(results),{'2B','4B','9B'})
        self.assertEqual(len(rows),20)
        for m,g in results.items():
            self.assertEqual(len(g),5)
            ui=(base.parent/'windows/index.html').read_text(encoding='utf-8')
            self.assertIn(m+'  '+str(sum(r['correct'] for r in g))+'/44',ui)
            self.assertEqual(sum(r['count'] for r in g),44)
            for r,(label,name,_,_,cases) in zip(g,specs()):
                self.assertEqual((r['id'],r['label'],r['count']),(name,label,len(cases)))
                self.assertEqual(len(r['cases']),len(cases))
                self.assertTrue(set(r['cases'])<={0,1})
                self.assertEqual(sum(r['cases']),r['correct'])
                self.assertIn([m,label,name,str(r['correct']),str(len(cases)),str(r['seconds']),' '.join(map(str,r['cases']))],rows)

if __name__=='__main__':unittest.main()
