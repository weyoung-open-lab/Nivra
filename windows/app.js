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
 $('#model').textContent=mode==='chat'?'Qwen3.5 · 2B':mode==='video'?'矢量图层 · WebM':'矢量插画 · PNG';
 $('#hints').replaceChildren(...conf[2].map((v,i)=>button(v,()=>{input.value=conf[3][i];input.focus()})));
 files=[];updateFiles();messages.replaceChildren();t.turns.forEach(render);recent();
 statusText('');input.focus();bottom();
}
function bottom(){scroll.scrollTop=scroll.scrollHeight}
function updateFiles(){
 $('#files').replaceChildren(...files.map((f,i)=>button('×  '+f.name,()=>{if(!busy){files.splice(i,1);updateFiles()}})));
}
function add(list){
 if(busy||current.mode!=='chat')return;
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
   link.href=turn.media;link.download='Nivra-'+Date.now()+(movie?'.webm':'.png');a.append(node,link);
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
 busy=on;input.disabled=on;$('#attach').disabled=on;$('#seconds').disabled=on;
 $('#send').textContent=on?'■':'↑';$('#send').title=on?'停止':'发送';$('#send').ariaLabel=$('#send').title;
}
$('form').onsubmit=async ev=>{
 ev.preventDefault();
 if(busy){await post('stop').catch(()=>{});return}
 const prompt=input.value.trim()||(files.length?'请分析附件并概括要点。':'');
 if(!prompt)return input.focus();
 setBusy(true);statusText('正在准备…');
 const t=current,answer={role:'assistant',text:''},history=t.turns.filter(x=>x.text&&!x.error).slice(-10).map(x=>({role:x.role,content:x.text}));
 const question={role:'user',text:prompt,names:files.map(x=>x.name).join(' · ')};
 if(!t.turns.length)sessions.unshift(t);
 t.turns.push(question);render(question);recent();$('main').classList.remove('empty');
 const live=el('article','','answer');messages.append(live);bottom();
 let done=false;
 try{
  const attachments=await Promise.all(files.map(read));
  const resp=await post('run',JSON.stringify({prompt,mode:t.mode,history,attachments,seconds:Number($('#seconds').value)}));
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
    if(row.media){answer.kind=row.kind;answer.media='data:'+(row.kind==='video'?'video/webm':'image/png')+';base64,'+row.media}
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
openThread();
function ping(){post('ping').then(r=>{if(!r.ok)throw Error()}).catch(()=>statusText('服务已退出，请重新打开 Nivra.exe'))}
ping();setInterval(ping,15000);
