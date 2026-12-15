'use strict';
const $=q=>document.querySelector(q);
const el=(tag,text='',cls='')=>{let e=document.createElement(tag);e.className=cls;e.textContent=text;return e};
const key=location.hash.slice(1)||sessionStorage.getItem('nivra');
if(key)sessionStorage.setItem('nivra',key);
history.replaceState(null,'','/');
const post=(path,body)=>fetch('/'+path,{method:'POST',headers:{'X-Nivra':key},body});
const statusText=t=>$('#status').textContent=t;
const input=$('textarea'), messages=$('#messages'), scroll=$('#scroll');
const modes={
 chat:['今天想做点什么？','输入问题，或拖入图片和文件…',['帮我写代码','提炼文件要点','本地工具'],['用 Python 写一个文件去重工具，只预览重复项。','请列出附件里的要点、依据和待办事项。','/calc (128+72)*0.85']],
 image:['画一幅怎样的插画？','描绘主体、颜色与背景…',['雪山日出','海边灯塔','林间小屋'],['清晨的蓝色雪山，金色太阳，湖面倒影','海岛上一座红白相间的灯塔，蓝天白云','深绿色的松林中间有一座红顶小屋，明亮的黄窗户']],
 video:['让画面动起来','描述场景和移动的主体…',['帆船航行','热气球升空','月夜流云'],['一艘红帆船在碧蓝海面上航行，远处有山，白云缓缓飘动','色彩鲜艳的热气球漂浮在草原上空','金色月亮照着蓝色山谷，白云在空中缓缓移动']]
};
let busy=false, files=[], current, sessions=[];
function button(text,action){
 const b=el('button',text);b.type='button';b.onclick=action;return b;
}
function recent(){
 $('#recent').replaceChildren();
 for(const t of sessions){
  const b=button(t.turns[0].text.slice(0,40),()=>openThread(t));
  b.classList.toggle('active',t===current);$('#recent').append(b);
 }
}
function openThread(t={mode:'chat',turns:[]}){
 if(busy)return;
 current=t;
 const mode=t.mode,conf=modes[mode];
 document.querySelectorAll('nav button').forEach(b=>{
  b.classList.toggle('active',b.dataset.mode===mode);
  if(b.dataset.mode===mode)$('#title').textContent=b.textContent;
 });
 $('main').classList.toggle('empty',!t.turns.length);
 $('h1').textContent=conf[0];input.placeholder=conf[1];input.value='';
 $('#attach').hidden=mode!=='chat';$('#seconds').hidden=mode!=='video';
 $('#render').value=defaultRender;
 refreshControls();
 $('#hints').replaceChildren(...conf[2].map((v,i)=>button(v,()=>{input.value=conf[3][i];input.focus()})));
 files=[];updateFiles();messages.replaceChildren();t.turns.forEach(render);recent();
 statusText('');input.focus();bottom();
}
function bottom(){scroll.scrollTop=scroll.scrollHeight}
function updateFiles(){
 $('#files').replaceChildren(...files.map((f,i)=>button('×  '+f.name,()=>{if(!busy){files.splice(i,1);updateFiles()}})));
}
function add(list){
 if(busy||current.mode!=='chat'||$('#center').open)return;
 const all=files.concat(Array.from(list));
 if(all.length>8||all.some(f=>!f.size||f.size>32*1024**2)||all.reduce((a,f)=>a+f.size,0)>96*1024**2)
  return statusText('最多 8 个非空附件，单个 32 MB，合计 96 MB');
 files=all;updateFiles();statusText('');
}
const read=f=>new Promise((resolve,reject)=>{
 const r=new FileReader();r.onload=()=>resolve({name:f.name,data:r.result.split(',')[1]});
 r.onerror=()=>reject(Error('读取失败，请重新选择文件'));r.readAsDataURL(f);
});
function copy(text){
 return button('复制',async()=>{try{await navigator.clipboard.writeText(text);statusText('已复制')}catch{statusText('请手动选择文字复制')}});
}
function render(turn){
 const a=el('article','',turn.role==='user'?'user':'answer');
 if(turn.role==='user'){
  a.textContent=turn.text;
  if(turn.names)a.append(el('div',turn.names,'meta'));
 }else{
  const parts=turn.text.split('```');
  parts.forEach((s,i)=>{
   if(i%2===0){a.append(document.createTextNode(s));return}
   const code=s.replace(/^[a-zA-Z0-9_+#.-]*\r?\n/,'');a.append(el('pre',code),copy(code));
  });
  if(turn.media){
   const movie=turn.kind==='video',node=el(movie?'video':'img');
   if(movie){node.controls=true;node.loop=true}
   node.src=turn.media;
   const link=el('a',movie?'保存视频':'保存图片');
   link.href=turn.media;link.download='Nivra-'+Date.now()+('.'+turn.format);a.append(node,link);
  }
  if(turn.note)a.append(el('div',turn.note,'meta'));
  if(turn.text){
   const link=el('a','保存回答');link.download='Nivra.md';
   link.href='data:text/markdown;charset=utf-8,'+encodeURIComponent(turn.text);
   a.append(el('div'),copy(turn.text),link);
  }
 }
 messages.append(a);
}
function setBusy(on){
 document.querySelectorAll('#manage, form select, form input').forEach(e=>e.disabled=on);
 busy=on;input.disabled=on;$('#attach').disabled=on;$('#seconds').disabled=on;
 $('#send').textContent=on?'■':'↑';$('#send').title=on?'停止':'发送';$('#send').ariaLabel=$('#send').title;
}
$('form').onsubmit=async ev=>{
 ev.preventDefault();
 if(busy){await post('stop').catch(()=>{});return}
 const prompt=input.value.trim()||(files.length?'请分析附件并概括要点。':'');
 if(!prompt)return input.focus();
 if(!$('#model').value&&(!/^\/(calc|json|check)\b/.test(prompt)||files.length||current.mode!=='chat'))return center();
 if(current.mode!=='chat'&&$('#render').value==='diffusion'&&(!info?.engines.length||!installed(current.mode==='video'?'video':'photo'))){
  await center();$('#extra').value=current.mode==='video'?'video':'photo';updateCenter();return;
 }
 setBusy(true);statusText('正在准备…');
 const t=current,answer={role:'assistant',text:''},history=t.turns.filter(x=>x.text&&!x.error).slice(-10).map(x=>({role:x.role,content:x.text}));
 const question={role:'user',text:prompt,names:files.map(x=>x.name).join(' · ')};
 if(!t.turns.length)sessions.unshift(t);
 t.turns.push(question);render(question);recent();$('main').classList.remove('empty');
 const live=el('article','','answer');messages.append(live);bottom();
 let done=false;
 try{
  const attachments=await Promise.all(files.map(read));
  const resp=await post('run',JSON.stringify({prompt,mode:t.mode,history,attachments,model:$('#model').value||'2B',
   reason:$('#reason').checked,render:$('#render').value,device:$('#engine').value||'cpu',
   seed:$('#seed').value,ratio:Number($('#ratio').value),quality:$('#quality').value==='high',seconds:Number($('#seconds').value)}));
  if(!resp.ok)throw Error(resp.status===409?'已有任务在运行':'请退出后重新打开 Nivra');
  input.value='';files=[];updateFiles();
  const stream=resp.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer='';
  while(true){
   const part=await stream.read();if(part.done)break;
   buffer+=part.value;
   let end;
   while((end=buffer.indexOf('\n'))>=0){
    const row=JSON.parse(buffer.slice(0,end));buffer=buffer.slice(end+1);
    if(row.error)throw Error(row.error);
    if(row.status)statusText(row.status);
    if(row.token){
     answer.text=(row.reset?'':answer.text)+row.token;
     const follow=scroll.scrollHeight-scroll.scrollTop-scroll.clientHeight<110;
     live.textContent=answer.text;if(follow)bottom();
    }
    if(row.check)answer.note=row.check;
    if(row.media){
     answer.kind=row.kind;answer.format=row.format||(row.kind==='video'?'webm':'png');
     answer.media='data:'+(row.kind==='video'?'video/'+answer.format:'image/png')+';base64,'+row.media;
    }
    if(row.done)done=true;
   }
  }
  if(!done)throw Error('本机任务中断，请重试');
 }catch(e){answer.note=e.message;answer.error=true;question.error=true;input.value=prompt}
 finally{
  live.remove();t.turns.push(answer);render(answer);bottom();setBusy(false);statusText('');input.focus();
 }
};
$('#new').onclick=()=>openThread();
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>openThread({mode:b.dataset.mode,turns:[]}));
$('#attach').onclick=()=>$('#input').click();
$('#input').onchange=e=>{add(e.target.files);e.target.value=''};
document.ondragover=e=>e.preventDefault();
document.ondrop=e=>{e.preventDefault();add(e.dataTransfer.files)};
document.onpaste=e=>{if(e.clipboardData.files.length){e.preventDefault();add(e.clipboardData.files)}};
input.onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();$('form').requestSubmit()}};
$('#menu').onclick=()=>document.body.classList.toggle('fold');
$('#about').onclick=()=>$('dialog').showModal();$('#close').onclick=()=>$('dialog').close();
$('#quit').onclick=async()=>{
 if(!confirm('退出后会清除本次会话，确认已保存需要的内容吗？'))return;
 await post('quit').catch(()=>{});sessionStorage.removeItem('nivra');
 document.body.replaceChildren(el('main','Nivra 已退出，可以关闭此窗口。'));window.close();
};
let info=null,installing=false,defaultRender='vector',selectedDevice='cpu';
const installed=k=>info?.installed.includes(k);
const chosen=()=>document.querySelector('input[name=plan]:checked').value;
const gb=n=>(n/1e9).toFixed(2)+' GB';
const modelList=()=>['2B','4B','9B'].filter(installed);
function refreshControls(){
 if(!current)return;
 const m=current.mode,chat=m==='chat',video=m==='video',large=$('#model').value==='9B';
 $('#reasonBox').hidden=!chat||!large;
 input.maxLength=large?14000:8000;
 $('#render').hidden=chat;
 const photo=!chat&&$('#render').value==='diffusion';
 $('#fine').hidden=!photo;
 $('#format').textContent=video?'MP4 · 8 fps':'PNG';
 const base=modes[m];
 $('h1').textContent=photo?(video?'想拍一段怎样的短片？':'想生成怎样的照片？'):base[0];
 input.placeholder=photo?'描述主体、光线、环境和镜头…':base[1];
 $('#engine').value=selectedDevice;
}
function chooseModel(model){
 const list=modelList();
 $('#model').replaceChildren(...list.map(m=>new Option('Qwen3.5 · '+m,m)));
 if(!list.length)$('#model').append(new Option('选择模型',''));
 if(list.includes(model))$('#model').value=model;
 $('#engine').replaceChildren(...info.engines.map(k=>new Option(k==='cuda'?'NVIDIA':'CPU',k)));
 if(!info.engines.includes(selectedDevice))selectedDevice=info.engines[0]||'cpu';
 $('#render').value=defaultRender;
 refreshControls();
}
function updateCenter(){
 if(!info)return;
 const k=chosen(),extra=$('#extra').value,device=$('#acceleration').value;
 const studio=extra!=='none',video=extra==='video',cuda=device==='cuda',newEngine=studio&&!info.engines.includes(device);
 const g=info.gpu;
 $('#acceleration').disabled=!studio;
 const local=info.local.includes(k)&&!installed(k)&&!studio;
 let bytes=installed(k)?0:info.sizes[k];
 if(studio&&!installed('photo'))bytes+=info.sizes.photo;
 if(video&&!installed('video'))bytes+=info.sizes.video;
 if(newEngine)bytes+=info.sizes.deps+info.sizes[device];
 const needs=bytes+(newEngine?(cuda?7:1.5)*1024**3:0)+268435456;
 const warnings=[];
 if(info.ram&&info.ram<({'9B':22,'4B':11,'2B':6}[k])*1024**3)warnings.push('这档模型可能占用过多内存，建议选 '+info.suggested+'。');
 if(studio){
  if(cuda&&g.mb<(video?7800:5700))warnings.push('建议至少 '+(video?'8':'6')+' GB NVIDIA 显存。未识别到兼容显卡时请选择 CPU。');
  if(!cuda)warnings.push(video?'测试机使用 CPU 生成 5 秒视频约需 22 分钟，实际用时因设备而异。':'测试机使用 CPU 生成一张标准图片约需 4 分半，实际用时因设备而异。');
  warnings.push('DreamShaper 8'+(video?' 和 AnimateDiff Lightning':'')+' 适用 CreativeML Open RAIL-M 限制。');
 }
 const enough=info.disk>=needs||!bytes;
 if(!enough)warnings.push('空间不足，请选择更小的方案或换到空间充足的磁盘。');
 $('#advice').textContent=warnings.join('\n');
 $('#agree').hidden=!bytes||local;
 $('#where').textContent=local?'已找到完整分卷。导入将校验本机文件，无需网络。':
  info.local.includes(k)&&!installed(k)&&studio?'请先选“矢量创作”离线导入模型，再单独下载写实组件。':'资源保存在解压目录。安装时从上游下载，问答与附件只在本机处理。';
 $('#install').dataset.local=local?'1':'0';
 $('#quantity').textContent=local?'本地导入 '+gb(bytes):bytes?'预计下载 '+gb(bytes):'已安装 · 可直接使用';
 $('#space').textContent=bytes?'建议至少预留 '+gb(needs):'可随时在输入框下方切换模型';
 $('#install').textContent=local?'离线导入':bytes?'下载并安装':'使用所选方案';
 $('#install').disabled=installing||!enough||Boolean(!local&&bytes&&!$('#consent').checked);
 $('#install').dataset.online=bytes?'1':'0';
}
function configure(){
 const g=info.gpu,ram=info.ram?Math.round(info.ram/1024**3)+' GB 内存':'未读取到内存';
 $('#spec').textContent=ram+'　·　'+(g.name?g.name+' '+(g.mb/1024).toFixed(1)+' GB 显存':'未识别到 NVIDIA 独显')+
  '　·　可用磁盘 '+gb(info.disk)+'\n'+(info.ram?'按内存建议 '+info.suggested+'。':'请按本机配置选择。')+' 可随时加装其他模型。';
 for(const k of ['2B','4B','9B'])$('#size'+k).textContent=installed(k)?'✓ 已安装':info.local.includes(k)?'分卷已就绪':gb(info.sizes[k]);
 const edition=info.edition;
 const target=$('#model').value||({'2B-Offline':'2B','4B':'4B','9B':'9B'}[edition])||(info.suggested==='9B'?'9B':'4B');
 document.querySelector('input[name=plan][value="'+target+'"]').checked=true;
 $('#extra').value=installed('video')?'video':installed('photo')?'photo':edition==='Studio'?'video':'none';
 $('#acceleration').value=info.engines.includes(selectedDevice)?selectedDevice:g.mb>=7800?'cuda':'cpu';
 $('#consent').checked=false;
 $('#feedback').textContent='';
 updateCenter();
}
async function inventory(){
 const resp=await post('inventory');
 if(!resp.ok)throw Error('无法读取模型目录，请重新启动客户端');
 info=await resp.json();
}
async function center(){
 if(installing||busy)return;
 try{
  await inventory();
  configure();$('#center').showModal();
 }catch(e){statusText(e.message)}
}
async function readInstall(response){
 if(!response.ok)throw Error(response.status===409?'已有安装或生成任务在运行':'安装请求失败');
 let buffer='',done=false;
 const stream=response.body.pipeThrough(new TextDecoderStream()).getReader();
 while(true){
  const piece=await stream.read();if(piece.done)break;
  buffer+=piece.value;
  let end;
  while((end=buffer.indexOf('\n'))>=0){
   const item=JSON.parse(buffer.slice(0,end));buffer=buffer.slice(end+1);
   if(item.error)throw Error(item.error);
   if(item.status)$('#feedback').textContent=item.status;
   if(item.progress!=null)$('#download').value=item.progress;
   if(item.done)done=true;
  }
 }
 if(!done)throw Error('安装已中断，可重试续传');
}
$('#choices').onchange=e=>{
 if(e.target.id!=='consent')$('#consent').checked=false;
 updateCenter();
};
$('#center').oncancel=e=>{if(installing)e.preventDefault()};
$('#leave').onclick=()=>$('#center').close();
$('#manage').onclick=center;
$('#cancel').onclick=async()=>{$('#feedback').textContent='正在停止…';await post('stop').catch(()=>{})};
$('#install').onclick=async()=>{
 if(installing||$('#install').disabled)return;
 const options={local:$('#install').dataset.local==='1',model:chosen(),media:$('#extra').value,device:$('#acceleration').value,consent:$('#consent').checked};
 installing=true;$('#choices').disabled=true;$('#leave').disabled=true;$('#install').disabled=true;
 try{
  if($('#install').dataset.online==='1'){
   $('#download').value=0;$('#download').hidden=false;$('#cancel').hidden=false;
   $('#feedback').textContent=options.local?'正在准备导入…':'开始准备下载…';
   await readInstall(await post('install',JSON.stringify(options)));
   await inventory();
  }
  selectedDevice=options.device;
  defaultRender=options.media==='none'?'vector':'diffusion';
  chooseModel(options.model);
  $('#center').close();statusText('已选择 '+options.model+' · 可离线使用');
 }catch(e){
  $('#feedback').textContent=e.message;
 }finally{
  installing=false;$('#choices').disabled=false;$('#leave').disabled=false;
  $('#download').hidden=true;$('#cancel').hidden=true;updateCenter();
 }
};
$('#engine').onchange=()=>{selectedDevice=$('#engine').value};
$('#model').onchange=refreshControls;
$('#render').onchange=()=>{
 defaultRender=$('#render').value;
 refreshControls();
 if(defaultRender==='diffusion'&&(!info?.engines.length||!installed(current.mode==='video'?'video':'photo'))){
  center().then(()=>{$('#extra').value=current.mode==='video'?'video':'photo';updateCenter()});
 }
};
async function initModels(){
 try{
  await inventory();
  const pick=modelList().includes(info.edition)?info.edition:modelList().includes(info.suggested)?info.suggested:modelList()[0];
  if(installed('photo')&&info.engines.length)defaultRender='diffusion';
  if(info.engines.includes('cuda')&&info.gpu.mb>=7800)selectedDevice='cuda';
  chooseModel(pick);
  if(!pick){configure();$('#center').showModal()}
 }catch(e){statusText(e.message)}
}

openThread();initModels();
function ping(){post('ping').then(r=>{if(!r.ok)throw Error()}).catch(()=>statusText('服务已退出，请重新打开 Nivra.exe'))}
ping();setInterval(ping,15000);
