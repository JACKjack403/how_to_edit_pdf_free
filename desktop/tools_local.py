"""Local adapters for BentoPDF tools. See desktop/README.md for source mapping."""
import base64, io, math, os, re, tempfile, zipfile, difflib, functools
from pathlib import Path
import pymupdf as pdf
import numpy as np
import cv2

def require(test, msg):
    if not test:
        raise ValueError(msg)

def opened(data):
    doc = pdf.open(stream=data, filetype='pdf')
    require(not doc.needs_pass and len(doc), '请先在编辑器中打开并解锁有效的 PDF。')
    return doc

def render(page, edge, gray=False):
    z = edge / max(page.rect.width, page.rect.height)
    pix = page.get_pixmap(matrix=pdf.Matrix(z,z), colorspace=pdf.csGRAY if gray else pdf.csRGB, alpha=False)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height,pix.width,pix.n)
    return a[:,:,0] if gray else cv2.cvtColor(a, cv2.COLOR_RGB2BGR)

def thumb(image, width=200):
    ratio = min(width/image.shape[1], 1)
    small = cv2.resize(image, None, fx=ratio, fy=ratio, interpolation=cv2.INTER_AREA)
    return 'data:image/jpeg;base64,'+base64.b64encode(cv2.imencode('.jpg',small)[1]).decode()

@functools.lru_cache(1)
def system_fonts():
    from fontTools.ttLib import TTFont
    import struct
    roots=[Path(os.environ['WINDIR'])/'Fonts',Path(os.environ['LOCALAPPDATA'])/'Microsoft/Windows/Fonts']
    catalog=[]
    for root in roots:
        if not root.exists(): continue
        for p in sorted(root.iterdir()):
            if p.suffix.lower() not in ('.ttf','.otf','.ttc','.otc'): continue
            try:
                with p.open('rb') as h:
                    header=h.read(12)
                count=struct.unpack('>I',header[8:])[0] if header[:4]==b'ttcf' else 1
                for i in range(min(count,128)):
                    with TTFont(p,fontNumber=i,lazy=True) as f:
                        if 'OS/2' in f and f['OS/2'].fsType & 0x202: continue
                        names=f['name']
                        label=names.getName(4,3,1,2052) or names.getName(4,3,10,2052)
                        name=label.toUnicode() if label else names.getDebugName(4)
                        if name: catalog.append((name,p,i))
            except Exception:
                continue
    return sorted(catalog,key=lambda v:v[0].casefold())

def font_bytes(index):
    from fontTools.ttLib import TTFont
    fonts=system_fonts()
    require(0<=index<len(fonts),'字体已失效，请重新选择。')
    name,path,i=fonts[index]
    if path.suffix.lower() in ('.ttf','.otf'): return path.read_bytes()
    with TTFont(path,fontNumber=i) as face:
        buf=io.BytesIO()
        face.save(buf)
        return buf.getvalue()

def blank_pages(doc,threshold):
    # BentoPDF remove-blank-pages-page.ts: mean brightness below 240.
    hits=[]
    for page in doc:
        a=render(page,960)
        ratio=100*np.mean(a.sum(axis=2,dtype=np.uint16)<720)
        if ratio<=threshold and not page.get_text().strip() and not page.first_widget and not page.first_annot and not page.get_links():
            hits.append(dict(page=page.number+1,ink=round(ratio,4),preview=thumb(a,170),
                 safe=bool(not ratio and not page.get_text().strip() and not page.first_widget and not page.first_annot and not page.get_links())))
    return hits

def signature(page):
    gray=render(page,128,True)
    text=' '.join(page.get_text().split())
    return text[:3000],cv2.resize(gray,(48,48),interpolation=cv2.INTER_AREA)

