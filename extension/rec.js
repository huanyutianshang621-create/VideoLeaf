const publish=state=>chrome.runtime.sendMessage({target:'worker',state})
let recorder
async function start({streamId,tab,offset,screen}){
 const stream=await navigator.mediaDevices.getUserMedia({video:screen?{mandatory:{chromeMediaSource:'tab',chromeMediaSourceId:streamId,maxFrameRate:3,maxWidth:1600,maxHeight:1000}}:false,audio:{mandatory:{chromeMediaSource:'tab',chromeMediaSourceId:streamId}}})
 const ctx=new AudioContext()
 ctx.createMediaStreamSource(stream).connect(ctx.destination)
 const parts=[]
 const rec=recorder=new MediaRecorder(stream,{mimeType:screen?'video/webm;codecs=vp8,opus':'audio/webm;codecs=opus',videoBitsPerSecond:750000,audioBitsPerSecond:64000})
 rec.ondataavailable=e=>parts.push(e.data)
 rec.onstop=async()=>{
  stream.getTracks().forEach(t=>t.stop());ctx.close()
  await publish({recording:false,message:'正在传输录音…'})
  const blob=new Blob(parts,{type:screen?'video/webm':'audio/webm'})
  const meta={title:tab.title.slice(0,120)+'.webm',url:tab.url,offset,screen}
  try{
   const r=await fetch('http://127.0.0.1:18763/upload',{method:'POST',headers:{'X-Leaf':'1','X-File':encodeURIComponent(JSON.stringify(meta))},body:blob})
   if(!r.ok)throw Error()
   await publish({lastId:await r.json(),message:'录音已送入知识库。'})
  }catch{
   const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='VideoLeaf.webm';a.click()
   await publish({message:'连接中断，已尝试下载录音，请手动导入。'})
  }
 }
 rec.start(3000);await publish({recording:true,message:screen?'正在录制标签页画面及声音…':'正在录制声音…'})
}
chrome.runtime.onMessage.addListener((m,s,reply)=>{
 if(m.target!=='rec')return
 if(m.stop){if(recorder?.state==='recording')recorder.stop();else publish({recording:false});reply({});return}
 start(m).then(()=>reply({})).catch(e=>reply({error:e.message}));return true
})

