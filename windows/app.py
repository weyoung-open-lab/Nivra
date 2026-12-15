"""Nivra desktop bridge. All state is per launch. No remote services."""
import packs
import hmac, json, os, secrets, subprocess, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from inference import HERE, ROOT, Session, reader

ASSETS = {'/':(HERE/'index.html','text/html; charset=utf-8'),
          '/report':(ROOT/'benchmarks/report.html','text/html; charset=utf-8'),
          '/app.js':(HERE/'app.js','application/javascript; charset=utf-8'),
          '/style.css':(HERE/'style.css','text/css; charset=utf-8'),
          '/nivra.png':(ROOT/'assets/nivra.png','image/png')}
class Desktop(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self):
        super().__init__(('127.0.0.1',0),Handler)
        self.host = '127.0.0.1:'+str(self.server_port)
        self.origin = 'http://'+self.host
        self.key = secrets.token_hex(32)
        self.lock = threading.Lock()
        self.job = None
        self.last = time.monotonic()
        self.timeout = .75
        self.quitting = False

    def stop_job(self):
        job = self.job
        if job: job.stop()

    def loop(self):
        try:
            while not self.quitting and time.monotonic()-self.last < (600 if self.job else 100):
                self.handle_request()
        finally:
            self.stop_job()
            self.server_close()

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',
            "default-src 'none'; sandbox allow-popups allow-popups-to-escape-sandbox; style-src 'unsafe-inline'; "
            "img-src data:; media-src data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
            if getattr(self,'path','')=='/report' else
            "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
            "img-src 'self' data:; media-src data: blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        super().end_headers()

    def do_GET(self):
        if self.headers.get('Host') != self.server.host or self.path not in ASSETS:
            return self.send_error(404)
        file,mime = ASSETS[self.path]
        content = file.read_bytes()
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        s = self.server
        if (self.headers.get('Host')!=s.host or self.headers.get('Origin')!=s.origin
              or not hmac.compare_digest(self.headers.get('X-Nivra','').encode(),s.key.encode())):
            return self.send_error(403)
        if self.path not in ('/ping','/quit','/stop','/run','/inventory','/install'): return self.send_error(404)
        s.last = time.monotonic()
        if self.path=='/inventory':
            raw=json.dumps(packs.inventory(ROOT)).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        if self.path not in ('/run','/install'):
            if self.path=='/quit': s.quitting=True
            if self.path!='/ping': s.stop_job()
            self.send_response(204)
            self.end_headers()
            return
        try: n = int(self.headers.get('Content-Length',0))
        except ValueError: n = 0
        if not (0 < n <= (4096 if self.path=='/install' else 130*1024**2)): return self.send_error(413)
        if not s.lock.acquire(False): return self.send_error(409)
        def emit(**obj):
            self.wfile.write((json.dumps(obj,ensure_ascii=False)+'\n').encode())
            self.wfile.flush()
        try:
            self.send_response(200)
            self.send_header('Content-Type','application/x-ndjson; charset=utf-8')
            self.end_headers()
            self.connection.settimeout(60)
            s.job = Session(emit)
            try:
                data=json.loads(self.rfile.read(n))
                if self.path=='/install':packs.install(s.job,data)
                else:s.job.run(data)
                emit(done=True)
            except Exception as e:
                reason = str(e)[:200] if isinstance(e,(reader.Problem,ValueError,RuntimeError)) else '处理失败，请检查附件、内存或简化问题'
                if isinstance(e,PermissionError):reason='没有写入权限，请完整解压至可写目录后重试'
                emit(error='已停止' if s.job.stopped else reason)
        except OSError: pass
        finally:
            s.stop_job()
            s.job = None
            s.last = time.monotonic()
            s.lock.release()

def show(url):
    if os.name=='nt':
        for name in ('ProgramFiles(x86)','ProgramFiles','LOCALAPPDATA'):
            if not os.environ.get(name): continue
            edge = Path(os.environ[name])/'Microsoft/Edge/Application/msedge.exe'
            if edge.is_file():
                try:
                    subprocess.Popen([str(edge),'--app='+url,'--no-first-run','--disable-background-networking',
                                      '--disable-extensions','--disable-sync','--disable-features=Translate'])
                    return
                except OSError: pass
    if not webbrowser.open(url): raise RuntimeError('浏览器无法启动')

if __name__=='__main__':
    service = Desktop()
    show(service.origin+'/#'+service.key)
    service.loop()