def pair_pages(a,b):
    # Sequence alignment allows an inserted page without shifting all later pairs.
    left=[signature(p) for p in a]
    right=[signature(p) for p in b]
    # Port of BentoPDF src/js/compare/engine/pair-pages.ts (AGPL-3.0).
    # Keep the .8 insertion cost, with image signatures and Chinese tokenization.
    if len(a)*len(b)>250000:
        keys=lambda seq:[t or im.tobytes() for t,im in seq]
        for _,i,j,k,l in difflib.SequenceMatcher(None,keys(left),keys(right),autojunk=False).get_opcodes():
            for n in range(max(j-i,l-k)):
                yield (i+n if i+n<j else None,k+n if k+n<l else None)
        return
    def tokens(text):
        return set(re.findall(r'[\u3400-\u9fff]|[a-z0-9]+|[^\s\w]',text.casefold())) or set(text.split())
    lt=[tokens(t) for t,_ in left]
    rt=[tokens(t) for t,_ in right]
    prev=[i*.8 for i in range(len(right)+1)]
    moves=np.zeros((len(left)+1,len(right)+1),np.uint8)
    for i,row in enumerate(lt,1):
        curr=[i*.8]
        for j,col in enumerate(rt,1):
            if not row and not col:
                similarity=1 if np.array_equal(left[i-1][1],right[j-1][1]) else (.7 if i==j else .35)
            elif not row or not col: similarity=.08
            else:
                shared=len(row&col)
                similarity=min(1,shared/(len(row)+len(col)-shared)+(.1 if i==j else 0))
            costs=(prev[j-1]+1-similarity,prev[j]+.8,curr[-1]+.8)
            curr.append(min(costs))
            moves[i,j]=costs.index(curr[-1])
        prev=curr
    pairs=[]
    i,j=len(left),len(right)
    while i or j:
        if i and j and moves[i,j]==0:
            i-=1;j-=1
            pairs.append((i,j))
        elif i and (not j or moves[i,j]==1):
            i-=1
            pairs.append((i,None))
        else:
            j-=1
            pairs.append((None,j))
    yield from reversed(pairs)

