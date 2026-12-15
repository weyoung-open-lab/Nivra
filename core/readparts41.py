"""Offline, read-only attachment parsing for Nivra. Never follow document links."""
import sys,os,io,zipfile,base64,json,re,stat,subprocess as sp,struct,datetime,posixpath,collections
from pathlib import Path
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE/'readlib41'))
IMAGES={'.png','.jpg','.jpeg','.heic','.heif','.tiff','.tif','.webp'}
DOCS={'.pdf','.doc','.docx','.ppt','.pptx','.xlsx','.xls','.rtf'}
MB=1024**2
class Problem(ValueError):pass
def require(flag,reason):
 if not flag:raise Problem(reason)
def load(item):
 if 'inline' in item:
  name=Path(item['name']).name
  data=base64.b64decode(item['inline'],validate=True)
  require(Path(name).suffix.lower() in IMAGES and 0<len(data)<=32*MB,'粘贴的图片过大或无效')
  return name,data
 p=Path(item['path'])
 require(p.is_absolute(),'请选择本机文件')
 maximum=32*MB if p.suffix.lower() in IMAGES|DOCS else 2*MB
 fd=os.open(str(p),os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb') as f:
  s=os.fstat(f.fileno())
  require(stat.S_ISREG(s.st_mode) and 0<s.st_size<=maximum,'文件为空、不是普通文件或超过大小限制')
  data=f.read(maximum+1)
  require(len(data)<=maximum,'文件过大')
 return p.name,data
def native(what,data,option=''):
 r=sp.run([str(BASE/'reader41'),what,str(option)],input=data,stdout=sp.PIPE,stderr=sp.DEVNULL,timeout=240 if what=='pdf' else 45)
 rows=[json.loads(line) for line in r.stdout.splitlines() if line.strip()]
 for row in rows:
  if row.get('error'):raise Problem(row['error'])
 require(r.returncode==0,'系统读取组件未能完成这次处理')
 return rows
def selected_pages(prompt):
 # Only explicit page requests narrow a PDF, never ranges guessed from dates.
 pages=set()
 for a,b in re.findall(r'(?:第\s*|页码[ ：:]*)(\d{1,3})(?:\s*(?:-|–|—|至|到|~|～)\s*(?:第\s*)?(\d{1,3}))?\s*页',prompt):
  first,last=int(a),int(b or a)
  if first and first<=last:pages.update(range(first,last+1))
 return pages
def tag(e):return e.tag.rsplit('}',1)[-1]
def safe_zip(data):
 require(not data.startswith(b'\xd0\xcf\x11\xe0'),'文件可能加密，请解锁并另存副本')
 archive=zipfile.ZipFile(io.BytesIO(data))
 members=archive.infolist()
 require(len(members)<7000 and sum(x.file_size for x in members)<=150*MB,'文档展开后过大，请拆分')
 require(not any(x.flag_bits&1 for x in members),'文档已加密，请先解锁')
 require(not any(x.file_size>32*MB for x in members if x.filename.endswith('.xml')),'单个表格或文档内容太长，请拆分')
 return archive
def xml(z,name):
 from defusedxml.ElementTree import fromstring
 require(z.getinfo(name).file_size<=18*MB,'文档 XML 过大，请分段后读取')
 return fromstring(z.read(name),forbid_dtd=True)
def paragraphs(root):
 lines=[]
 for p in root.iter():
  if tag(p)!='p':continue
  parts=[]
  for e in p.iter():
   name=tag(e)
   if name=='t' and e.text:parts.append(e.text)
   elif name in ('br','cr'):parts.append('\n')
   elif name=='tab':parts.append('\t')
  s=''.join(parts).strip()
  if s:lines.append(s)
 return lines
def docx(z):
 root=xml(z,'word/document.xml')
 body=next(x for x in root if tag(x)=='body')
 lines=[];n=0
 for x in body:
  if tag(x)=='tbl':
   n+=1;lines.append('[表格 %d]'%n)
   for row in x:
    if tag(row)=='tr':
     lines.append(' | '.join(' / '.join(paragraphs(c)) for c in row if tag(c)=='tc'))
  else:lines.extend(paragraphs(x))
 for name in sorted(z.namelist()):
  if re.fullmatch(r'word/(?:header\d+|footer\d+|footnotes|endnotes)\.xml',name):
   extra=paragraphs(xml(z,name))
   if extra:lines+=['[页眉、页脚或注释]']+extra
 return [('正文','\n'.join(lines))]
def pptx(z):
 files=[]
 listed=set(z.namelist())
 if 'ppt/presentation.xml' in listed and 'ppt/_rels/presentation.xml.rels' in listed:
  refs={}
  for rel in xml(z,'ppt/_rels/presentation.xml.rels'):
   a=rel.attrib
   if a.get('TargetMode')!='External' and a.get('Type','').endswith('/slide'):
    refs[a['Id']]=posixpath.normpath(posixpath.join('ppt',a['Target'])).lstrip('/')
  for slide in xml(z,'ppt/presentation.xml').iter():
   if tag(slide)=='sldId':
    for k,v in slide.attrib.items():
     if k.endswith('}id') and v in refs:files.append(refs[v])
 if not files:files=sorted((x for x in listed if re.fullmatch('ppt/slides/slide[0-9]+.xml',x)),key=lambda x:int(re.search(r'\d+',x)[0]))
 require(len(files)<=800,'幻灯片超过 800 张，请拆分后读取')
 rows=[]
 for i,f in enumerate(files,1):
  require(f.startswith('ppt/slides/'),'幻灯片索引无效')
  rows.append((f'幻灯片 {i}','\n'.join(paragraphs(xml(z,f)))))
 return rows
def legacy_ppt(data):
 import olefile
 with olefile.OleFileIO(io.BytesIO(data)) as ole:
  require(ole.exists('PowerPoint Document') and ole.exists('Current User'),'请将旧演示文稿另存为 PPTX')
  b=ole.openstream('PowerPoint Document').read()
  user=ole.openstream('Current User').read()
 def record(offset):
  opt,t,size=struct.unpack_from('<HHI',b,offset)
  end=offset+8+size
  require(end<=len(b),'PPT 记录不完整')
  return opt,t,offset+8,end
 def items(lo,hi):
  while lo+8<=hi:
   opt,t,start,end=record(lo)
   require(end<=hi,'PPT 结构损坏')
   yield opt,t,start,end
   lo=end
 def u(i):return struct.unpack_from('<I',b,i)[0]
 def text(t,a,e):
  return b[a:e].decode('utf-16le' if t==4000 else 'latin1',errors='replace').replace('\r','\n').strip(' \n\0')
 def inside(lo,hi,depth=0):
  if depth>20:return
  for opt,t,a,e in items(lo,hi):
   if t in (4000,4008):yield text(t,a,e)
   elif opt&15==15:yield from inside(a,e,depth+1)
 # Follow current persist references, excluding superseded edits and master templates.
 edit=struct.unpack_from('<I',user,16)[0];seen=set();pointers={};docid=None
 while edit and edit not in seen and len(seen)<1500:
  seen.add(edit)
  _,t,a,e=record(edit);require(t==4085,'旧版 PPT 无法解析，请转成 PPTX')
  if docid==None:docid=u(a+16)
  _,k,j,end=record(u(a+12));require(k in (6001,6002),'旧版 PPT 索引不完整')
  while j+4<=end:
   bits=u(j);j+=4;count=bits>>20;first=bits&0xfffff
   require(j+4*count<=end,'PPT 索引损坏')
   for n in range(count):pointers.setdefault(first+n,u(j+4*n))
   j+=4*count
  edit=u(a+8)
 _,_,a,e=record(pointers[docid])
 rows=[]
 for opt,t,c,d in items(a,e):
  if t!=4080 or opt>>4!=0:continue
  for v,k,x,y in items(c,d):
   if k==1011:
    rows.append([])
    slide=pointers.get(u(x))
    if slide is not None:
     _,kind,f,g=record(slide)
     if kind==1006:rows[-1].extend(inside(f,g))
   elif k in (4000,4008) and rows:rows[-1].append(text(k,x,y))
 return [(f'幻灯片 {i}','\n'.join(dict.fromkeys(r))) for i,r in enumerate(rows,1)]
def cellval(v):
 if isinstance(v,datetime.datetime) and v.time()==datetime.time():return str(v.date())
 if isinstance(v,float) and v.is_integer():return str(int(v))
 return str(v).replace('\n',' ').strip()
def tables(data,ext):
 from openpyxl.utils import get_column_letter
 sheets=[];total=0
 def collect(title,rows):
  nonlocal total
  parts=[];count=0;header=''
  for i,values in rows:
   require(i<=200000,'工作表超过 20 万行，请按范围导出')
   text='  '.join(get_column_letter(c)+':'+cellval(v) for c,v in values if v is not None and v!='')
   if not text:continue
   line=f'第{i}行  {text}'
   total+=len(line);require(total<=2400000,'表格文字过多，请按工作表拆分')
   if parts and count+len(line)>1200:
    sheets.append((f'工作表「{title}」','\n'.join(parts)));parts=[header] if header else [];count=len(header)
   if not header:header=line[:350]
   parts.append(line);count+=len(line)
  if parts:sheets.append((f'工作表「{title}」','\n'.join(parts)))
 if ext=='.xlsx':
  import openpyxl
  with safe_zip(data):pass
  wb=openpyxl.load_workbook(io.BytesIO(data),read_only=True,data_only=False,keep_links=False)
  try:
   for ws in wb.worksheets:
    ws.reset_dimensions()
    def rows():
     for row in ws.iter_rows():
      current=[(cell.column,cell.value) for cell in row if getattr(cell,'value',None) is not None]
      if current:yield next(cell.row for cell in row if getattr(cell,'row',None)),current
    collect(ws.title,rows())
  finally:wb.close()
 else:
  import xlrd
  wb=xlrd.open_workbook(file_contents=data,on_demand=True,ragged_rows=True)
  try:
   for i in range(wb.nsheets):
    ws=wb.sheet_by_index(i)
    def rows():
     for r in range(ws.nrows):
      cells=[]
      for col,x in enumerate(ws.row(r),1):
       v=x.value
       if x.ctype==xlrd.XL_CELL_DATE:v=xlrd.xldate.xldate_as_datetime(v,wb.datemode)
       elif x.ctype==xlrd.XL_CELL_BOOLEAN:v=bool(v)
       cells.append((col,v))
      yield r+1,cells
    collect(ws.name,rows());wb.unload_sheet(i)
  finally:wb.release_resources()
 return sheets
def convert(name,data,prompt,num_images,native=native):
 ext=Path(name).suffix.lower()
 pic=None;notes=[];rows=[]
 if ext in IMAGES:
  row=native('image',data,{1:1152,2:960,3:832,4:768}.get(num_images,960))[0]
  pic=row['base64']
  rows=[('图片文字识别',row['text'] or '无清晰文字，请直接观察图片。')]
  notes.append(f"{row['width']} × {row['height']} 像素")
 elif ext=='.pdf':
  pages=selected_pages(prompt)
  result=native('pdf',data,','.join(map(str,sorted(pages))))
  require(result,'指定页码超出 PDF 范围')
  n=result[0]['pages'];ocr=sum(row['scanned'] for row in result)
  if pages:require(max(pages)<=n,f'指定的页码超过 PDF 总页数 {n}')
  notes.append(f'{len(result)}/{n} 页'+(f' · {ocr} 页 OCR' if ocr else ''))
  rows=[('PDF 第 %d 页'%r['page']+(' · OCR' if r['scanned'] else ''),r['text']) for r in result]
 elif ext in ('.docx','.pptx'):
  with safe_zip(data) as z:rows=docx(z) if ext=='.docx' else pptx(z)
 elif ext=='.ppt':rows=legacy_ppt(data)
 elif ext in ('.xlsx','.xls'):
  rows=tables(data,ext)
  notes.append('读取公式文本，未重算' if ext=='.xlsx' else '使用已保存的数值')
 elif ext in ('.doc','.rtf'):
  if ext=='.doc':require(data.startswith((b'\xd0\xcf\x11\xe0',b'{\\rtf')),'不是受支持的旧版 Word 文档，请另存为 DOCX')
  fmt='rtf' if data.startswith(b'{\\rtf') else 'doc'
  p=sp.run(['/usr/bin/textutil','-convert','txt','-encoding','UTF-8','-format',fmt,'-stdin','-stdout'],input=data,capture_output=True,timeout=35)
  require(p.returncode==0,'Word 文档加密或损坏，请解锁后另存为 DOCX')
  rows=[('正文',p.stdout.decode('utf-8-sig'))]
 else:
  try:s=data.decode('utf-16' if data.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig')
  except UnicodeError:raise Problem('请使用支持的附件格式，文本请另存为 UTF-8')
  require('\x00' not in s,'无法将二进制文件当作文本读取')
  rows=[('文本',s)]
 if ext in ('.pptx','.ppt'):notes.append(f'{len(rows)} 张幻灯片')
 if ext in ('.pptx','.ppt','.pdf') and any(not s.strip() for h,s in rows):notes.append('部分页面未提取到文字')
 require(any(s.strip() for _,s in rows),'没有可读取的文字。纯图片幻灯片可导出为 PDF 识字或直接附图')
 return rows,pic,notes
def pieces(rows):
 for title,text in rows:
  if not text.strip():continue
  while len(text)>1350:
   end=text.rfind('\n',500,1350)
   if end<0:end=1250
   yield title,text[:end]
   text=text[end+1:] if text[end]=='\n' else text[end:]
  if text:yield title,text
def terms(s):
 s=s.lower()
 words=re.findall(r'[a-z0-9][a-z0-9._-]{1,60}|[\u3400-\u9fff]{2,}',s)
 result=[]
 for w in words:
  if w[0].isascii():result.append(w)
  else:
   for k in (2,3,4):
    result.extend(w[i:i+k] for i in range(len(w)-k+1))
 return list(dict.fromkeys(result))[:90]
def fit(rows,limit,query):
 blocks=list(pieces(rows))
 whole='\n'.join('['+h+']\n'+s for h,s in rows if s.strip())
 if len(whole)<=limit:return whole,False
 keys=terms(query);stats=collections.Counter()
 # Use specific terms and the document location, then spread unused slots across the file.
 hits=[]
 for h,s in blocks:
  target=(h+' '+s).lower()
  hit=[k for k in keys if k in target]
  stats.update(hit);hits.append(hit)
 score=[sum(len(k)**1.5/(stats[k]**.6) for k in ks) for ks in hits]
 ranked=sorted(range(len(blocks)),key=lambda i:(-score[i],i))
 chosen={};left=limit;slots=max(1,limit//900)
 spread=[round((len(blocks)-1)*i/max(1,slots-1)) for i in range(slots)]
 indices=[i for i in ranked if score[i]>0 and score[i]>=0.55*score[ranked[0]]][:max(1,slots//2)]+spread+ranked
 for i in indices:
  if i in chosen:continue
  h,s=blocks[i];label=f'[{h} · 片段 {i+1}]\n'
  if left<len(label)+45:break
  if len(s)+len(label)+1>left:
   where=max((s.lower().find(k) for k in hits[i]),default=0)
   span=left-len(label)-6;start=max(0,min(where-span//3,len(s)-span))
   s='…'+s[start:start+span]+'…'
  chosen[i]=label+s;left-=len(chosen[i])+1
 return '\n'.join(chosen[i] for i in sorted(chosen)),True
def prepare(d,send,load=load,native=native):
 items=d.get('attachments',[])
 require(0<len(items)<=8,'一次最多 8 个附件')
 def label(item):return Path(item.get('path') or item.get('name','')).name
 nimages=sum(Path(label(x)).suffix.lower() in IMAGES for x in items)
 require(nimages<=4,'每次最多 4 张图片')
 prompt=d.get('prompt','')
 docs=[];images=[];summary=[];total=0
 for i,item in enumerate(items,1):
  name=label(item)
  send(status=f'本机读取 {i}/{len(items)} · '+name[:64])
  try:
   name,data=load(item);total+=len(data)
   require(total<=96*MB,'附件合计超过 96 MB，请分批添加')
   rows,pic,notes=convert(name,data,prompt,nimages,native)
   del data
   if pic:images.append(pic)
   title=('图 %d · '%len(images) if pic else '')+name.replace('\n',' ')[:132]
   docs.append((title,rows,notes))
   require(sum(len(x) for _,lst,_ in docs for _,x in lst)<=8500000,'附件合计内容过长，请分批添加')
  except Problem as ex:raise Problem(f'{name[:64]} · {ex}') from None
  except sp.TimeoutExpired:raise Problem(f'{name[:64]} · 本机提取超时，请拆分文件或指定 PDF 页码') from None
  except OSError:raise Problem(f'{name[:64]} · 无法读取，请确认文件已下载到本机、可访问且未移动') from None
  except Exception:raise Problem(f'{name[:64]} · 文件损坏、加密或格式不匹配，请解锁或另存后重试') from None
 deep=d.get('deep') and not images
 budget=(13600 if deep else 6900-480*len(images))-len(prompt)-min(1200,len(d.get('preferences','')))-sum(len(t)+38 for t,_,_ in docs)
 if d.get('preview'):budget=58000
 require(budget>=max(400,200*len(docs)),'请缩短问题或减少附件后再试')
 sizes=[sum(len(x)+len(h)+5 for h,x in rows) for _,rows,_ in docs]
 quotas=[0]*len(docs)
 for j,i in enumerate(sorted(range(len(sizes)),key=lambda x:sizes[x])):
  quotas[i]=min(budget//(len(sizes)-j),sizes[i]);budget-=quotas[i]
 contexts=[];partial=False
 for (title,rows,notes),limit in zip(docs,quotas):
  text,cut=fit(rows,limit,prompt)
  if cut:notes.append('按问题选取片段');partial=True
  if not d.get('preview') and len(rows)==1 and ('OCR' in rows[0][0] or 'PDF' in rows[0][0] or '文字识别' in rows[0][0] or rows[0][0]=='文本'):
   lines=rows[0][1].splitlines()
   anchor=re.search(r'最后一行|末行|第一行|首行|第\s*(\d{1,5})\s*行',prompt)
   if anchor and lines and not re.search('到第|至第|行到|行至|对比|比较',prompt):
    n=int(anchor[1]) if anchor[1] else len(lines) if anchor[0] in ('最后一行','末行') else 1
    if 0<n<=len(lines) and len(lines[n-1])<min(1800,limit):
     text='['+rows[0][0]+f'，指定的第 {n} 行，共 {len(lines)} 行]\n'+lines[n-1]
     notes.append(f'已定位第 {n} 行')
  contexts.append('--- '+title+' ---\n'+text)
  if notes:summary.append(' · '.join(notes))
 note='；'.join(dict.fromkeys(summary))
 if d.get('preview'):
  send(preview='\n\n'.join(contexts),detail=note or '已读取本机文字');return
 if images:d['deep']=False;d['pictures']=images
 d['files']='\n\n'.join(contexts)
 d['readNote']=('长附件已摘选 · ' if partial else '')+note
 d['excerpt']=partial
 d.pop('attachments',None)
