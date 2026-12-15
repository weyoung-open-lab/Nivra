"""AIME 2024, default mode or two preset reasoning probes, one attempt per problem."""
import hashlib,json,re,subprocess,sys,time
from pathlib import Path
root,model,out=Path(sys.argv[1]).resolve(),sys.argv[2],Path(sys.argv[3]).resolve()
sys.path.insert(0,str(root/'windows'))
import packs,inference
instruction='Solve the following math problem. Return only the final integer between 0 and 999 in \\boxed{} with no other text.\n\n'
url='https://datasets-server.huggingface.co/rows?dataset=HuggingFaceH4%2Faime_2024&config=default&split=train&offset=0&length=30'
raw=json.loads(subprocess.check_output(['curl','-fsSL','--retry','4',url]))
rows=sorted((r['row']['url'],r['row']['problem'],r['row']['answer']) for r in raw['rows'])
assert len(rows)==30 and hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()=='0f94cbfa613ad81a4f054a88642463da7376c5e37e3b50342b28d344fdc49abc'
probe=sys.argv[4] if len(sys.argv)>4 else None
if probe and probe.startswith('split-'):
    paper=probe[6:]
    assert paper in ('I','II')
    rows=[row for row in rows if f'/2024_AIME_{paper}_Problems/' in row[0]]
    assert len(rows)==15
    probe=None
elif probe:
    assert model=='9B' and probe in ('I','II')
    rows=[row for row in rows if row[0].endswith(f'/2024_AIME_{probe}_Problems/Problem_1')]
    assert len(rows)==1
def parse(s):
    s=s.strip().strip('$').strip()
    if (s.startswith('\\(') and s.endswith('\\)')) or (s.startswith('\\[') and s.endswith('\\]')):
        s=s[2:-2].strip()
    m=re.fullmatch(r'(?:\\boxed\s*\{\s*([0-9]{1,3})\s*\}|([0-9]{1,3}))',s)
    return int(m[1] or m[2]) if m else None

packs.install(inference.Session(lambda **kw:None,root),dict(model=model,device='cpu',media='none',consent=True))
out.mkdir(exist_ok=True,parents=True)
answers=[]
for link,problem,truth in rows:
    events=[]
    job=inference.Session(lambda **kw:events.append(kw),root)
    start=time.monotonic()
    job.run(dict(model=model,prompt=instruction+problem,reason=bool(probe)))
    elapsed=round(time.monotonic()-start,1)
    response=''
    for e in events:
        if e.get('reset'):response=''
        response+=e.get('token','')
    pred=parse(response)
    answers.append(dict(url=link,seconds=elapsed,expected=int(truth),prediction=pred,correct=pred==int(truth),
                        reply_hash=hashlib.sha256(response.encode()).hexdigest()))
    (out/(model+'-math.json')).write_text(json.dumps(answers,indent=2),encoding='utf-8')
    print(len(answers),round(elapsed,1),pred==int(truth),flush=True)
print('Correct',sum(r['correct'] for r in answers),'of',len(rows))
