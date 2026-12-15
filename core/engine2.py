import os,sys,json,time,subprocess as sp,socket,urllib.request as req,signal,random,re,traceback
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',PYTORCH_ENABLE_MPS_FALLBACK='1',OLLAMA_NOPRUNE='1',OLLAMA_NO_CLOUD='1',TOKENIZERS_PARALLELISM='false')
def say(**data):print(json.dumps(data,ensure_ascii=False),flush=True)
opener=req.build_opener(req.ProxyHandler({}))
def ask(messages,limit=4096,stream=False):
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0));host='127.0.0.1:'+str(sock.getsockname()[1])
 process=sp.Popen(['./runtime/ollama/ollama','serve'],env=dict(os.environ,OLLAMA_HOST=host,OLLAMA_MODELS=str(Path('runtime/models').resolve())),stdout=sys.stderr,start_new_session=True)
 try:
  for i in range(150):
   if process.poll()!=None:raise RuntimeError('Ollama 启动失败')
   try:
    with opener.open('http://'+host+'/api/version',timeout=2):break
   except OSError:time.sleep(.1)
  data=dict(model='qwen3.5:4b',messages=messages,think=False,stream=True,keep_alive=0,options=dict(num_ctx=12288,num_predict=limit,temperature=.45 if stream else .2))
  result=''
  with opener.open('http://'+host+'/api/chat',json.dumps(data).encode(),timeout=240) as r:
   for line in r:
    d=json.loads(line)
    if 'error' in d:raise RuntimeError(d['error'])
    token=d['message']['content'];result+=token
    if stream and token:say(token=token)
    if d.get('done_reason')=='length' and stream:say(status='已达本次输出上限，可输入「继续」')
  if not result.strip():raise RuntimeError('模型没有返回内容，请重试')
  return result
 finally:
  if process.poll() is None:
   os.killpg(process.pid,signal.SIGTERM)
   try:process.wait(timeout=5)
   except sp.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL)
def chat(system,prompt,history=[]):
 return [dict(role='system',content=system)]+history+[dict(role='user',content=prompt)]
