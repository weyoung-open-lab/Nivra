"""Per-request offline inference. The model receives content, never file paths."""
import base64, io, json, os, secrets, socket, subprocess, sys, time
from pathlib import Path
from urllib import request, error

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / 'core'))
import coder41, localtools4, readparts41 as reader
from PIL import Image, ImageOps

def upload(item):
    name = str(item['name']).replace('\\','/').split('/')[-1][:180]
    ext = Path(name).suffix.lower()
    if ext in {'.doc', '.rtf', '.heic', '.heif'}:
        raise reader.Problem('Windows 版请先转换为 DOCX 或 PNG')
    size = 32 if ext in reader.IMAGES | reader.DOCS else 2
    raw = base64.b64decode(item['data'], validate=True)
    reader.require(0 < len(raw) <= size*reader.MB, f'文件为空或超过 {size} MB')
    return name, raw

def native(kind, data, option):
    if kind == 'image':
        with Image.open(io.BytesIO(data), formats=('JPEG','PNG','TIFF','WEBP')) as im:
            w,h = im.size
            reader.require(w*h <= 32000000, '图片超过 3200 万像素')
            im.thumbnail((option,option))
            framed = ImageOps.exif_transpose(im).convert('RGBA')
            white = Image.new('RGB',framed.size,'white')
            white.paste(framed,mask=framed.getchannel('A'))
            buf = io.BytesIO()
            white.save(buf,'JPEG',quality=90)
            return [dict(width=w,height=h,text='',base64=base64.b64encode(buf.getvalue()).decode())]
    from pypdf import PdfReader
    pdf = PdfReader(io.BytesIO(data))
    reader.require(not pdf.is_encrypted,'请先解锁 PDF')
    count = len(pdf.pages)
    pages = list(map(int, option.split(','))) if option else range(1,count+1)
    reader.require(len(pages) <= 120,'一次最多 120 页，请指定第 1 至 120 页等范围')
    rows = []
    for i in pages:
        reader.require(1 <= i <= count, '页码超出 PDF 范围')
        text = pdf.pages[i-1].extract_text() or ''
        rows.append(dict(text=text[:80000],page=i,pages=count,scanned=False))
    reader.require(any(r['text'].strip() for r in rows),'扫描版 PDF 请先将页面另存为图片再附上')
    return rows

def chat(system, prompt, history=()):
    return [dict(role='system', content=system), *history, dict(role='user', content=prompt)]

class Session:
    def __init__(self, emit, home=ROOT):
        self.home, self.emit = home, emit
        self.proc = None
        self.stopped = False

    def stop(self):
        self.stopped = True
        p = self.proc
        if p and p.poll() is None:
            try: p.kill()
            except ProcessLookupError: pass

    def send(self, **data):
        if self.stopped: raise InterruptedError('已停止')
        self.emit(**data)

    def ask(self, messages, limit=3072, stream=False):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0))
            port = sock.getsockname()[1]
        host = f'http://127.0.0.1:{port}'
        client = request.build_opener(request.ProxyHandler({}))
        key = secrets.token_hex(32)
        headers = {'Authorization':'Bearer '+key,'Content-Type':'application/json'}
        vision = messages[-1].pop('images',[])
        if vision:
            last = messages[-1]
            last['content'] = [dict(type='image_url',image_url=dict(url='data:image/jpeg;base64,'+img)) for img in vision]+[dict(type='text',text=last['content'])]
        engine = self.home/'engine'/('llama-server.exe' if os.name=='nt' else 'llama-server')
        models = self.home/'models'
        args = [str(engine),'-m',str(models/'Qwen3.5-2B-Q4_K_M.gguf'),
                '--offline','--no-webui','--host','127.0.0.1','--port',str(port),
                '--api-key',key,'--parallel','1','-c','12288','-t',str(max(1,min(4,(os.cpu_count() or 2)//2))),
                '--jinja','--chat-template-kwargs','{"enable_thinking":false}']
        if vision: args += ['--mmproj',str(models/'mmproj-F16.gguf'),'--image-max-tokens','512']
        else: args += ['--no-mmproj']
        opts = {}
        if os.name == 'nt':
            opts['creationflags'] = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
        self.send(status='正在加载本地视觉模型…' if vision else '正在加载 Qwen3.5 · 2B…')
        env = {k:v for k,v in os.environ.items() if not k.startswith(('LLAMA_', 'GGML_', 'HF_'))}
        with subprocess.Popen(args, cwd=engine.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              stdin=subprocess.DEVNULL, env=env, **opts) as p:
            self.proc = p
            try:
                for _ in range(600):
                    if self.stopped: raise InterruptedError
                    if p.poll() is not None: raise RuntimeError('推理启动失败，请检查 AVX2 支持、可用内存和解压目录')
                    try:
                        with client.open(request.Request(host+'/health',headers=headers),timeout=1) as resp:
                            if resp.status == 200: break
                    except OSError: time.sleep(.15)
                else: raise RuntimeError('载入模型超时，请关闭占用内存的应用后重试')
                body = dict(messages=messages,model='nivra',stream=True,max_tokens=limit,temperature=.32,
                            chat_template_kwargs={'enable_thinking':False})
                if not stream: body['stop']=['</svg>']
                req = request.Request(host+'/v1/chat/completions',json.dumps(body).encode(),headers)
                self.send(status='正在本机推理…')
                result = ''
                try:
                    with client.open(req,timeout=300) as r:
                        for line in r:
                            if self.stopped: raise InterruptedError
                            if not line.startswith(b'data: '): continue
                            if line.strip() == b'data: [DONE]': break
                            part = json.loads(line[6:])['choices'][0]
                            token = part['delta'].get('content') or ''
                            if stream and token: self.send(token=token)
                            result += token
                            if part.get('finish_reason')=='length':
                                self.send(status='本次达到输出上限，可以继续提问')
                except error.HTTPError as ex:
                    raise RuntimeError('模型拒绝了输入，请缩短上下文或减少附件后重试') from ex
                if not stream and '<svg' in result and '</svg>' not in result and result.strip().endswith('>'):
                    result += '</svg>'
                return result
            finally:
                if p.poll() is None: p.kill()
                p.wait()
                self.proc = None

    def run(self, payload):
        prompt = str(payload['prompt']).strip()
        reader.require(0 < len(prompt) <= 8000, '请输入 1 至 8000 字')
        mode = payload.get('mode','chat')
        attached = payload.get('attachments',[])
        if mode in ('image','video'):
            reader.require(not attached,'插画和动画暂只支持文字描述')
            seconds = int(payload.get('seconds',5))
            reader.require(5 <= seconds <= 10,'请选择 5 到 10 秒')
            import vector, tempfile
            from webm import frames
            is_movie = mode=='video'
            with tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp)/('art.webm' if is_movie else 'art.png')
                note = vector.draw(coder41.safe(prompt),is_movie,target,self.ask,chat,self.send,seconds,frames)
                self.send(media=base64.b64encode(target.read_bytes()).decode(),kind=mode,check=note)
            return
        d = dict(prompt=prompt,history=[{'role':e.get('role'),'content':str(e['content'])[:12000]}
                                        for e in payload.get('history',[])[-10:]])
        if attached:
            d['attachments'] = attached
            reader.prepare(d,self.send,upload,native)
        else:
            tool = localtools4.dispatch(d)
            if tool:
                self.send(token=tool[0],check=tool[1])
                return
        _,note = coder41.run(d,self.send,(self.ask,chat))
        if note: self.send(check=note)
