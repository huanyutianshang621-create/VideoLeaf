import engine as e
import study,books,importers,hashlib
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import os,sys,json,urllib.parse as u,re,subprocess,webbrowser,shutil,threading,time
from pathlib import Path
PORT=int(os.getenv('LEAF_PORT', '18763'))
HOST=f'127.0.0.1:{PORT}'
ORIGIN='http://'+HOST
EXT='chrome-extension://lgggnmoaofcgfjfgbbnbfpdpfogalcjk'
def launch():
    candidates=[]
    for base in (os.environ.get('ProgramFiles(x86)'),os.environ.get('ProgramFiles')):
        if base:candidates.append(Path(base)/'Microsoft/Edge/Application/msedge.exe')
    if os.environ.get('LOCALAPPDATA'):candidates.append(Path(os.environ['LOCALAPPDATA'])/'Microsoft/Edge/Application/msedge.exe')
    for edge in candidates:
        if edge.exists():
            subprocess.Popen([edge,'--app='+ORIGIN,'--window-size=1340,880'])
            return
    webbrowser.open(ORIGIN)
def browser():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:chrome=pw.chromium.executable_path
    subprocess.Popen([chrome,'--no-first-run','--no-default-browser-check','--user-data-dir='+str(e.ROOT/'browser-profile'),'--load-extension='+str(e.ROOT/'extension'),ORIGIN])
def snapshot():
    return dict(review=study.due(),settings=e.settings,haskey=bool(e.KEY),items=books.listing(),folder=str(e.ROOT/'extension'))
