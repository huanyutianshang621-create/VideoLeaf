import re,asyncio,zipfile
from pathlib import Path

TEXT={'.txt','.md','.markdown','.srt','.vtt'}
DOCS=TEXT|{'.docx','.pptx','.pdf'}
MEDIA=set('.mp3 .wav .m4a .mp4 .webm .mkv .avi .mov .flac .ogg .aac .m4v .opus'.split())
def kind(ext):
    if ext in ('.srt','.vtt'):return '字幕'
    if ext in DOCS:return '文档'
    return '视频文件' if ext in ('.mp4','.webm','.mkv','.avi','.mov','.m4v') else '音频文件'

def decode(path):
    raw=path.read_bytes()
    if raw.startswith((b'\xff\xfe',b'\xfe\xff')):return raw.decode('utf16')
    try:return raw.decode('utf-8-sig')
    except UnicodeDecodeError:return raw.decode('gb18030')

def pages(path,tmp,progress):
    ext=path.suffix.lower()
    if ext in ('.pptx','.docx'):
        with zipfile.ZipFile(path) as z:
            if sum(f.file_size for f in z.infolist())>400*1024**2:raise ValueError('解压后文件过大，请拆分')
    if ext=='.docx':
        from docx import Document
        from docx.table import Table
        for item in Document(path).iter_inner_content():
            if isinstance(item,Table):
                for row in item.rows:yield ' | '.join(c.text for c in row.cells)
            else:yield item.text
    elif ext=='.pptx':
        from pptx import Presentation
        from pptx.enum.shapes import MSO_SHAPE_TYPE
        def texts(shapes):
            for shape in shapes:
                if shape.shape_type==MSO_SHAPE_TYPE.GROUP:yield from texts(shape.shapes)
                elif shape.has_text_frame:yield shape.text
                elif shape.has_table:
                    for row in shape.table.rows:yield ' | '.join(c.text for c in row.cells)
        for i,slide in enumerate(Presentation(path).slides,1):
            value='\n'.join(texts(slide.shapes)).strip()
            if value:yield f'【幻灯片 {i}】'+value
    elif ext=='.pdf':
        import pypdfium2 as pdf,vision
        doc=pdf.PdfDocument(str(path))
        try:
            for i in range(len(doc)):
                progress(f'提取 PDF {i+1}/{len(doc)}')
                page=doc[i]
                try:
                    txt=page.get_textpage()
                    value=txt.get_text_bounded().strip()
                    txt.close()
                    if not value:
                        progress(f'扫描页 OCR {i+1}/{len(doc)}')
                        shot=tmp/'page.png'
                        page.render(scale=min(3,2200/max(page.get_size()))).to_pil().save(shot)
                        value=' '.join(x[1] for x in asyncio.run(vision.read([(i,shot)],limit=30000)))
                    if value:yield f'【第 {i+1} 页】'+value
                finally:page.close()
        finally:doc.close()
    else:yield decode(path)

def extract(path,tmp,progress):
    import engine as e
    if path.suffix.lower() in ('.srt','.vtt'):return e.segments(decode(path))
    result=[]
    for paragraph in pages(path,tmp,progress):
        for line in paragraph.splitlines():
            for part in re.findall(r'.{1,420}',line.strip()):
                result.append([0,part])
    if not result:raise ValueError('未提取到文字。图片型 Word 或课件请先导出 PDF 再导入。')
    return result

