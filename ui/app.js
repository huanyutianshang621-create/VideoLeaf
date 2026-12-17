const spinner='<i class="spin" aria-label="处理中"></i>'
const $=id=>document.getElementById(id),esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
let data,current,tab='笔记',matches,timer,lastSearch=0
const done=s=>/^(完成|失败)/.test(s),model=()=>data.settings.mode==='builtin'?'本机 · Qwen3 1.7B':'接口 · '+data.settings.model
function notify(t){$('toast').hidden=false;$('toast').textContent=t;clearTimeout(timer);timer=setTimeout(()=>$('toast').hidden=true,3600)}
async function api(route,obj={},file){
 const headers={'X-Leaf':'1'}
 if(file)headers['X-File']=encodeURIComponent(JSON.stringify(obj))
 let r=await fetch('/'+route,{method:'POST',body:file||JSON.stringify(obj),headers})
 let v=await r.json();if(!r.ok)throw Error(v.error||'请求失败');return v
}
window.onunhandledrejection=e=>notify(e.reason.message)
function dialog(title,html,submit,fn){
 $('caption').textContent=title;$('fields').innerHTML=html;$('error').textContent='';$('submit').hidden=!submit;$('submit').textContent=submit||'';$('submit').disabled=false
 $('modal').showModal()
 $('form').onsubmit=async ev=>{ev.preventDefault();$('submit').disabled=true
 try{await fn();$('modal').close()}catch(e){$('error').textContent=e.message}finally{$('submit').disabled=false}}
}
$('close').onclick=()=>$('modal').close()
$('linkform').onsubmit=async ev=>{
 ev.preventDefault()
 const b=$('generate'),before=b.innerHTML;b.disabled=true;b.innerHTML=spinner+'提交中'
 try{
  const input=$('videoUrl').value,urls=collectLinks(input)
  if(urls.length>1){addSources('','urls',urls.join('\n'));return}
  await batch({urls});$('videoUrl').value=''
 }catch(e){notify(e.message);$('videoUrl').focus()}
 finally{b.disabled=false;b.innerHTML=before}
}
$('multiNew').onclick=()=>addSources('','urls',$('videoUrl').value)
$('fileNew').onclick=()=>addSources('','files')
$('textNew').onclick=()=>addSources('','text')
function transcript(c,rows,x){
 if(!rows.length){c.textContent=done(x.state)?'暂无语音转录。视频里的文字可在「工具」中的「画面 OCR」查看。':'正在处理，转录完成后会在这里显示。';return}
 c.innerHTML='<div class="line transcriptbar"><input type="search" id="findWords" aria-label="查找转录" placeholder="在转录里查找…"><small id="hits"></small><button id="downloadTxt">'+icon('down')+'导出 TXT</button></div><div id="passages"></div>'
 function filter(){
  const q=$('findWords').value.trim().toLowerCase(),filtered=rows.filter(([t,s])=>s.toLowerCase().includes(q))
  $('hits').textContent=filtered.length+' 段'
  $('passages').innerHTML=filtered.map(([t,s])=>'<div class="entry">'+(isDoc(x)?'':jump(t))+'<span>'+esc(s)+'</span></div>').join('')||'<p class="dim">没有匹配的转录</p>'
 }
 $('findWords').oninput=filter;filter()
 $('downloadTxt').onclick=()=>{
  const a=document.createElement('a')
  a.download=x.title.replace(/[\\/:*?"<>|]/g,'_').slice(0,80)+'-转录.txt'
  a.href=URL.createObjectURL(new Blob(['\uFEFF'+rows.map(([t,s])=>(isDoc(x)?'':'['+clock(t)+'] ')+s).join('\r\n')],{type:'text/plain;charset=utf-8'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
 }
}


function plugin(){
 dialog('连接浏览器插件','<button class="primary" type="button" id="browser">打开已加载插件的独立浏览器</button><p class="dim">在独立浏览器的视频页按 Ctrl + Shift + U 打开拾页。独立浏览器使用单独的登录环境。</p><h3>或安装到常用浏览器</h3><p>1　打开 Chrome 的 chrome://extensions 或 Edge 的 edge://extensions 页面。</p><p>2　开启「开发者模式」，选择「加载已解压的扩展程序」，选中下面的目录。</p><div class="panel">'+esc(data.folder)+'</div><button type="button" id="folder">打开插件目录</button><p>3　保持拾页服务运行，在视频页点击插件图标，即可导入或录制当前标签页的声音。</p>',null)
 $('browser').onclick=()=>api('browser')
 $('folder').onclick=()=>api('folder')
}
$('plugin').onclick=plugin
$('config').onclick=()=>{
 const s=data.settings,opts=(arr,v)=>arr.map(x=>'<option '+(v===x?'selected':'')+'>'+esc(x)+'</option>').join('')
 dialog('模型与偏好','<label>笔记生成</label><select id="mode"><option value="builtin">内置 Qwen3 1.7B · 离线</option><option value="api">OpenAI 兼容 API / Ollama</option></select><div id="remote"><label>接口地址 · 发送字幕及提问给所选服务</label><input id="endpoint" value="'+esc(s.endpoint)+'"><label>模型名称</label><input id="name" value="'+esc(s.model)+'"><label>API Key · 仅本次运行有效</label><input id="key" type="password" autocomplete="off" placeholder="'+(data.haskey?'已设置，留空保留':'本地服务可留空')+'"><label><input type="checkbox" id="clear"> 清除密钥</label><button type="button" id="ollama">填入本地 Ollama 示例</button></div><label>语音识别语言 · 本地 Whisper</label><select id="lang">'+opts(['auto','zh','en','ja','ko','fr','de','es','ru','it','pt'],s.language)+'</select><label>笔记风格</label><select id="style">'+opts(['深度学习','极速总结','康奈尔','技术教程','考试复习','商业分析'],s.style)+'</select><label><input type="checkbox" id="frames" '+(s.frames?'checked':'')+'> 提取视频画面并在本机识别文字（OCR）</label><br><button type="button" id="exit">关闭后台服务</button>','保存设置',async()=>{
 await api('settings',{mode:$('mode').value,endpoint:$('endpoint').value.trim(),model:$('name').value.trim(),key:$('key').value,clear:$('clear').checked,language:$('lang').value,style:$('style').value,frames:$('frames').checked});await refresh();notify('设置已保存')
 })
 $('mode').value=s.mode;$('mode').onchange=()=>$('remote').hidden=$('mode').value==='builtin';$('mode').onchange()
 $('ollama').onclick=()=>{$('endpoint').value='http://127.0.0.1:11434/v1';$('name').value='qwen3:8b';$('key').value='';$('clear').checked=true}
 $('exit').onclick=async()=>{if(confirm('关闭服务后插件将断开，正在排队的任务会继续运行。')){await api('exit');clearInterval(poll);document.body.textContent='后台服务已关闭，可关闭本窗口。'}}
}
const icons={
 link:'M9.5 14.5l5-5 M7 11l-2.5 2.5a4.95 4.95 0 007 7L14 18m-4-12 2.5-2.5a4.95 4.95 0 017 7L17 13',
 doc:'M6 3h8l5 5v13H5V3h1M14 3v6h5M9 13h6m-6 4h5',
 talk:'M20 15a3 3 0 01-3 3H9l-5 3V7a3 3 0 013-3h10a3 3 0 013 3zM8 9h8m-8 4h5',
 plug:'M4 4h6a2.5 2.5 0 115 0h5v6a2.5 2.5 0 100 5v5h-6a2.5 2.5 0 10-5 0H4v-6a2.5 2.5 0 100-5z',
 gear:'M10 2h4l.7 2.7 2 .9 2.6-.9 2 3.5-2 2v3.5l2 2-2 3.5-2.6-.9-2 .9L14 22h-4l-.7-2.8-2-.9-2.6.9-2-3.5 2-2v-3.5l-2-2 2-3.5 2.6.9 2-.9z M15.5 12a3.5 3.5 0 11-7 0 3.5 3.5 0 017 0',
 upload:'M12 16V3m-5 5 5-5 5 5M4 14v6h16v-6',
 layers:'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
 spark:'M10 4q1 8 8 9-7 1-8 9-1-8-8-9 7-1 8-9zM19 2v6m-3-3h6',
 search:'M17 10a7 7 0 11-14 0 7 7 0 0114 0M15 15l6 6',
 back:'M20 12H4m7-7-7 7 7 7',plus:'M12 4v16M4 12h16',down:'M12 2v13m-5-5 5 5 5-5M4 15v5h16v-5',
 star:'M12 2l3.1 6.5 7.1 1-5.1 5 1.2 7L12 18l-6.3 3.5 1.2-7-5.1-5 7.1-1z',
 arrow:'M9 5l7 7-7 7',edit:'M14 5l5 5M4 20l5-1L21 7l-4-4L5 15z',
 play:'M6 4v16l14-8z',clock:'M21 12a9 9 0 11-18 0 9 9 0 0118 0M12 6v6l4 2'
}
const icon=name=>'<svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="'+icons[name]+'"/></svg>'
document.querySelectorAll('[data-icon]').forEach(b=>b.insertAdjacentHTML('afterbegin',icon(b.dataset.icon)))
let favoritesOnly=false,selection=0,viewKey='',homeScroll=0,refreshing=false
let stars=new Set(JSON.parse(localStorage.getItem('leaf-stars')||'[]'))
const previews=new Map(),fetching=new Set()
function favorite(id){
 if(stars.has(id))stars.delete(id);else stars.add(id)
 localStorage.setItem('leaf-stars',JSON.stringify([...stars]))
 drawList()
}
function source(x){
 if(x.chapters?.length>1)return x.chapters.length+' 章 · '+x.ready+' 已完成'+(x.failed?' · '+x.failed+' 失败':'')
 if(x.chapters?.length)return source(x.chapters[0])
 if(!x.url&&x.kind)return x.kind
 if(!x.url)return /\.(mp4|mov|webm|mp3|wav|m4a|mkv|flac|ogg|avi|opus)$/i.test(x.title)?'本地文件':'文本笔记'
 let host=new URL(x.url).hostname.replace(/^www\./,'')
 return /bilibili|b23.tv/.test(host)?'哔哩哔哩':/youtu/.test(host)?'YouTube':/douyin/.test(host)?'抖音':/xiaohongshu|xhslink|rednote/.test(host)?'小红书':host
}
function remember(n){
 const p=n.parts||[],summary=p[0]?.summary||'',title=p[0]?.course||n.title
 previews.set(n.id,{title,summary:summary.replace(/[*#\n]/g,' ').slice(0,140),units:p.filter(v=>v.card).length})
}
async function preview(x){
 if(x.state!=='完成'||previews.has(x.id)||fetching.has(x.id))return
 fetching.add(x.id)
 try{const n=await api('get',{id:x.id});if(n.state==='完成')remember(n)}catch{}finally{fetching.delete(x.id)}
 if(!current&&previews.has(x.id))drawList()
}
function group(){
 return data.items.filter(x=>(!favoritesOnly||stars.has(x.id))&&(!matches||x.chapters.some(n=>matches.includes(n.id))))
}
function drawList(){
 if(!data)return
 $('reader').hidden=!current
 $('desk').hidden=!!current
 $('home').classList.toggle('selected',!favoritesOnly)
 $('favorites').classList.toggle('selected',favoritesOnly)
 $('due').textContent=data.review.ready||''
 if(current)return
 const list=group()
 if($('sort').value==='old')list.sort((a,b)=>a.created-b.created)
 if($('sort').value==='new')list.sort((a,b)=>b.created-a.created)
 if($('sort').value==='title')list.sort((a,b)=>a.title.localeCompare(b.title,'zh'))
 $('shelf').textContent=favoritesOnly?'我的收藏':'全部笔记'
 $('composer').hidden=favoritesOnly
 $('count').textContent=list.length
 const key=JSON.stringify([favoritesOnly,matches,list.map(x=>[x.id,x.title,x.tags,x.state,stars.has(x.id),x.chapters,previews.get(x.chapters[0].id)])])
 if(key===viewKey)return
 viewKey=key
 $('items').innerHTML=list.map(x=>{
  const info=previews.get(x.chapters[0].id),title=x.title,star=stars.has(x.id),failed=x.state.startsWith('失败')
  const desc=failed?'未能完成整理，打开查看原因或重试':done(x.state)?x.chapters.length>1?x.chapters.map(n=>n.title).join('　/　'):info?.summary||x.tags||x.title:x.state
  const date=new Date(x.created).toLocaleDateString('zh-CN',{year:'numeric',month:'short',day:'numeric'})
  const cover='<span class="cover hue'+((parseInt(x.id.slice(0,2),16)||0)%4)+'"><svg viewBox="0 0 84 76" width="84" height="76" fill="none" aria-hidden="true"><path d="M7 46 42 28 77 46 42 65Z" fill="currentColor" opacity=".22"/><path d="M8 38 42 20 76 38 42 56Z" fill="currentColor" opacity=".56"/><path d="M8 28 42 10 76 28 42 46Z" fill="currentColor"/><path d="M32 28 42 23 52 28 42 33Z" fill="#fff"/><path d="M68 6v10m-5-5h10" stroke="currentColor" stroke-width="2"/></svg></span>'
  return '<div class="note"><button class="noteOpen" data-id="'+x.id+'">'+cover+'<span class="details"><strong>'+esc(title)+'</strong><span class="excerpt '+(failed?'warn':'')+'">'+(!done(x.state)?spinner:'')+esc(desc)+'</span><span class="facts">'+esc(source(x))+'<i></i>'+date+(x.units?'<i></i>'+x.units+' 个单元':'')+(x.tags?'<i></i>'+esc(x.tags):'')+'</span></span></button><button class="star" data-star="'+x.id+'" aria-pressed="'+star+'" title="'+(star?'取消收藏':'收藏笔记')+'">'+icon('star')+'</button></div>'
 }).join('')||'<div class="empty">'+icon(matches?'search':favoritesOnly?'star':'doc')+'<p>'+(matches?'没有匹配的笔记':favoritesOnly?'点击笔记右侧的星标，即可在这里找到它。':'粘贴视频链接，生成你的第一篇笔记。')+'</p></div>'
 $('items').querySelectorAll('[data-id]').forEach(b=>b.onclick=()=>{
 const book=list.find(x=>x.id===b.dataset.id),ch=book.chapters
 const target=(matches&&ch.find(v=>matches.includes(v.id)))||ch.find(v=>v.id===localStorage.getItem('chapter:'+book.id))||ch.find(v=>v.state==='完成')||ch[0]
 select(target.id)
})
 $('items').querySelectorAll('[data-star]').forEach(b=>b.onclick=()=>favorite(b.dataset.star))
 list.filter(x=>x.chapters.length===1).slice(0,8).forEach(x=>preview(x.chapters[0]))
}
$('sort').onchange=drawList
$('search').oninput=async()=>{const seq=++lastSearch,q=$('search').value.trim(),m=q?await api('search',{q}):null;if(seq===lastSearch){matches=m;drawList()}}
async function refresh(){
 if(refreshing)return
 refreshing=true
 try{
  data=await api('list')
  $('apiMode').hidden=data.settings.mode==='builtin'
  $('apiMode').textContent='当前接口 · '+data.settings.model+'，转录文本会发送至所选服务'
  for(const item of data.items)if(!done(item.state))previews.delete(item.id)
  drawList()
  chapterPanel()
  const item=activeBook()?.chapters.find(x=>x.id===current?.id)
  if(current&&!item)library(favoritesOnly)
  else if(current&&item.state!==current.state){
   if(tab==='笔记'||(tab==='原文'&&!$('findWords'))||tab==='完整笔记')await select(item.id,tab)
   else{
    const prev=current,updated=await api('get',{id:item.id})
    if(prev!==current)return
    Object.assign(current,updated)
    if(done(updated.state))remember(updated)
    const indicator=document.querySelector('article [role=status]')
    if(indicator)indicator.textContent=updated.state==='完成'?'笔记已生成，点击「笔记」阅读。':updated.state
    $('export').disabled=false
   }
  }
 }finally{refreshing=false}
}
function library(star=false,back=false){
 ++selection;current=null;favoritesOnly=star
 if(!back){$('search').value='';matches=null;lastSearch++}
 drawList()
 document.querySelector('main').scrollTop=back?homeScroll:0
}
$('brand').onclick=$('home').onclick=()=>library()
$('favorites').onclick=()=>library(true)
$('backHome').onclick=()=>library(favoritesOnly,true)
$('new').onclick=()=>{library();$('videoUrl').focus()}
async function select(id,t='笔记'){
 const seq=++selection,n=await api('get',{id})
 if(seq!==selection)return
 if(!current)homeScroll=document.querySelector('main').scrollTop
 current=n;tab=t;localStorage.setItem('chapter:'+n.book,n.id)
 if(done(n.state))remember(n)
 else previews.delete(n.id)
 drawList();render();document.querySelector('main').scrollTop=0
}


function clock(v){return [Math.floor(v/3600)||null,Math.floor(v/60)%60,v%60].filter(x=>x!==null).map(x=>String(x).padStart(2,'0')).join(':')}
function jump(sec){
 if(!current.url)return '<small>'+clock(sec)+'</small>'
 let u=new URL(current.url);u.searchParams.set('t',sec)
 return '<a target="_blank" rel="noreferrer" href="'+esc(u.href)+'">'+clock(sec)+'</a>'
}
function markdown(text){
 return text.split(/(?=^#{1,4} )/m).map(block=>{
 let rows=block.trim().split('\n'),heading=rows[0].match(/^#{1,4} (.*)/)
 let kind=heading&&/补充|拓展/.test(heading[1])?'panel supp':heading&&/摘要|概览/.test(heading[1])?'panel':''
 return '<section class="'+kind+'">'+(heading?'<h2>'+esc(rows.shift().replace(/^#+ /,''))+'</h2>':'')+rows.map(x=>'<p>'+esc(x).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/^[-*] /,'• ').replace(/\[(\d{1,2}):(\d{2})(?::(\d{2}))?\]/g,(_,a,b,c)=>jump(c?3600*a+60*b+Number(c):60*a+Number(b)))+'</p>').join('')+'</section>'
 }).join('')
}
function render(){
 const x=current,rows=JSON.parse(x.transcript),frames=JSON.parse(x.frames)
 $('export').disabled=false
 chapterPanel()
 $('page').classList.toggle('learning',tab==='笔记'&&!!x.parts.length)
 const primary=[['笔记','笔记'],['原文',isDoc(x)?'原文':'转录'],['我的批注','批注'],['问答','问答']]
 const tools=[['完整笔记','完整笔记'],['画面','画面 OCR'],['核查','联网核查'],['导图','思维导图']]
 const tool=tools.find(([k])=>tab===k)
 const buttons=arr=>arr.map(([k,v])=>'<button data-tab="'+k+'" class="'+(tab===k?'active':'')+'">'+v+'</button>').join('')
 const title=x.lesson?x.parts[0]?.course||x.title:x.title
 $('page').innerHTML='<div class="byline">'+esc(source(x))+'　·　'+new Date(x.created).toLocaleDateString('zh-CN')+(x.url?'　<a target="_blank" rel="noreferrer" href="'+esc(x.url)+'">查看视频 ↗</a>':'')+'</div><div class="titleline"><h1>'+esc(title)+'</h1><button class="link" id="edit">'+icon('edit')+'编辑</button><button class="link" title="管理笔记" aria-label="管理笔记" id="more">•••</button></div><div class="badge">'+esc(x.tags)+'</div>'+(x.state!=='完成'?'<div class="panel" role="status">'+(done(x.state)?'':spinner)+esc(x.state)+(done(x.state)?'<p>点击上方「•••」可重新生成或删除。</p>':'<p>可以返回笔记库，完成后再打开。</p>')+'</div>':'')+'<div class="tabs">'+buttons(primary)+'<details class="tools"><summary class="'+(tool?'active':'')+'">'+(tool?tool[1]:'工具')+' ⌄</summary><div>'+buttons(tools)+'</div></details></div><div id="content"></div>'
 $('edit').disabled=!done(x.state)
 document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>{tab=b.dataset.tab;render()})


 $('edit').onclick=()=>dialog(x.lesson?'编辑学习讲义':'编辑笔记','<label>标题</label><input id="title" required value="'+esc(title)+'"><label>标签</label><input id="tags" value="'+esc(x.tags)+'"><label>笔记正文 · Markdown</label><textarea id="body" rows="12">'+esc(x.lesson||x.body)+'</textarea>','保存修改',async()=>{
 const updated=$('title').value.trim(),raw=$('body').value
 if(!updated)throw Error('请输入标题')
 const body=x.lesson&&updated!==title?raw.replace(/(## 课程标题\s*\n)[^\n]+/,(_,h)=>h+updated):raw
 await api('save',{id:x.id,title:updated===title?x.title:updated,[x.lesson?'lesson':'body']:body,tags:$('tags').value});previews.delete(x.id);await select(x.id);await refresh()})
 $('more').onclick=()=>manageChapter(x)
 let c=$('content')
 if(tab==='笔记')showLesson(c,x)
 if(tab==='完整笔记')c.innerHTML=(x.lesson?'<p class="dim">此处保留原始生成版本，可能含转写错误。编辑和导出使用整理后的学习讲义。</p>':'')+(x.ocr_error?'<p class="dim">'+esc(x.ocr_error)+'</p>':'')+(frames.length?'<div class="grid">'+frames.slice(0,3).map(t=>'<div><a href="/'+x.id+'-'+t+'.jpg" target="_blank"><img src="/'+x.id+'-'+t+'.jpg"></a>'+jump(t)+'</div>').join('')+'</div>':'')+(x.body?markdown(x.body)+'<p class="dim">AI 生成内容可能有误。可在「核查」中选取陈述并查看来源。</p>':'')
 if(tab==='原文')transcript(c,rows,x)
 if(tab==='我的批注'){const key='draft-memo-'+x.id;c.innerHTML='<textarea rows="12" id="memo">'+esc(sessionStorage.getItem(key)??x.memo)+'</textarea><button id="save" class="primary">保存批注</button>';$('memo').oninput=()=>sessionStorage.setItem(key,$('memo').value);$('save').onclick=async()=>{const memo=$('memo').value;await api('save',{id:x.id,memo});x.memo=memo;sessionStorage.removeItem(key);notify('已保存')}}
 if(tab==='画面')showFrames(c,x)
 if(tab==='核查')showCheck(c,x)
 if(tab==='导图')showMap(c,x)
 if(tab==='问答'){
  const ids=activeBook().chapters.filter(v=>v.state==='完成').map(v=>v.id)
  c.innerHTML='<select id="scope" aria-label="问答范围"><option>整篇笔记</option><option>仅当前章</option></select><div id="answers"></div>'
  $('scope').onchange=()=>ask($('answers'),$('scope').selectedIndex?[x.id]:ids)
  $('scope').onchange()
 }
}
function ask(c,ids){
 c.innerHTML='<p class="dim">基于 '+ids.length+' 份资料检索 · '+esc(model())+'</p><textarea rows="3" id="question" placeholder="这段内容有哪些值得复习的观点？"></textarea><button type="button" id="ask" class="primary">提问</button><div id="answer"></div>'
 $('ask').onclick=async()=>{let q=$('question').value.trim(),a=$('answer'),b=$('ask');if(!ids.length)return notify('请先导入视频');if(!q)return;b.disabled=true;a.innerHTML=spinner+'等待模型回答…';try{a.textContent=await api('ask',{q,ids})}catch(e){a.textContent=e.message}finally{b.disabled=false}}
}
$('global').onclick=()=>{dialog('知识库问答 · 当前筛选结果','<div id="qa"></div>',null);ask($('qa'),group().flatMap(x=>x.chapters).filter(x=>x.state==='完成').map(x=>x.id))}
$('export').onclick=exportBook
document.addEventListener('click',event=>{if(!event.target.closest('.tools'))document.querySelector('.tools[open]')?.removeAttribute('open')})
startReview();refresh();const poll=setInterval(refresh,3000)

