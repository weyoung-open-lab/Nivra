import os,sys,signal,subprocess as sp,time,json,ctypes
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
assert sys.argv[1] in ('coder41','engine4')
payload=sys.stdin.buffer.read()
data=json.loads(payload)
os.nice(10 if data.get('mode')==2 or data.get('test') else 5)
heavy=data.get('deep') and sys.argv[1]=='coder41' or sys.argv[1]=='engine4' and not data.get('vector')
class Swap(ctypes.Structure):
 _fields_=[('total',ctypes.c_uint64),('avail',ctypes.c_uint64),('used',ctypes.c_uint64),('page',ctypes.c_uint32),('encrypted',ctypes.c_uint32)]
sysctl=ctypes.CDLL(None).sysctlbyname
def read(name,kind):
 value=kind();size=ctypes.c_size_t(ctypes.sizeof(value))
 if sysctl(name,ctypes.byref(value),ctypes.byref(size),None,0)!=0:raise OSError('无法读取内存状态')
 return value
def memory():
 return read(b'kern.memorystatus_vm_pressure_level',ctypes.c_int).value,read(b'vm.swapusage',Swap).used//1048576
def fail(msg):
 print(json.dumps({'error':msg}),flush=True)
 raise SystemExit(1)
# Deterministic tools use neither a language model nor an accelerator.
if sys.argv[1]=='coder41' and not data.get('attachments'):
 sys.path.insert(0,str(base))
 from localtools4 import dispatch
 t=time.monotonic()
 tool=dispatch(data)
 if tool:
  from coder41 import finish,send
  send(token=tool[0])
  finish(data,*tool,t)
  raise SystemExit(0)
del data
import fcntl
lock=open(base/'nivra.lock','a')
try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError:fail('已有 Nivra 任务在运行，请稍后再试')
level,start=memory()
if level>=4 or (level>=2 and heavy):fail('当前内存压力较高，请稍后再试或选 4B 省电模式')
os.environ.update(PYTORCH_MPS_LOW_WATERMARK_RATIO='0.5',PYTORCH_MPS_HIGH_WATERMARK_RATIO='0.88',OMP_NUM_THREADS='2',VECLIB_MAXIMUM_THREADS='2')
proc=sp.Popen([sys.executable,'-I','-c','import sys,runpy;sys.path.insert(0,".");runpy.run_module(sys.argv[1],run_name="__main__")',sys.argv[1]],stdin=sp.PIPE,start_new_session=True)
def stop(*unused):
 if proc.poll() is None:
  try:
   os.killpg(proc.pid,signal.SIGTERM)
   try:proc.wait(timeout=2)
   except sp.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait()
  except ProcessLookupError:pass
 if unused:sys.exit(1)
signal.signal(signal.SIGTERM,stop)
signal.signal(signal.SIGINT,stop)
try:
 proc.stdin.write(payload);proc.stdin.close();del payload
 count=0;last=0
 while proc.poll() is None:
  try:proc.wait(timeout=1);break
  except sp.TimeoutExpired:pass
  level,swap=memory()
  if os.environ.get('FLIGHT_TEST'):print(level,swap-start,file=sys.stderr,flush=True)
  count=count+1 if level>=2 else 0
  if level>=4 or (count>=12 and swap-start>960) or swap-start>1536:
   stop();fail('为减轻系统内存压力，已停止本次生成。请关闭不需要的应用，或选择省电 / 快速模式。')
  if os.getppid()==1:stop();sys.exit(1)
 sys.exit(proc.returncode)
finally:stop()
