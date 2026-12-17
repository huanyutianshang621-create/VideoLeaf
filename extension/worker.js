async function post(path,obj={}){
 let r=await fetch('http://127.0.0.1:18763/'+path,{method:'POST',headers:{'X-Leaf':'1'},body:JSON.stringify(obj)})
 if(!r.ok)throw Error('本地服务拒绝请求 '+r.status)
 return r.json()
}
async function capture(){
 const video=[...document.querySelectorAll('video,audio')].filter(v=>v.getBoundingClientRect().bottom>0&&v.getBoundingClientRect().top<innerHeight).sort((a,b)=>Number(b.readyState>=2)-Number(a.readyState>=2)||Number(a.paused)-Number(b.paused)||b.clientWidth-a.clientWidth)[0]
 if(!video)return {}
 if(/扫码登录|验证码登录|登录后免费畅享|当前网络存在风险/.test(document.body.innerText)&&document.querySelector('[role=dialog], [class*=login-mask], [class*=login-modal]'))return {blocked:true}
 let track=Array.from(video.textTracks).find(x=>['captions','subtitles'].includes(x.kind))
 const offset=Math.floor(video.currentTime||0)
 if(!track)return {offset,ready:video.readyState>=2&&video.videoWidth>0}
 const old=track.mode
 if(old==='disabled'){track.mode='hidden';await new Promise(r=>setTimeout(r,700))}
 let cues=Array.from(track.cues||[])
 track.mode=old
 const stamp=t=>new Date(t*1000).toISOString().slice(11,23)
 return {ready:video.readyState>=2&&video.videoWidth>0,text:cues.map(c=>stamp(c.startTime)+' --> '+stamp(c.endTime)+'\n'+c.text).join('\n\n'),offset}
}
async function handle({action,tab}){
 if(action==='progress'){const {lastId}=await chrome.storage.local.get('lastId');return lastId?await post('status',{id:lastId}):''}
 if(action==='open'){await post('open');return '已打开'}
 let {recording}=await chrome.storage.local.get('recording')
 if(['record','screen'].includes(action)&&recording){
  await chrome.runtime.sendMessage({target:'rec',stop:true});return '正在保存…'
 }
 if(!/^https?:/.test(tab.url))throw Error('请在网页视频上使用')
 await post('status')
 let info={}
 try{info=(await chrome.scripting.executeScript({target:{tabId:tab.id},func:capture}))[0].result||{}}catch{}
 if(info.blocked){await chrome.storage.local.remove('lastId');return '登录提示遮挡了画面，请先确认视频可正常观看。'}
 if(action==='add'){
  if(!info.text&&/(^|\.)(douyin\.com|xiaohongshu\.com|xhslink\.com|rednote\.com)$/.test(new URL(tab.url).hostname)){
   await chrome.storage.local.remove('lastId')
   return '当前没有标准字幕，请暂停并回到起点，点下方录制按钮，再播放。'
  }
  let id=await post('add',{url:tab.url,title:tab.title,text:info.text})
  await chrome.storage.local.set({lastId:id})
  return (info.text?'字幕':'链接')+'已送入知识库，打开查看进度。'
 }
 if(/(^|\.)(douyin\.com|xiaohongshu\.com|rednote\.com|xhslink\.com)$/.test(new URL(tab.url).hostname)&&!info.ready&&!info.text){
  await chrome.storage.local.remove('lastId')
  return '没有检测到已加载的视频，请确认网页能正常播放，等待画面出现后再试。'
 }
 if(!(await chrome.runtime.getContexts({contextTypes:['OFFSCREEN_DOCUMENT']})).length)
  await chrome.offscreen.createDocument({url:'rec.html',reasons:['USER_MEDIA'],justification:'录制用户选定的当前标签页音频，供本机语音识别'})
 const streamId=await chrome.tabCapture.getMediaStreamId({targetTabId:tab.id})
 const result=await chrome.runtime.sendMessage({target:'rec',streamId,tab,screen:action==='screen',offset:info.offset||0})
 if(result?.error)throw Error(result.error)
 return '正在录制，可关闭弹窗。'
}
chrome.runtime.onMessage.addListener((msg,sender,reply)=>{
 if(!msg.action)return
 handle(msg).then(text=>reply({text})).catch(e=>reply({error:e.message==='Failed to fetch'?'请先启动桌面端':e.message}))
 return true
})
chrome.storage.onChanged.addListener(c=>{if(c.recording)chrome.action.setBadgeText({text:c.recording.newValue?'REC':''})})
chrome.runtime.onStartup.addListener(()=>chrome.storage.local.set({recording:false,message:''}))
chrome.runtime.onMessage.addListener((m,s,reply)=>{
 if(m.target==='worker'&&s.url===chrome.runtime.getURL('rec.html')){
  chrome.storage.local.set(m.state).then(()=>reply(true))
  return true
 }
})