class Server(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send(self,obj,status=200,mime='application/json; charset=utf-8'):
        raw=obj if isinstance(obj,bytes) else json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(raw)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers()
        self.wfile.write(raw)
    def do_GET(self):
        p=u.urlsplit(self.path).path
        if self.headers.get('Host')!=HOST:return self.send({},403)
        if p in ('/','/app.js','/books.js','/study.js','/lesson.js','/style.css'):
            f=e.ROOT/'ui'/('index.html' if p=='/' else p[1:])
            return self.send(f.read_bytes(),200,{'/':'text/html','/books.js':'text/javascript','/app.js':'text/javascript','/study.js':'text/javascript','/lesson.js':'text/javascript','/style.css':'text/css'}[p]+'; charset=utf-8')
        if re.fullmatch(r'/[a-f0-9]{20}-[0-9]+\.jpg',p) and (e.DATA/p[1:]).is_file():return self.send((e.DATA/p[1:]).read_bytes(),200,'image/jpeg')
        self.send({},404)
    def do_POST(self):
        origin=self.headers.get('Origin')
        if self.headers.get('Host')!=HOST or self.headers.get('X-Leaf')!='1' or origin not in (ORIGIN,EXT):return self.send({},403)
        if origin==EXT and self.path not in ('/add','/upload','/open','/status'):return self.send({},403)
        try:
            length=int(self.headers['Content-Length'])
            if self.path=='/upload':
                meta=json.loads(u.unquote(self.headers['X-File']))
                ext=Path(meta['title']).suffix.lower()
                if ext not in importers.MEDIA|importers.DOCS:raise ValueError('不支持此文件类型')
                if length<=0 or length>(128*1024**2 if ext in importers.DOCS else 8*1024**3):raise ValueError('文件为空或过大，文档上限 128 MB，音视频上限 8 GB')
                file=e.DATA/(e.secrets.token_hex(12)+ext)
                digest=hashlib.sha256()
                try:
                    with file.open('wb') as f:
                        while length:
                            b=self.rfile.read(min(length,1024**2))
                            if not b:raise ValueError('传输中断')
                            length-=len(b)
                            f.write(b)
                            digest.update(b)
                    source=dict(title=meta['title'],url=meta.get('url',''),offset=meta.get('offset',0),screen=meta.get('screen',False),upload=True,kind=importers.kind(ext),digest=digest.hexdigest())
                    if origin!=EXT:source.update(parent=meta.get('parent'),bookTitle=meta.get('bookTitle',''))
                    new=e.submit(source,file)
                except Exception:
                    file.unlink(missing_ok=True)
                    raise
                return self.send(new)
            if length>16000000:raise ValueError('文本过长')
            d=json.loads(self.rfile.read(length))
            id=d.get('id','')
            if self.path=='/add':
                keys=['url','title','text'] if origin==EXT else ['url','title','text','parent','bookTitle']
                return self.send(e.submit({k:d.get(k,'') for k in keys}))
            if self.path=='/manage':
                books.manage(id,d)
                return self.send(True)
            if self.path=='/open':launch();return self.send(True)
            if self.path=='/status':return self.send(e.get(id)['state'] if id else True)
            if self.path=='/list':return self.send(snapshot())
            if self.path=='/search':
                return self.send([x['id'] for x in e.db("select n.id from notes n join books b on n.book=b.id where instr(lower(b.title||n.title||tags||body||memo||lesson||ocr||transcript),lower(?))>0",(d['q'],))])
            if self.path=='/readBook':
                key=e.get(id)['book']
                info=next(b for b in books.listing() if b['id']==key)
                rows={n['id']:n for n in e.db('select id,body,lesson,memo from notes where book=?',(key,))}
                return self.send([dict(id=x['id'],kind=x['kind'],title=x['title'],state=x['state'],memo=rows[x['id']]['memo'],parts=study.split(rows[x['id']]['lesson'] or rows[x['id']]['body'])) for x in info['chapters'] if x['id'] in rows])
            if self.path=='/get':
                n=e.get(id)
                return self.send(n|dict(parts=study.lesson(n)))
            if self.path=='/card':return self.send(study.card())
            if self.path=='/rate':return self.send(study.rate(d['cid'],d['grade'],d['due']))
            if self.path=='/check':return self.send(study.check(id,d['claim'],d.get('query','')))
            if self.path=='/ocr':
                import vision,asyncio
                n=e.get(id)
                frames=[(t,e.DATA/f'{id}-{t}.jpg') for t in json.loads(n['frames'])]
                if not frames:raise ValueError('没有保存的画面，请重新导入视频或使用画面录制')
                result=asyncio.run(vision.read(frames))
                e.update(id,ocr=json.dumps(result,ensure_ascii=False),ocr_error='')
                return self.send(result)
            if self.path=='/retry':return self.send(e.submit(e.get(id),retry=id))
            if self.path=='/ask':return self.send(e.POOL.submit(e.ask,d['ids'],d['q']).result())
            if self.path=='/save':
                n=e.get(id)
                e.update(id,**{k:d[k] for k in ('title','memo','tags','body','lesson') if k in d})
                if 'body' in d or 'lesson' in d:study.sync(id)
            elif self.path=='/delete':books.remove(id,d.get('whole',False))
            elif self.path=='/settings':
                if d.get('key') or d.get('clear') or e.settings['endpoint']!=d['endpoint']:e.KEY=d.get('key','')
                e.settings.update({k:d[k] for k in e.defaults if k in d})
                e.config.write_text(json.dumps(e.settings),'utf8')
            elif self.path=='/browser':browser()
            elif self.path=='/folder':os.startfile(str(e.ROOT/'extension'))
            elif self.path=='/exit':threading.Thread(target=self.server.shutdown).start()
            else:return self.send({},404)
            self.send(True)
        except Exception as ex:self.send(dict(error=str(ex)),400)
if __name__=='__main__':
    import msvcrt
    guard=(e.DATA/f'server-{PORT}.lock').open('a+b')
    try:
        msvcrt.locking(guard.fileno(),msvcrt.LK_NBLCK,1)
        server=ThreadingHTTPServer(('127.0.0.1',PORT),Server)
    except OSError:
        if '--browser' in sys.argv:browser()
        elif '--silent' not in sys.argv and not os.getenv('LEAF_SILENT'):launch()
        sys.exit()
    study.init()
    books.init()
    e.db("update notes set state='失败 · 上次任务中断，请重试或重新导入' where state!='完成' and state not like '失败%'")
    if '--browser' in sys.argv:browser()
    elif '--silent' not in sys.argv and not os.getenv('LEAF_SILENT'):launch()
    try:server.serve_forever()
    finally:server.server_close()
