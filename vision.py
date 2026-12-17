import asyncio,re,json,subprocess as sp
from difflib import SequenceMatcher
async def read(frames,limit=900):
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.graphics.imaging import BitmapDecoder
    from winrt.windows.storage import StorageFile
    engine=OcrEngine.try_create_from_user_profile_languages()
    if not engine:raise RuntimeError('系统缺少 OCR 语言包')
    result=[]
    for t,f in frames:
        file=await StorageFile.get_file_from_path_async(str(f.resolve()))
        stream=await file.open_read_async()
        try:
            decoder=await BitmapDecoder.create_async(stream)
            image=await decoder.get_software_bitmap_async()
            try:raw=(await engine.recognize_async(image)).text
            finally:image.close()
        finally:stream.close()
        text=re.sub(r'(?<=[\u3400-\u9fff])\s+(?=[\u3400-\u9fff])','',raw).strip()
        if re.search('扫码登录|验证码登录|手机号登录|登录后免费|当前网络存在风险|安全限制',text):continue
        if text and not any(SequenceMatcher(None,text,x[1]).ratio()>.92 for x in result[-3:]):
            result.append([t,text[:limit]])
    return result

def scan(e,id,path,offset,tmp):
    cmd=[e.R/'ffmpeg.exe','-nostdin','-protocol_whitelist','file,pipe','-i',path]
    probe=sp.run(cmd,stdin=sp.DEVNULL,capture_output=True,creationflags=sp.CREATE_NO_WINDOW,timeout=20).stderr.decode('utf8','replace')
    if 'Video:' not in probe:return []
    dur=re.search(r'Duration: (\d+):(\d+):([\d.]+)',probe)
    seconds=sum(float(x)*s for x,s in zip(dur.groups(),[3600,60,1])) if dur else 0
    if not seconds and path.suffix.lower()=='.webm' and path.parent!=tmp:
        try:
            remux=tmp/'timed.mkv'
            e.run(cmd+['-v','error','-map','0:v:0','-c','copy',remux],180)
            return scan(e,id,remux,offset,tmp)
        except Exception:pass
    frames=[]
    if seconds:
        times=sorted({int((i+.5)*seconds/n) for n in [min(36,max(3,int(seconds/8)))] for i in range(n)})
        for pos,sec in enumerate(times):
            e.update(id,state=f'提取画面 {pos+1}/{len(times)}')
            dest=e.DATA/f'{id}-{sec+offset}.jpg'
            try:e.run(cmd[:-2]+['-ss',sec]+cmd[-2:]+['-v','error','-y','-frames:v','1','-vf',r'scale=min(1440\,iw):-2','-q:v','3',dest],35)
            except Exception:continue
            if dest.exists():frames.append((sec+offset,dest))
    else:
        e.update(id,state='提取录制画面')
        e.run(cmd+['-v','error','-vf',r'fps=1/4:start_time=0,scale=min(1440\,iw):-2','-frames:v',36,tmp/'shot%03d.jpg'],240)
        files=sorted(tmp.glob('shot*.jpg'))
        if not files:
            e.run(cmd+['-v','error','-frames:v',1,tmp/'first.jpg'],40)
            files=list(tmp.glob('first.jpg'))
        for i,f in enumerate(files):
            sec=offset+i*4
            dest=e.DATA/f'{id}-{sec}.jpg'
            e.shutil.copyfile(f,dest)
            frames.append((sec,dest))
    e.update(id,frames=json.dumps([t for t,_ in frames]),state='本地画面 OCR')
    return asyncio.run(read(frames))
