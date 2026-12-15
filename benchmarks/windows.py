"""Collect first answers. This runner never executes generated program text."""
import base64, json, os, sys, time
from pathlib import Path
root,model,out=Path(sys.argv[1]).resolve(),sys.argv[2],Path(sys.argv[3]).resolve()
sys.path[:0]=[str(root/'windows'),str(Path(__file__).resolve().parent)]
import packs,inference
from cases import specs
out.mkdir(exist_ok=True,parents=True)
answers=[]
def run(label,prompt,files=''):
    events=[]
    job=inference.Session(lambda **kw:events.append(kw),root)
    payload=dict(prompt=prompt,model=model,reason=False)
    if files:
        payload['attachments']=[dict(name='intervals.py',data=base64.b64encode(files.split('\n',1)[1].encode()).decode())]
    start=time.monotonic()
    job.run(payload)
    elapsed=round(time.monotonic()-start,1)
    response=''
    for e in events:
        if e.get('reset'):response=''
        response+=e.get('token','')
    answers.append(dict(id=label,model=model,prompt=prompt,context=files,answer=response,seconds=elapsed))
    (out/(model+'.json')).write_text(json.dumps(answers,ensure_ascii=False,indent=2),encoding='utf-8')
    print(label,elapsed,len(response),flush=True)

packs.install(inference.Session(lambda **kw:None,root),dict(model=model,device='cpu',media='none',consent=True))
for label,name,q,files,cases in specs():
    run(name,q+' 仅返回一个带 python 标识的代码块，包含完整函数和所需标准库导入。不写示例。',files)
run('svg','Generate an SVG of a pelican riding a bicycle')
