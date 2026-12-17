function showFrames(c,x){
 const frames=JSON.parse(x.frames),lines=new Map(JSON.parse(x.ocr))
 if(!frames.length){c.textContent='没有可读取的画面。请导入视频文件，或使用插件的「录制画面和声音」。';return}
 c.innerHTML='<div class="line"><span class="dim">'+frames.length+' 帧 · '+lines.size+' 组文字 · 相似内容已合并</span><button id="scan">重新识别</button></div><p class="dim">'+esc(x.ocr_error)+'</p>'+frames.map(t=>'<div class="scene"><a href="/'+x.id+'-'+t+'.jpg" target="_blank"><img loading="lazy" src="/'+x.id+'-'+t+'.jpg"></a><div>'+jump(t)+'<p>'+esc(lines.get(t)||'无新增文字')+'</p></div></div>').join('')
 $('scan').disabled=!done(x.state)
 $('scan').onclick=async ev=>{
  const b=ev.currentTarget;b.disabled=true;b.innerHTML=spinner+'识别中'
  try{await api('ocr',{id:x.id});if(current.id===x.id&&tab==='画面')await select(x.id,tab);notify('识别已更新。需更新正文时，请重新生成。')}
  finally{b.disabled=false;b.textContent='重新识别'}
 }
}
function extras(x){
 let s='\n\n## 画面 OCR\n'+JSON.parse(x.ocr).map(([t,v])=>'- ['+clock(t)+'] '+v).join('\n')
 for(const r of JSON.parse(x.checks))s+='\n\n## 核查记录 · '+r.date+'\n'+r.claim+'\n\n'+r.answer+'\n\n'+r.sources.map((u,i)=>'['+(i+1)+'] '+u.title+' '+u.url).join('\n')
 return s
}
function showCheck(c,x){
 const claims=x.parts.flatMap(p=>[p.summary,p.extra,p.example,p.tip]).filter(Boolean).flatMap(s=>s.split(/(?<=[。！？])|\n/)).map(v=>v.trim()).filter(v=>v.length>5).slice(0,60)
 c.innerHTML='<h2>联网事实核查</h2><p class="dim">选取一句或自行输入。点击核查后，检索词会发送给 Bing 和维基百科。当前模型依据搜索摘要初判，请打开来源复核。</p><select id="claims">'+claims.map((v,i)=>'<option value="'+i+'">'+esc(v.slice(0,64))+'</option>').join('')+'</select><label>待核查陈述</label><textarea id="claim" maxlength="420" rows="3">'+esc(claims[0]||'')+'</textarea><label>检索词 · 留空时使用陈述的前 120 字</label><input id="query" maxlength="120" placeholder="主题、关键数据或机构名称"><p><button class="primary" id="verify">联网核查</button></p><div id="results"></div>'
 $('claims').onchange=()=>$('claim').value=claims[$('claims').value]
 const history=JSON.parse(x.checks),results=$('results')
 function paint(){
  results.innerHTML=history.slice().reverse().map(r=>'<div class="panel"><small>'+esc(r.date)+' · 检索词　'+esc(r.query)+'</small><h3>'+esc(r.claim)+'</h3><p class="preserve">'+esc(r.answer)+'</p><details><summary>查看 '+r.sources.length+' 个来源及摘要</summary>'+r.sources.map((s,i)=>'<p><a rel="noreferrer" target="_blank" href="'+esc(s.url)+'">['+(i+1)+'] '+esc(s.title)+' ↗</a></p><p class="dim">'+esc(s.excerpt)+'</p>').join('')+'</details></div>').join('')
 }
 paint()
 $('verify').onclick=async ev=>{
  const b=ev.currentTarget;b.disabled=true;b.innerHTML=spinner+'检索并等待模型比对…'
  try{const r=await api('check',{id:x.id,claim:$('claim').value,query:$('query').value});history.push(r);x.checks=JSON.stringify(history);paint();notify('核查记录已保存')}
  finally{b.disabled=false;b.textContent='联网核查'}
 }
}
function branches(x){
 return x.parts.map(p=>[p.name+' · '+(p.topic||p.summary.split(/[。！？\n]/)[0].slice(0,24)),[['讲解',p.summary],['示例',p.example],['易错点',p.tip],['补充',p.extra],['自测',p.question],['解析',p.answer],['摘录',p.quote?.slice(0,260)]].filter(a=>a[1])])
}
function showMap(c,x){
 if(!x.parts.length){c.textContent='笔记生成后会自动整理成导图。';return}
 const groups=branches(x)
 c.innerHTML='<div class="line"><span class="dim">点击分支展开或折叠，横向滚动查看</span><button id="mapdown">导出 OPML</button></div><div class="canvas"><div class="tree"><strong>'+esc(x.title)+'</strong><div>'+groups.map(([title,leaves],i)=>'<details '+(i===0?'open':'')+'><summary>'+esc(title)+'</summary><div>'+leaves.map(([k,v])=>'<div class="leaf"><small>'+k+'</small><p>'+esc(v)+'</p></div>').join('')+'</div></details>').join('')+'</div></div></div>'
 $('mapdown').onclick=()=>{
  const attr=v=>esc(v).replaceAll('\n','&#10;'),a=document.createElement('a')
  const xml='<?xml version="1.0" encoding="UTF-8"?><opml version="2.0"><head><title>'+esc(x.title)+'</title></head><body><outline text="'+attr(x.title)+'">'+groups.map(([t,l])=>'<outline text="'+attr(t)+'">'+l.map(([k,v])=>'<outline text="'+attr(k+' · '+v)+'"/>').join('')+'</outline>').join('')+'</outline></body></opml>'
  a.download='VideoLeaf-'+x.id+'.opml';a.href=URL.createObjectURL(new Blob([xml],{type:'text/xml'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000)
 }
}
let priorReady=-1
function remind(r){
 const key='review-'+new Date().toLocaleDateString()
 if(r.ready>0&&((priorReady<0&&!localStorage.getItem(key))||priorReady===0)){
  notify('有 '+r.ready+' 张复习卡到期，点击左侧「今日复习」开始')
  localStorage.setItem(key,'1')
 }
 priorReady=r.ready
}
function startReview(){
 $('review').onclick=async()=>{
  const card=await api('card')
  if(!card){const next=data.review.upcoming;dialog('今日复习',next?'<p>当前已复习完毕。下次复习时间为 '+new Date(next*1000).toLocaleString()+'</p>':'<p>生成首篇笔记后会自动添加复习卡。</p>',null);return}
  dialog('待复习 · '+data.review.ready+' 张','<small>'+esc(card.title)+'</small><h3>'+esc(card.q)+'</h3><button type="button" id="reveal">查看参考笔记</button><div id="back" hidden><div class="panel preserve">'+esc(card.a)+'</div><p class="dim">根据回忆情况安排下次复习</p><div class="line"><button type="button" data-grade="again">忘记 · 10 分钟</button><button type="button" data-grade="good">记得 · '+[1,3,7,14,30,60,60][card.level]+' 天</button><button type="button" data-grade="easy">简单 · '+[3,7,14,30,60,60,60][card.level]+' 天</button></div></div>',null)
  $('reveal').onclick=()=>{$('reveal').hidden=true;$('back').hidden=false}
  document.querySelectorAll('[data-grade]').forEach(b=>b.onclick=async()=>{
   document.querySelectorAll('[data-grade]').forEach(t=>t.disabled=true)
   data.review=await api('rate',{cid:card.cid,due:card.due,grade:b.dataset.grade})
   $('modal').close();await refresh();if(current?.id===card.note&&tab==='笔记')await select(current.id,tab);$('review').click()
  })
 }
}

