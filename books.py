"""A book groups independently processed chapters. Chapter IDs never change."""
import hashlib,re,sqlite3,time,urllib.parse as url
import engine as e

def connection():
    c=sqlite3.connect(e.DATA/'leaf.db',timeout=15)
    c.row_factory=sqlite3.Row
    return c

def init():
    with connection() as c:
        c.execute('begin immediate')
        c.execute("create table if not exists books(id text primary key,title text default '',manual integer default 0)")
        columns={x['name'] for x in c.execute('pragma table_info(notes)')}
        for field,decl in [('book',"text default ''"),('pos','integer default 1'),('kind',"text default ''"),('signature',"text default ''")]:
            if field not in columns:c.execute('alter table notes add column '+field+' '+decl)
        c.execute('create index if not exists chapters on notes(book,pos)')
        for n in c.execute("select id,title,url,transcript from notes where book=''").fetchall():
            k='视频链接' if n['url'] else '本地资料'
            c.execute('insert or ignore into books(id) values(?)',(n['id'],))
            c.execute('update notes set book=id,kind=?,signature=? where id=?',(k,signature(n['url']) if n['url'] else '',n['id']))

def signature(link):
    u=url.urlsplit(link)
    if u.scheme not in ('http','https') or not u.hostname:raise ValueError('请检查链接地址')
    host=u.hostname.lower()
    params=url.parse_qs(u.query)
    if host.endswith('.bilibili.com') or host=='bilibili.com':
        return 'bili:'+u.path.rstrip('/')+'?p='+params.get('p',['1'])[0]
    if host in ('www.youtube.com','youtube.com','m.youtube.com','youtu.be'):
        key=u.path.strip('/') if host=='youtu.be' else params.get('v',[''])[0]
        if key:return 'youtube:'+key
    return 'url:'+link.strip()

def number(n):
    p=url.parse_qs(url.urlsplit(n['url']).query).get('p',[''])[0]
    if re.fullmatch(r'\d{1,6}',p):return int(p)
    if 'bilibili.com/video/' in n['url'] and not re.search(r'(?i)(?:^|[\W_])p\d+|第\d+[集节讲章]',n['title']):return 1
    raw=n['title']
    if raw.startswith(('http://','https://')):
        raw=url.unquote(url.urlsplit(n['url']).path.rsplit('/',1)[-1])
    if not re.search(r'\d|第[零〇一二三四五六七八九十百两]',raw):return None
    m=re.search(r'(?i)(?:第\s*|(?:^|[\W_])(?:p|ch(?:apter)?|lesson|part|lecture)\s*|^)\s*([0-9]{1,5}|[零〇一二三四五六七八九十百两]+)(?=[章讲节课集部回篇\W_]|$|[\u4e00-\u9fff])',raw)
    if not m:return None
    s=m[1]
    if s.isdigit():return int(s)
    total=v=0
    for ch in s.replace('〇','零').replace('两','二'):
        if ch in '十百':
            total+=(v or 1)*(10 if ch=='十' else 100)
            v=0
        else:v=v*10+'零一二三四五六七八九'.index(ch)
    return total+v

def ordered(chapters,manual):
    if manual:return chapters
    numbered=[(number(n),n) for n in chapters]
    # Unknown numbers retain their import positions.
    seq=iter(sorted([x for x in numbered if x[0] is not None],key=lambda x:x[0]))
    return [next(seq)[1] if i is not None else n for i,n in numbered]

