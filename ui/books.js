const accepted='audio/*,video/*,.mp3,.wav,.mp4,.mkv,.m4a,.webm,.mov,.pdf,.docx,.pptx,.md,.markdown,.txt,.srt,.vtt'
function collection(id){return data?.items.find(b=>b.chapters.some(n=>n.id===id))}
function activeBook(){return current&&collection(current.id)}
function isDoc(x){return ['文档','文字笔记'].includes(x.kind)}
function collectLinks(input){
 const urls=(input.match(/https?:\/\/[^\s，。；、<>“”]+/gi)||[]).map(v=>v.replace(/[)）]+$/,''))
 if(input.trim()&&!urls.length)throw Error('请粘贴以 http:// 或 https:// 开头的视频链接')
 for(const link of urls){try{new URL(link)}catch{throw Error('链接格式有误，请检查后重试')}}
 return [...new Set(urls)]
}
async function batch({urls=[],files=[],text='',title='',bookTitle='',parent='',separate=false}){
 if(!urls.length&&!files.length&&!text)throw Error('请添加至少一份资料')
 const entries=[...urls.map(url=>({url})),...files.map(file=>({file,title:file.name})),...(text?[{title:title||text.slice(0,38),text}]:[])]
 const ids=[],problems=[]
 for(const [i,entry] of entries.entries()){
  const {file,...meta}=entry
  if($('modal').open)$('submit').textContent='正在添加 '+(i+1)+' / '+entries.length
  try{
   const id=await api(file?'upload':'add',{...meta,parent:separate?'':parent||ids[0]||'',bookTitle:separate?'':bookTitle},file)
   ids.push(id)
  }catch(e){problems.push((entry.title||entry.url).slice(0,50)+' · '+e.message)}
 }
 if(!ids.length)throw Error(problems.join('\n'))
 ++lastSearch;matches=null;$('search').value='';favoritesOnly=false
 while(refreshing)await new Promise(r=>setTimeout(r,60))
 await refresh()
 const b=collection(ids[0])
 await select(!parent&&b?b.chapters[0].id:ids[0])
 homeScroll=0
 if(problems.length)setTimeout(()=>dialog('部分资料未添加','<p>成功添加 '+ids.length+' 份，以下资料未加入。</p><div class="preserve">'+esc(problems.join('\n'))+'</div>',null),100)
 else if(ids.length>1||parent)notify(separate?'已新建 '+ids.length+' 篇笔记':'已添加 '+ids.length+' 份资料，正在逐章整理')
}
function addSources(parent='',mode='urls',prefill=''){
 const b=parent&&collection(parent)
 const targets=data.items.map(item=>'<option value="'+item.chapters[0].id+'" '+(item.id===b?.id?'selected':'')+'>'+esc(item.title)+'</option>').join('')
 const caption=parent?'添加资料':'新建课程笔记'
 const form='<label for="targetBook">保存到</label><select id="targetBook"><option value="">新建一篇笔记</option>'+targets+'<option value="separate">每份资料单独生成一篇</option></select>'+
 '<div id="nameBox"><label for="bookName">笔记名称</label><input maxlength="120" id="bookName" placeholder="例如，数据结构"></div>'+
 '<label for="urls">视频链接 · 每行一个</label><textarea id="urls" rows="3" placeholder="粘贴一条或多条课程链接">'+esc(prefill)+'</textarea>'+
 '<label for="files">音视频、课件和笔记文件</label><input type="file" id="files" multiple accept="'+accepted+'"><div id="chosen" class="dim">支持 PDF、DOCX、PPTX、Markdown、TXT、SRT、VTT</div>'+
 '<details id="pasted" '+(mode==='text'?'open':'')+'><summary>粘贴文字笔记</summary><input id="chapterName" placeholder="本章标题（可选）"><textarea id="text" rows="3" placeholder="粘贴课堂笔记、字幕或讲稿"></textarea></details>'+
 '<p class="dim" id="rule"></p><p class="dim">使用 '+esc(model())+' · '+esc(data.settings.style)+'</p>'
 dialog(caption,form,parent?'添加并整理':'生成笔记',async()=>{
  const target=$('targetBook').value
  const separate=target==='separate'
  const urls=collectLinks($('urls').value),files=[...$('files').files],text=$('text').value.trim()
  if(!target&&!$('bookName').value.trim()&&urls.length+files.length+Number(!!text)>1)$('bookName').value='课程笔记 '+new Date().toLocaleDateString()
  const settings={urls,files,text,title:$('chapterName').value.trim(),bookTitle:$('bookName').value.trim(),parent:separate?'':target,separate}
  $('close').disabled=true;$('modal').oncancel=e=>e.preventDefault()
  try{await batch(settings)}finally{$('close').disabled=false;$('modal').oncancel=null;$('submit').textContent=target&&!separate?'添加并整理':'生成笔记'}
 })
 $('targetBook').onchange=()=>{
  const target=$('targetBook').value
  $('nameBox').hidden=!!target
  $('rule').textContent=target==='separate'?'每份资料单独成篇。':'每份资料生成一章，自动识别课次和分 P。可在章节目录中调整顺序。'
  $('submit').textContent=target&&target!=='separate'?'添加并整理':'生成笔记'
 }
 $('targetBook').onchange()
 $('files').onchange=()=>{$('chosen').textContent=[...$('files').files].map(f=>f.name).join('、')||'可同时选择多份文件'}
 $(mode==='text'?'text':mode==='files'?'files':parent?'urls':'bookName').focus()
}
function statusName(x){
 if(x.state.startsWith('失败'))return '整理失败'
 return x.state==='完成'?(x.units?x.units+' 个单元':'已完成'):x.state
}
function chapterPanel(){
 const b=activeBook(),target=$('chapterPanel')
 if(!b||!target)return
 const i=b.chapters.findIndex(x=>x.id===current.id)
 const multi=b.chapters.length>1
 const summary=b.ready+' / '+b.chapters.length+' 章完成'+(b.failed?' · '+b.failed+' 章失败':'')
 const line=(multi||b.chapters[0].bookTitle)?'<div class="courseName"><b>'+esc(b.title)+'</b><small>'+esc(summary)+'</small></div>':''
 const selectBox='<select id="chapterChoice" aria-label="切换章节">'+b.chapters.map((n,j)=>'<option value="'+n.id+'" '+(i===j?'selected':'')+'>第 '+(j+1)+' 章　'+esc(n.title.slice(0,85))+' · '+esc(statusName(n))+'</option>').join('')+'</select>'
 const html=line+'<div class="chapterRow"><button id="directory">'+icon('layers')+'章节目录</button>'+(multi?'<button id="continuous">通读全篇</button>'+selectBox+'<button id="prevChapter" aria-label="上一章" '+(i?'':'disabled')+'>‹</button><button id="nextChapter" aria-label="下一章" '+(i===b.chapters.length-1?'disabled':'')+'>›</button>':'<span class="dim">共 1 章</span><span class="grow"></span>')+'<button class="primary" id="append">'+icon('plus')+'添加资料</button></div>'
 if(target._html===html||document.activeElement?.id==='chapterChoice'&&target.dataset.active===current.id)return
 target.dataset.active=current.id
 target._html=html;target.innerHTML=html
 $('append').onclick=()=>addSources(current.id)
 $('directory').onclick=()=>directory(b)
 if(multi){
  $('continuous').onclick=readBook
  $('chapterChoice').onchange=ev=>select(ev.target.value)
  $('prevChapter').onclick=()=>select(b.chapters[i-1].id)
  $('nextChapter').onclick=()=>select(b.chapters[i+1].id)
 }
}
function directory(book){
 const chapters=book.chapters.slice()
 let manual=!!book.manual
 dialog('章节目录','<label for="bookTitle">笔记名称</label><input id="bookTitle" maxlength="120" required value="'+esc(book.title)+'"><div class="line"><span class="dim">点击章节阅读，箭头调整顺序</span><button type="button" id="auto" class="link">恢复自动排序</button></div><div id="chapters"></div><p id="ordering" class="dim"></p>','保存目录',async()=>{
  await api('manage',{id:current.id,name:$('bookTitle').value,order:manual?chapters.map(n=>n.id):null})
  await refresh();chapterPanel()
 })
 function paint(){
  $('ordering').textContent=manual?'手动顺序 · 新资料追加在末尾':'自动顺序 · 按课次和分 P 排列，未编号资料保留导入位置'
  $('chapters').innerHTML=chapters.map((n,i)=>'<div class="chRow '+(n.id===current.id?'here':'')+'"><b>'+String(i+1).padStart(2,'0')+'</b><button type="button" class="go"><span>'+esc(n.title)+'</span><small>'+esc(n.kind)+'　'+esc(statusName(n))+'</small></button><button type="button" class="up" aria-label="上移" '+(i?'':'disabled')+'>↑</button><button type="button" class="down" aria-label="下移" '+(i+1===chapters.length?'disabled':'')+'>↓</button></div>').join('')
  $('chapters').querySelectorAll('.chRow').forEach((row,i)=>{
   row.querySelector('.go').onclick=async()=>{
    const id=chapters[i].id
    if($('bookTitle').value!==book.title||manual!==!!book.manual||chapters.some((p,k)=>p.id!==book.chapters[k].id)){
     await api('manage',{id:current.id,name:$('bookTitle').value,order:manual?chapters.map(n=>n.id):null});await refresh()
    }
    $('modal').close();await select(id)
   }
   function move(dir){manual=true;chapters.splice(i+dir,0,chapters.splice(i,1)[0]);paint()}
   row.querySelector('.up').onclick=()=>move(-1);row.querySelector('.down').onclick=()=>move(1)
  })
 }
 $('auto').onclick=()=>{manual=false;$('ordering').textContent='保存目录后恢复自动排序'}
 paint()
}
function manageChapter(x){
 const book=activeBook(),multi=book.chapters.length>1
 dialog(multi?'管理章节':'管理笔记','<button type="button" id="retry">重新整理本章</button> <button type="button" class="warn" id="remove">'+(multi?'移除本章':'删除笔记')+'</button>'+(multi?' <button type="button" class="warn" id="removeAll">删除整篇笔记</button>':'')+'<p class="dim">重新整理只更新当前章的生成内容。单独编写的讲义及其他章节不变。未提取原文的本地文件需重新上传。</p>',null)
 for(const action of ['retry','remove','removeAll']){
  const button=$(action);if(!button)continue
  button.disabled=action==='removeAll'?book.chapters.some(n=>!done(n.state)):!done(x.state)
  button.onclick=async()=>{
   if(!confirm(action==='retry'?'重新整理本章并覆盖生成内容？':action==='remove'&&multi?'永久移除本章、批注和复习卡？':'永久删除整篇笔记及其中的所有资料？'))return
   try{
    await api(action==='retry'?'retry':'delete',{id:x.id,whole:action==='removeAll'})
    $('modal').close();previews.delete(x.id)
    const next=book.chapters.find(n=>n.id!==x.id)
    await refresh()
    if(action==='remove'&&next)await select(next.id)
   }catch(e){$('error').textContent=e.message}
  }
 }
}
async function exportBook(){
 const book=activeBook(),btn=$('export')
 btn.disabled=true
 try{
  const parts=['# '+book.title,'## 章节目录',book.chapters.map((x,i)=>(i+1)+'. '+x.title).join('\n')]
  for(const [i,chapter] of book.chapters.entries()){
   const x=await api('get',{id:chapter.id})
   const raw=JSON.parse(x.transcript).map(([t,v])=>isDoc(x)?v:'- ['+clock(t)+'] '+v).join('\n')
   const text=(x.lesson||x.body||x.state).replace(/^(#{1,4}) /gm,'##$1 ')
   parts.push('## 第 '+(i+1)+' 章　'+chapter.title,x.url,x.tags,text,extras(x).replace(/^## /gm,'### '),'### 我的批注',x.memo,'### 原文',raw)
  }
  const a=document.createElement('a');a.download=book.title.replace(/[\\/:*?"<>|]/g,'_').slice(0,90)+'.md'
  a.href=URL.createObjectURL(new Blob([parts.filter(Boolean).join('\n\n')],{type:'text/markdown'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
 }finally{btn.disabled=false}
}


async function readBook(){
 const book=activeBook(),host=$('page'),seq=++selection
 tab='通读'
 const top=()=>'<div class="line"><h1>'+esc(book.title)+'</h1><button id="single" class="link">返回分章学习</button></div>'
 host.innerHTML=top()+'<div class="panel">'+spinner+'汇集各章讲义…</div>'
 $('single').onclick=()=>select(current.id)
 const chapters=await api('readBook',{id:current.id})
 if(selection!==seq||!current||tab!=='通读')return
 const info=chapters.map((x,i)=>'<button data-jump="'+i+'">'+(i+1)+'　'+esc(x.title)+'</button>').join('')
 const body=chapters.map((x,i)=>{
  const sections=x.parts.map(p=>{
   const line=(label,val)=>val?'<p class="preserve"><b>'+label+'</b>　'+esc(val)+'</p>':''
   return '<section>'+(p.topic?'<h3>'+esc(p.topic)+'</h3>':'')+line('目标',p.goal)+'<p class="preserve">'+esc(p.summary)+'</p>'+line('示例',p.example)+line('提示',p.tip)+line('补充',p.extra)+(p.question?'<details><summary>'+esc(p.question)+'</summary><p>'+esc(p.answer||p.summary)+'</p></details>':'')+'</section>'
  }).join('')
  return '<div id="read'+i+'" class="readChapter"><div class="line"><small>第 '+(i+1)+' 章　·　'+esc(x.kind)+'</small><button class="link" data-open="'+x.id+'">分章学习 ↗</button></div><h2>'+esc(x.title)+'</h2>'+(sections||'<p>'+esc(x.state)+'</p>')+(x.memo?'<div class="panel preserve">我的批注\n'+esc(x.memo)+'</div>':'')+'</div>'
 }).join('')
 host.innerHTML=top()+'<p class="dim">全篇讲义 · '+chapters.length+' 章 · AI 整理内容请对照原文核实</p><details class="contents"><summary>快速跳转</summary>'+info+'</details>'+body
 $('single').onclick=()=>select(current.id)
 host.querySelectorAll('[data-jump]').forEach(b=>b.onclick=()=>$('read'+b.dataset.jump).scrollIntoView({block:'start'}))
 host.querySelectorAll('[data-open]').forEach(b=>b.onclick=()=>select(b.dataset.open))
 document.querySelector('main').scrollTop=0
}

