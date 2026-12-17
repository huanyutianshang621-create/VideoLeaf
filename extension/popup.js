const $=id=>document.getElementById(id)
async function invoke(action){
 const [tab]=await chrome.tabs.query({active:true,currentWindow:true})
 $('status').classList.remove('busy')
 const result=await chrome.runtime.sendMessage({action,tab:{id:tab.id,title:tab.title,url:tab.url}})
 $('status').textContent=result?.error||result?.text||''
 await show()
}
async function show(){
 const [tab]=await chrome.tabs.query({active:true,currentWindow:true})
 $('name').textContent=tab.title.slice(0,75)
 const s=await chrome.storage.local.get(['recording','message'])
 $('screen').hidden=!!s.recording
 $('record').textContent=s.recording?'结束录制并生成笔记':'开始录制标签页声音'
 if(!$('status').textContent)$('status').textContent=s.message||'请先启动桌面端'
}
for(let id of ['add','record','screen','open'])$(id).onclick=()=>invoke(id)
chrome.storage.onChanged.addListener(c=>{if(c.message)$('status').textContent=c.message.newValue;show()})
show()

async function progress(){
 const {recording,lastId}=await chrome.storage.local.get(['recording','lastId'])
 if(!recording&&lastId){
  const r=await chrome.runtime.sendMessage({action:'progress'})
  if(r?.text){$('status').textContent='最近任务 · '+r.text;$('status').classList.toggle('busy',!/^完成|^失败/.test(r.text))}
 }
}
progress();setInterval(progress,3000)