def compare(a,b):
    result=pdf.open()
    changed=added=removed=0
    for i,j in pair_pages(a,b):
        pa=a[i] if i is not None else None
        pb=b[j] if j is not None else None
        def canvas(p):
            dst=np.full((1200,960,3),255,np.uint8)
            if p is not None:
                src=render(p,1100)
                if src.shape[1]>940: src=cv2.resize(src,(940,max(1,int(940*src.shape[0]/src.shape[1]))))
                dst[:src.shape[0],:src.shape[1]]=src
            return dst
        x,y=canvas(pa),canvas(pb)
        mask=np.max(cv2.absdiff(x,y),axis=2)>28
        if pa is None: state='新增'; added+=1
        elif pb is None: state='删除'; removed+=1
        elif mask.any() or pa.rect!=pb.rect or pa.get_text().split()!=pb.get_text().split():
            state='有变化'; changed+=1
        else: state='相同'
        region=cv2.dilate(mask.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
        out=result.new_page(width=1000,height=650)
        for idx,(image,page,number,tint) in enumerate([(x,pa,i,(45,60,245)),(y,pb,j,(65,190,10))]):
            if page is None: continue
            image[region]=image[region]*.64+np.array(tint)*.36
            col=idx*500
            out.insert_text((col+16,24),('当前文档' if not idx else '对比文档')+f'   {number+1}    ·    '+state, fontname='china-s',fontsize=13)
            out.insert_image(pdf.Rect(col+10,37,col+490,637),stream=cv2.imencode('.jpg',image,[1,90])[1].tobytes())
        out.draw_line((500,0),(500,650),color=(.74,.78,.82))
    summary=f'变化 {changed} 页，新增 {added} 页，删除 {removed} 页，共比对 {len(result)} 组。红色为当前文档差异，绿色为对比文档差异。'
    return result.tobytes(garbage=3,deflate=True),summary

def extract_images(doc,others=()):
    stream=io.BytesIO()
    count=0
    with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as z:
        def add_file(doc,prefix):
            nonlocal count
            seen=set()
            for page in doc:
                for item in page.get_images(full=True):
                    xref,smask=item[:2]
                    if xref in seen or not xref: continue
                    seen.add(xref)
                    img=doc.extract_image(xref)
                    if not img: continue
                    ext,data=img['ext'],img['image']
                    if smask:
                        try:
                            src=pdf.Pixmap(doc,xref)
                            if src.colorspace.n>3: src=pdf.Pixmap(pdf.csRGB,src)
                            data=pdf.Pixmap(src,pdf.Pixmap(doc,smask)).tobytes('png')
                            ext='png'
                        except RuntimeError: pass
                    count+=1
                    z.writestr(prefix+f'page-{page.number+1:04d}-image-{count:04d}.{ext}',data)
                for block in page.get_text('dict',flags=pdf.TEXT_PRESERVE_IMAGES)['blocks'] if not page.get_images() else []:
                    if block.get('image'):
                        count+=1
                        z.writestr(prefix+f'page-{page.number+1:04d}-image-{count:04d}.'+block['ext'],block['image'])
        add_file(doc,'001/' if others else '')
        for idx,extra in enumerate(others,2):
            with opened(extra) as extra_doc:
                add_file(extra_doc,f'{idx:03d}/')
    require(count,'没有检测到内嵌位图。文字和矢量图不会被当成图片。')
    return stream.getvalue(),f'已从 {1+len(others)} 份 PDF 提取 {count} 张图片。每份文档内的共用图片仅保存一次。'

def excel(doc):
    from openpyxl import Workbook
    from openpyxl.styles import Font,PatternFill,Alignment
    from openpyxl.utils import get_column_letter
    wb=Workbook()
    wb.remove(wb.active)
    for page in doc:
        tables=page.find_tables().tables
        if not tables:
            tables=page.find_tables(strategy='text',min_words_vertical=3,min_words_horizontal=2).tables
        for index,t in enumerate(tables):
            rows=[r for r in t.extract() if any(r)]
            if len(rows)<2 or t.col_count<2: continue
            sheet=wb.create_sheet(f'第{page.number+1}页-表{index+1}')
            sheet.freeze_panes='A2'
            for y,row in enumerate(rows,1):
                for x,text in enumerate(row,1):
                    value=''.join(c for c in (text or '') if c in '\r\n\t' or ord(c)>=32)
                    cell=sheet.cell(y,x,value)
                    cell.data_type='s'
                    cell.alignment=Alignment(wrap_text=True,vertical='center')
                    if y==1:
                        cell.fill=PatternFill('solid',fgColor='165989')
                        cell.font=Font(bold=True,color='FFFFFF')
                    col=sheet.column_dimensions[get_column_letter(x)]
                    col.width=max(col.width,min(55,2*len(value)+3))
    require(wb.sheetnames,'未找到可提取的文字表格。请先对扫描件运行 OCR，或检查表头及行列是否清晰。')
    buf=io.BytesIO()
    wb.save(buf)
    return buf.getvalue(),f'已导出 {len(wb.sheetnames)} 个表格，每张表单独一个工作表。请核对合并单元格和数字。'

def word(data):
    from pdf2docx import Converter
    with tempfile.TemporaryDirectory() as temp:
        src=Path(temp)/'input.pdf'
        dst=Path(temp)/'output.docx'
        src.write_bytes(data)
        cv=Converter(str(src))
        try: cv.convert(str(dst),multi_processing=False,ignore_page_error=False)
        finally: cv.close()
        return dst.read_bytes(),'已生成可编辑 DOCX。复杂版式可能重排，扫描图片需要先做 OCR。'

def booklet_order(n):
    # Adapted from BentoPDF pdf-booklet-page.ts. Both sides, in sheet order.
    padded=math.ceil(n/4)*4
    for s in range(padded//4):
        yield [padded-2*s-1,2*s]
        yield [2*s+1,padded-2*s-2]

def impose(doc,mode):
    out=pdf.open()
    require(mode in ('2','4','6','9','book'),'无效的排版选项。')
    booklet=mode=='book'
    count=2 if booklet else int(mode)
    cols,rows={2:(2,1),4:(2,2),6:(3,2),9:(3,3)}[count]
    w,h=(842,595) if cols>rows else (595,842)
    groups=booklet_order(len(doc)) if booklet else (range(start,start+count) for start in range(0,len(doc),count))
    doc.bake()
    for group in groups:
        sheet=out.new_page(width=w,height=h)
        for slot,index in enumerate(group):
            if index>=len(doc) or not doc[index].get_contents(): continue
            x,y=slot%cols,slot//cols
            area=pdf.Rect(w*x/cols+8,h*y/rows+8,w*(x+1)/cols-8,h*(y+1)/rows-8)
            sheet.show_pdf_page(area,doc,index,keep_proportion=True)
    return out.tobytes(garbage=4,deflate=True),f'已生成 {len(out)} 面 A4 排版。'+('横向双面打印，请选择短边翻转。' if booklet else '')

def estimate_angle(gray):
    import math
    _,ink=cv2.threshold(gray,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)
    if np.mean(ink)<.28: return 0.
    band=cv2.morphologyEx(ink,cv2.MORPH_CLOSE,np.ones((2,16),np.uint8))
    lines=cv2.HoughLinesP(band,1,np.pi/720,threshold=55,minLineLength=max(65,gray.shape[1]//10),maxLineGap=15)
    if lines is None: return 0.
    angles=[]
    for x1,y1,x2,y2 in lines.reshape(-1,4):
        deg=math.degrees(math.atan2(float(y2-y1),float(x2-x1)))
        if abs(deg)<=12: angles.append(deg)
    if len(angles)<3: return 0.
    angle=float(np.median(angles))
    return angle if abs(angle)>.25 and np.median(np.abs(np.asarray(angles)-angle))<1.8 else 0.

def deskew(doc):
    out=pdf.open()
    changed=[]
    for p in doc:
        angle=estimate_angle(render(p,1400,True))
        if not angle:
            out.insert_pdf(doc,from_page=p.number,to_page=p.number)
            continue
        changed.append(f'{p.number+1} ({angle:.1f}°)')
        img=render(p,min(3400,int(max(p.rect.width,p.rect.height)*2.5)))
        h,w=img.shape[:2]
        transform=cv2.getRotationMatrix2D((w/2,h/2),angle,1)
        c,s=abs(transform[0,0]),abs(transform[0,1])
        nw,nh=math.ceil(w*c+h*s),math.ceil(h*c+w*s)
        transform[:,2]+=[(nw-w)/2,(nh-h)/2]
        img=cv2.warpAffine(img,transform,(nw,nh),borderValue=(255,255,255))
        page=out.new_page(width=p.rect.width,height=p.rect.height)
        page.insert_image(page.rect,stream=cv2.imencode('.jpg',img,[1,94])[1].tobytes())
    require(changed,'未检测到明显倾斜的文字行或表格线，未改动原文档。')
    return out.tobytes(garbage=3,deflate=True),'已纠偏的页码及角度：'+', '.join(changed[:40])

def compress(doc, data, target):
    require(1024<=target<=1024**3,'目标大小无效。')
    best=min(data,doc.tobytes(garbage=4,deflate=True,use_objstms=1),key=len)
    for dpi,quality in [(225,88),(175,80),(144,73),(115,62),(96,49),(72,38),(54,28)]:
        if len(best)<=target: break
        with opened(data) as tmp:
            tmp.rewrite_images(dpi_threshold=dpi+1,dpi_target=dpi,quality=quality)
            buf=tmp.tobytes(garbage=4,deflate=True,use_objstms=1)
            best=min(best,buf,key=len)
    summary='达到目标' if len(best)<=target else '未达到目标，已选取最小的结果。为保留文字，未将整页转成图片'
    return best,f'{len(data)/1024:.1f} KB → {len(best)/1024:.1f} KB。{summary}。'
