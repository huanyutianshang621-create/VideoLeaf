function showLesson(c,x){
 if(!x.parts.length){
  c.innerHTML=done(x.state)?'<p class="dim">暂无可学习的内容。</p>':'<p class="dim">笔记生成后，这里将显示分节讲解、示例和自测题。</p>'
  return
 }
 const sections=x.parts.slice()
 const intro=sections.length>1&&sections[0].name==='全片'?sections.shift().summary:''
 const saved='lesson-position-'+x.id
 let index=Math.min(Math.max(0,Number(localStorage.getItem(saved))||0),sections.length-1)
 let test=false,weak=false
 const drafts=new Map()
 const mark=p=>p.card?.grade||''
 const mastered=p=>['good','easy'].includes(mark(p))
 const label=p=>p.topic||p.summary.split(/[。！？\n]/)[0].replace(/^[#* -]+/,'').slice(0,24)||p.name
 const num=i=>String(i+1).padStart(2,'0')
 const text=s=>esc(s).replace(/\*\*([^*]+)\*\*/g,'<b>$1</b>').replace(/\x60([^\x60]+)\x60/g,'<code>$1</code>').replace(/\n/g,'<br>')
 function move(i){
  index=i;localStorage.setItem(saved,i)
  paint()
  c.scrollIntoView({block:'start'})
 }
 function paint(){
  const p=sections[index],n=sections.length,known=sections.filter(mastered).length
  const pending=sections.filter(v=>mark(v)==='again').length
  const guide=sections.map((v,i)=>'<button data-page="'+i+'" class="'+(index===i?'present':'')+'" '+(index===i?'aria-current="step"':'')+'><span>'+num(i)+'</span><span>'+esc(label(v))+'</span><b title="'+(mastered(v)?'已掌握':mark(v)?'待加强':'未自测')+'">'+(mastered(v)?'✓':mark(v)?'↻':'')+'</b></button>').join('')
  const refs=p.quote?'<details class="ref"><summary>'+(x.lesson?'回看课程时间点':'对照原文摘录')+'</summary>'+markdown(p.quote)+'</details>':''
  const block=(title,s,cls='')=>s?'<section class="concept '+cls+'"><h3>'+title+'</h3><p>'+text(s)+'</p></section>':''
  const toolbar='<div class="learnbar"><div class="modes"><button id="read" aria-pressed="'+!test+'">分节学习</button><button id="quiz" aria-pressed="'+test+'">闭卷自测</button></div><button id="weak" '+(!pending?'disabled':'')+' class="link">待加强 '+pending+'</button><span class="grow"></span><span class="dim">已掌握 '+known+' / '+n+'</span><progress value="'+known+'" max="'+n+'"></progress></div>'
  const nav='<div class="syllabus"><h3>本章目录</h3>'+guide+(intro?'<details><summary>本章概览</summary><p>'+text(intro)+'</p></details>':'')+'</div>'
  const task='<div class="exercise"><h3>'+(weak?'重点复习':'闭卷自测')+'</h3><h2>'+text(p.question||'试着用自己的话概括本节的核心知识，并举一个例子。')+'</h2><textarea rows="4" id="attempt" placeholder="先写下你的思路，也可以口头作答。草稿仅在本次学习中保留。">'+esc(drafts.get(index)||'')+'</textarea><button id="revealHere" class="primary">对照答案</button><div id="solution" hidden>'+block(p.answer?'参考答案与解析':'参考讲解',p.answer||p.summary,'solution')+block('易错点',p.tip,'trap')+refs+(p.card?'<h3>自评后安排下次复习</h3><div class="ratings"><button data-score="again">待加强 · 10 分钟</button><button data-score="good" class="primary">掌握了 · '+[1,3,7,14,30,60,60][p.card.level]+' 天</button><button data-score="easy">很熟练 · '+[3,7,14,30,60,60,60][p.card.level]+' 天</button></div>':'')+'</div></div>'
  const chapters=activeBook().chapters,following=chapters[chapters.findIndex(item=>item.id===x.id)+1]
  const lesson='<h2>'+esc(label(p))+'</h2>'+(p.goal?'<div class="goal"><b>学习目标</b> '+text(p.goal)+'</div>':'')+block('核心讲解',p.summary)+
   (p.demo==='ring'?'<div id="sim"></div>':'')+block(x.lesson?'例题与推演':'示例 · AI 整理，需核对',p.example)+block('易错点',p.tip,'trap')+block('补充阅读 · 待核实',p.extra,'trap')+refs+
   '<button class="primary" id="practice">做一道自测题　→</button>'
  c.innerHTML=toolbar+'<div class="workbook"><div class="reading"><div class="lessonmeta">第 '+num(index)+' 节　/　'+num(n-1)+(mark(p)?(mastered(p)?'　✓ 已掌握':'　↻ 待加强'):'')+'</div>'+(test?task:lesson)+'<div class="pager"><button id="prev" '+(!index?'disabled':'')+'>← 上一节</button><button id="next">'+(index===n-1?(following?'下一章 →':'回到第一节'):'下一节 →')+'</button></div><p class="dim">'+(x.lesson?'配套讲义与练习按知识点整理，原始内容见「完整笔记」。':'AI 生成的示例与解析可能有误，可对照原文或使用「核查」。')+'</p></div>'+nav+'</div>'
  const list=c.querySelector('.syllabus'),active=list.querySelector('.present')
  list.scrollTop=active.offsetTop-list.clientHeight/2
  list.scrollLeft=active.offsetLeft-list.offsetLeft-30
  for(const b of c.querySelectorAll('[data-page]'))b.onclick=()=>{weak=false;move(+b.dataset.page)}
  $('read').onclick=()=>{weak=test=false;move(index)}
  $('quiz').onclick=()=>{test=true;weak=false;move(index)}
  $('weak').onclick=()=>{weak=test=true;move(sections.findIndex(v=>mark(v)==='again'))}
  $('prev').onclick=()=>{weak=false;move(index-1)}
  $('next').onclick=()=>{weak=false;if(index===n-1&&following){localStorage.removeItem('lesson-position-'+following.id);select(following.id)}else move((index+1)%n)}
  if(!test){
   $('practice').onclick=$('quiz').onclick
   if($('sim'))ring($('sim'))
   return
  }
  $('attempt').oninput=ev=>drafts.set(index,ev.target.value)
  $('revealHere').onclick=ev=>{ev.currentTarget.hidden=true;$('solution').hidden=false;$('solution').scrollIntoView({block:'nearest'})}
  c.querySelectorAll('[data-score]').forEach(b=>b.onclick=async()=>{
   const grade=b.dataset.score,from=index,buttons=c.querySelectorAll('[data-score]')
   buttons.forEach(v=>v.disabled=true)
   try{
    await api('rate',{cid:p.card.cid,due:p.card.due,grade})
    const updated=await api('get',{id:x.id})
    if(current!==x)return
    x.parts=updated.parts
    p.card=updated.parts.find(v=>v.name===p.name)?.card
    drafts.delete(from)
    await refresh()
    if(current!==x||tab!=='笔记'||from!==index||!test)return
    const next=Array.from({length:n-1},(_,i)=>(from+i+1)%n).find(i=>weak?mark(sections[i])==='again':!mark(sections[i]))
    if(next!==undefined)move(next)
    else{test=weak=false;move(index)}
    notify(grade==='again'?'已加入待加强，10 分钟后复习':'已记录掌握程度，下次复习已安排')
   }finally{buttons.forEach(v=>v.disabled=false)}
  })
 }
 paint()
}
function ring(root){
 let f,r,count,letter,slots
 function reset(){f=3;r=0;count=2;letter=2;slots=['','','','A','B'];draw('下一次入队将写入下标 0。')}
 function draw(msg){
  root.innerHTML='<div class="line"><b>动手试试 · 循环队列</b><button id="resetQ" class="link">重置</button></div><div class="cells">'+slots.map((v,i)=>'<div><small>'+i+'</small><b class="'+(v?'filled':'')+'">'+(v||'·')+'</b><em>'+(i===f&&i===r?'F / R':i===f?'front':i===r?'rear':'')+'</em></div>').join('')+'</div><div class="line"><div><button id="pushQ">入队 '+String.fromCharCode(65+letter%26)+'</button> <button id="popQ">出队</button></div><span>长度 '+count+' / 4</span></div><p aria-live="polite">'+esc(msg)+'　队头 → '+(Array.from({length:count},(_,i)=>slots[(f+i)%5]).join(' → ')||'空')+'</p>'
  $('resetQ').onclick=reset
  $('pushQ').onclick=()=>{
   if((r+1)%5===f)return draw('队满，保留最后一个空位。')
   const old=r;slots[r]=String.fromCharCode(65+letter++%26);r=(r+1)%5;count++
   draw('写入下标 '+old+'，rear 移到 '+r+'。')
  }
  $('popQ').onclick=()=>{
   if(!count)return draw('队空，不能再出队。')
   const out=slots[f];slots[f]='';f=(f+1)%5;count--
   draw(out+' 出队，front 移到 '+f+'。')
  }
 }
 reset()
}