def insert(id,data,path):
    link=data.get('url','').strip()
    text=data.get('text','').strip()
    if not (link or text or path):raise ValueError('未提供可整理的资料')
    sig=signature(link) if link else 'text:'+hashlib.sha256(text.encode()).hexdigest()
    if path:sig='file:'+data['digest']
    kind=data.get('kind') or ('视频链接' if link else '文字笔记')
    title=(data.get('title') or link or text[:30] or '未命名资料')[:180]
    with connection() as c:
        c.execute('begin immediate')
        parent=data.get('parent')
        book=id
        if parent:
            n=c.execute('select book from notes where id=?',(parent,)).fetchone()
            if not n:raise ValueError('目标笔记已不存在')
            book=n[0]
            parent_note=c.execute('select title,lesson from notes where id=?',(parent,)).fetchone()
            course=re.search(r'## 课程标题\s*\n([^\n]+)',parent_note['lesson'])
            initial=course[1] if course else parent_note['title']
            if not initial.startswith(('https://','http://')):
                c.execute("update books set title=? where id=? and title=''",(initial,book))
            other=c.execute('select title from notes where book=? and signature=?',(book,sig)).fetchone()
            if other:raise ValueError('已跳过重复资料「'+other[0][:48]+'」')
        else:c.execute('insert into books(id,title) values(?,?)',(book,data.get('bookTitle','').strip()[:120]))
        pos=c.execute('select coalesce(max(pos),0)+1 from notes where book=?',(book,)).fetchone()[0]
        c.execute('insert into notes(id,title,url,created,state,book,pos,kind,signature) values(?,?,?,?,?,?,?,?,?)',(id,title,link,time.time_ns()//1000000,'排队中',book,pos,kind,sig))

def listing():
    groups={}
    rows=e.db("""select n.id,n.book,n.title,n.kind,n.url,n.created,n.state,n.tags,n.engine,n.pos,
      b.title as bookTitle,b.manual,substr(n.lesson,1,200) as intro,
      (select count(*) from cards where note=n.id and active=1) as units
      from notes n join books b on n.book=b.id order by n.pos,n.created""")
    for n in rows:
        m=re.search(r'## 课程标题\s*\n([^\n]+)',n.pop('intro'))
        if m:n['title']=m[1]
        groups.setdefault(n['book'],[]).append(n)
    result=[]
    for book,children in groups.items():
        ch=ordered(children,children[0]['manual'])
        ready=[n for n in ch if n['state']=='完成']
        active=[n for n in ch if not n['state'].startswith(('完成','失败'))]
        first=(ready or ch)[0]
        title=first['bookTitle'] or (ch[0]['title'] if len(ch)>1 else first['title'])
        status=active[0]['state'] if active else '完成' if ready else '失败'
        result.append(dict(id=book,title=title,created=min(n['created'] for n in ch),updated=max(n['created'] for n in ch),
            state=status,tags=first['tags'],url=first['url'],engine=first['engine'],manual=first['manual'],
            chapters=ch,ready=len(ready),failed=len(ch)-len(ready)-len(active),units=sum(n['units'] for n in ch)))
    return sorted(result,key=lambda x:x['updated'],reverse=True)

def manage(id,d):
    with connection() as c:
        c.execute('begin immediate')
        book=c.execute('select book from notes where id=?',(id,)).fetchone()[0]
        if 'name' in d:
            name=d['name'].strip()
            if not name:raise ValueError('请输入笔记名称')
            c.execute('update books set title=? where id=?',(name[:120],book))
        if 'order' in d:
            ids=d['order']
            if ids is not None:
                old=[x[0] for x in c.execute('select id from notes where book=?',(book,))]
                if sorted(ids)!=sorted(old):raise ValueError('章节发生变化，请关闭后重新排序')
                c.executemany('update notes set pos=? where id=?',enumerate(ids,1))
            c.execute('update books set manual=? where id=?',(int(ids is not None),book))

def remove(id,whole=False):
    with connection() as c:
        c.execute('begin immediate')
        book=c.execute('select book from notes where id=?',(id,)).fetchone()[0]
        rows=c.execute('select id,state from notes where book=?' if whole else 'select id,state from notes where id=?',(book if whole else id,)).fetchall()
        if any(not n['state'].startswith(('完成','失败')) for n in rows):raise ValueError('请等待处理结束')
        for n in rows:
            c.execute('delete from cards where note=?',(n['id'],))
            c.execute('delete from notes where id=?',(n['id'],))
        c.execute('delete from books where id=? and not exists(select 1 from notes where book=?)',(book,book))
    for n in rows:
        for path in e.DATA.glob(n['id']+'-*.jpg'):path.unlink(missing_ok=True)

