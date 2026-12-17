"""Reconstruct only the pre-approved Nivra 1.0 packages. Never run payloads."""
import gzip, hashlib, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

REPO = 'weyoung-open-lab/Nivra'
TAG = 'model-v1.0.0'
OUTPUT = 485633719
DRAFT = 486386827
KEY = sys.argv[1]
SPECS = {
    'win': ('Nivra-1.0-Windows-x64-4B-Offline.zip', 'bcecd459d92ddb5d79f47ad950fdfc035f7c5b2368c9dd7c4b7d08798b55b8de'),
    'mac': ('Nivra-1.0-macOS-arm64-4B-9B-Offline.dmg', '72acf62102b54795a739fb122173e9662f1ac48dcb23280c72856177ecb8dbbc')
}
manifest = json.loads(Path(__file__).with_name('prepared-'+KEY+'.json').read_text())
def require(condition, label):
    if not condition:
        raise RuntimeError(label)
require((manifest['file'],manifest['sha'])==SPECS[KEY], 'Unexpected target')

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def matches(path, entry):
    return path.is_file() and path.stat().st_size==entry['size'] and sha(path)==entry['sha']

def public_download(item):
    path = Path(str(item['offset'])+'-'+item['sha'])
    uri = item['url']
    url = urlsplit(uri)
    require(url.scheme=='https' and url.hostname in ('huggingface.co','registry.ollama.ai','github.com'),'Origin')
    cmd = ['curl','--proto','=https','--proto-redir','=https','-fsSL','--max-filesize',str(item['size']),
           '--connect-timeout','25','--max-time','550','--retry','2','-o',str(path),uri]
    for retry in range(4):
        r = subprocess.run(cmd,env={'PATH':os.environ['PATH']})
        if r.returncode==0 and matches(path,item):
            return path
        print('Retrying public object',path,flush=True)
        time.sleep(5*(retry+1))
    raise RuntimeError(uri)

def listing(id_):
    for attempt in range(4):
        proc = subprocess.run(['gh','api',f'repos/{REPO}/releases/{id_}'],stdout=subprocess.PIPE)
        if not proc.returncode:
            meta = json.loads(proc.stdout)
            require(meta['id']==id_ and meta['draft']==(id_==DRAFT),'Unexpected release')
            if id_==OUTPUT:
                require(meta['tag_name']==TAG,'Incorrect model version')
            return {v['name']:v for v in meta['assets'] if v['state']=='uploaded'}
        time.sleep(5+attempt*3)
    raise RuntimeError('Failed to fetch metadata')

def server_match(entry, index):
    asset = index.get(entry['file'])
    if not asset:
        return False
    require(asset['digest']=='sha256:'+entry['sha'] and asset['size']==entry['size'],'Digest mismatch '+asset['name'])
    return True

def runtime():
    cache = Path(manifest['runtime'])
    for wait in range(60):
        found = listing(DRAFT)
        if all(server_match(chunk,found) for chunk in manifest['chunks']):
            break
        print('Waiting for the verified desktop runtime',len(found),flush=True)
        time.sleep(24)
    else:
        raise RuntimeError('Runtime incomplete')
    with cache.open('wb') as out:
        for part in manifest['chunks']:
            chunk = Path(part['file'])
            url = f"repos/{REPO}/releases/assets/{found[part['file']]['id']}"
            for retry in range(4):
                with chunk.open('wb') as target:
                    result = subprocess.run(['gh','api','-H','Accept: application/octet-stream',url],stdout=target)
                if result.returncode==0 and matches(chunk,part):
                    break
                time.sleep(5)
            else:
                raise RuntimeError(chunk)
            with chunk.open('rb') as src:shutil.copyfileobj(src,out,1024**2)
            chunk.unlink()
    require(sha(cache)==manifest['runtime_sha'],'Runtime checksum')
    print('Runtime checked',cache,flush=True)
    return cache

def assemble(cache, pending):
    parts = iter(manifest['parts'])
    total, full = 0,hashlib.sha256()
    info, dst = None,None
    def copy(src,length):
        nonlocal total,info,dst
        while length:
            if dst is None:
                info=next(parts)
                dst = Path(info['file']).open('xb')
            n=min(length,8<<20,info['size']-dst.tell())
            buf=src.read(n)
            require(len(buf)==n,'Short source')
            full.update(buf);dst.write(buf)
            total+=n;length-=n
            if dst.tell()==info['size']:
                dst.close();dst=None
                require(matches(Path(info['file']),info),info['file'])
                print('Verified part',info['file'],flush=True)
    with gzip.open(cache,'rb') as extra:
        for index,span in enumerate(manifest['spans']):
            copy(extra,span['offset']-total)
            path = pending[index].result()
            with path.open('rb') as source:
                copy(source,span['size'])
            path.unlink()
        copy(extra,manifest['size']-total)
        require(dst is None and not extra.read(1),'Unexpected remainder')
    require(full.hexdigest()==manifest['sha'],'Full SHA-256')
    print('Whole file verified',full.hexdigest(),flush=True)
    cache.unlink()

def publish():
    for part in manifest['parts']:
        name=part['file']
        for attempt in range(4):
            if server_match(part,listing(OUTPUT)):
                print('Published and verified',name,flush=True)
                break
            subprocess.run(['gh','release','upload',TAG,name,'--repo',REPO])
            time.sleep(2+attempt*5)
        require(server_match(part,listing(OUTPUT)),name+' missing')

with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    public = listing(OUTPUT)
    if all(server_match(p,public) for p in manifest['parts']):
        print('All parts present')
    else:
        print('Disk available',shutil.disk_usage('.').free,flush=True)
        with ThreadPoolExecutor(5) as pool:
            pending = [pool.submit(public_download,v) for v in manifest['spans']]
            cache = runtime()
            assemble(cache,pending)
        publish()
