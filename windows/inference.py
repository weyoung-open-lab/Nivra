"""Per-request offline inference. The model receives content, never file paths."""
import base64, io, json, os, secrets, socket, subprocess, sys, time
from pathlib import Path
from urllib import request, error

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / 'core'))
import re, tempfile, packs
import coder41, localtools4, readparts41 as reader
from PIL import Image, ImageOps

def integer_only(prompt):
    """Apply a short output budget only to explicit requests for a single integer."""
    if re.search(r'```|\b(?:python|javascript|typescript|function|algorithm|write code|return type)\b|写代码|函数|编程|代码块',prompt,re.I):
        return False
    return bool(re.search(r'\b(?:return|give|output|reply with|provide)\s+(?:only|just)\s+(?:(?:the|a|an)\s+)?(?:(?:final|single)\s+)?integer\b|(?:只|仅)(?:需|要)?(?:返回|输出|给出|回答)(?:一个|最终|最后的)?整数(?:答案)?(?=$|[\s。！,，?？])',prompt,re.I))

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
        self.model = "2B"
        self.reason = False
        self.limited = False

    def stop(self):
        self.stopped = True
        p = self.proc
        if p and p.poll() is None:
            try: p.kill()
            except ProcessLookupError: pass

    def send(self, **data):
        if self.stopped: raise InterruptedError('已停止')
        self.emit(**data)

    def ask(self, messages, limit=3072, stream=False, svg=True):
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
        if not packs.complete(self.home,self.model):
            raise ValueError('请到模型中心下载 '+self.model+' 及其视觉组件')
        models = self.home/'models'/self.model
        _,available=packs.memory()
        if available and available < {'2B':1.6,'4B':3.5,'9B':6.5}[self.model]*packs.GIB:
            raise ValueError('可用内存较少，请关闭其他程序或切换更小的模型')
        thinking=stream and self.reason and self.model=='9B'
        if stream and self.model=='9B':limit=8192 if thinking else 6144
        args = [str(engine),'-m',str(models/f'Qwen3.5-{self.model}-Q4_K_M.gguf'),
                '--offline','--no-webui','--host','127.0.0.1','--port',str(port),
                '--api-key',key,'--parallel','1','-c','24576' if self.model=='9B' else '12288','-t',str(max(1,min(4,(os.cpu_count() or 2)//2))),
                '--jinja','--chat-template-kwargs',json.dumps({'enable_thinking':thinking})]
        if thinking:args += ['--reasoning-format','deepseek','--reasoning-budget','2048']
        if stream and not thinking and not vision and getattr(self,'short_integer',False):
            limit=min(limit,128)
        if vision: args += ['--mmproj',str(models/'mmproj-F16.gguf'),'--image-max-tokens','512']
        else: args += ['--no-mmproj']
        opts = {}
        if os.name == 'nt':
            opts['creationflags'] = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
        self.send(status='正在加载本地视觉模型…' if vision else f'正在加载 Qwen3.5 · {self.model}…')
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
                            chat_template_kwargs={'enable_thinking':thinking})
                if not stream and svg: body['stop']=['</svg>']
                req = request.Request(host+'/v1/chat/completions',json.dumps(body).encode(),headers)
                self.send(status='9B · 正在深度思考…' if thinking else '正在本机推理…')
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
                                if stream:self.limited=True
                                self.send(status='本次达到输出上限，可以继续提问')
                except error.HTTPError as ex:
                    raise RuntimeError('模型拒绝了输入，请缩短上下文或减少附件后重试') from ex
                if not stream and svg and '<svg' in result and '</svg>' not in result and result.strip().endswith('>'):
                    result += '</svg>'
                return result
            finally:
                if p.poll() is None: p.kill()
                p.wait()
                self.proc = None

    def worker(self,data):
        opts={}
        if os.name=='nt':
            opts['creationflags']=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS
        result=None
        with tempfile.TemporaryFile() as logs, subprocess.Popen(
            [sys.executable,'-I','-B','-X','utf8',str(HERE/'render_win.py')],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=logs,**opts) as p:
            self.proc=p
            try:
                if self.stopped:raise InterruptedError
                p.stdin.write(json.dumps(data).encode()+b'\n')
                p.stdin.close()
                for line in p.stdout:
                    if self.stopped:raise InterruptedError
                    try:row=json.loads(line)
                    except ValueError:continue
                    if row.get('error'):raise RuntimeError(row['error'])
                    if 'result' in row:result=row['result']
                    if 'status' in row:self.send(status=row['status'])
                if p.wait() or not result:
                    if os.environ.get('NIVRA_TEST')=='1':
                        logs.seek(0)
                        print(logs.read().decode(errors='replace')[-1600:],file=sys.stderr)
                    raise RuntimeError('创作进程退出，请检查内存、显卡驱动和 Windows 运行库')
                return result
            finally:
                if p.poll() is None:p.kill()
                p.wait()
                self.proc=None

    def diffusion(self,payload,prompt,video,seconds):
        device=payload.get('device','cpu')
        if not packs.ready(self.home,device) or not packs.complete(self.home,'photo') or (video and not packs.complete(self.home,'video')):
            raise ValueError('请先在模型中心安装所需的写实创作组件')
        seed=str(payload.get('seed','')).strip()
        if seed and (not seed.isdigit() or not 0<=int(seed)<2**32):raise ValueError('种子应为 0 至 4294967295 的整数')
        ratio=int(payload.get('ratio',0))
        if ratio not in range(3):raise ValueError('画面比例无效')
        if not prompt.isascii():
            self.send(status='正在本机翻译画面描述…')
            system='Translate the scene to short English visual tags. Keep subject, action, color, camera angle and art style. No commentary. Use only English, under 45 words.'
            translated=self.ask(chat(system,coder41.safe(prompt)),limit=115,svg=False)
            prompt=translated.encode('ascii','ignore').decode().strip()
            if not re.search('[a-zA-Z]',prompt):raise ValueError('未能翻译画面，请改用英文描述')
        _,free=packs.memory()
        minimum=(6 if video else 4) if device=='cpu' else 3
        if free and free<minimum*packs.GIB:
            raise ValueError('当前可用内存不足，请关闭其他应用后重试')
        self.send(status='正在加载本地创作引擎…')
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/('movie.mp4' if video else 'picture.png')
            note=self.worker(dict(device=device,prompt=prompt,mode=2 if video else 1,seed=seed,
                                  ratio=ratio,quality=payload.get('quality') is True,seconds=seconds,
                                  styleTag='photorealistic, natural light, realistic textures',output=str(file)))
            self.send(media=base64.b64encode(file.read_bytes()).decode(),kind='video' if video else 'image',
                      format=file.suffix[1:],check=' · '.join(note.split('\n')[-2:]))

    def run(self, payload):
        self.model=payload.get('model','2B')
        if self.model not in packs.MODELS:raise ValueError('模型不可用')
        self.reason=payload.get('reason') is True
        self.limited=False
        prompt = str(payload['prompt']).strip()
        self.short_integer=not payload.get('attachments') and integer_only(prompt)
        reader.require(0 < len(prompt) <= (14000 if self.model=='9B' else 8000), '请缩短问题或切换 9B')
        mode = payload.get('mode','chat')
        attached = payload.get('attachments',[])
        if mode in ('image','video'):
            reader.require(not attached,'插画和动画暂只支持文字描述')
            seconds = int(payload.get('seconds',5))
            reader.require(5 <= seconds <= 10,'请选择 5 到 10 秒')
            if payload.get('render')=='diffusion':
                return self.diffusion(payload,prompt,mode=='video',seconds)
            import vector
            from webm import frames
            is_movie = mode=='video'
            with tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp)/('art.webm' if is_movie else 'art.png')
                note = vector.draw(coder41.safe(prompt),is_movie,target,self.ask,chat,self.send,seconds,frames)
                self.send(media=base64.b64encode(target.read_bytes()).decode(),kind=mode,check=note)
            return
        d = dict(prompt=prompt,large_windows=self.model=='9B',history=[{'role':e.get('role'),'content':str(e['content'])[:12000]}
                                        for e in payload.get('history',[])[-10:]])
        if attached:
            d['attachments'] = attached
            d['deep']=self.model=='9B'
            reader.prepare(d,self.send,upload,native)
            d['deep']=False
        else:
            tool = localtools4.dispatch(d)
            if tool:
                self.send(token=tool[0],check=tool[1])
                return
        _,note = coder41.run(d,self.send,(self.ask,chat))
        if self.limited:note=(note+' · ' if note else '')+'已达本次输出上限，可以继续提问'
        if note:self.send(check=note)
