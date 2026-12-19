import sys,io,os,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tools_local import *
from office import office_pdf
from docx import Document
from pptx import Presentation
from openpyxl import Workbook,load_workbook
folder=Path('work/samples')
folder.mkdir(parents=True,exist_ok=True)
doc=pdf.open()
p=doc.new_page()
p.insert_text((50,70),'PDF Editor Test 123',fontsize=22)
p.insert_text((50,108),'中文文档测试',fontname='china-s',fontsize=16)
for k in range(4):
    p.draw_line((40,160+40*k),(400,160+40*k))
    p.draw_line((40+120*k,160),(40+120*k,280))
for i in range(3):
    for j in range(3): p.insert_text((50+120*i,183+40*j),f'Item {i}{j}')
doc.new_page()
p=doc.new_page()
p.insert_text((50,100),'Page three')
img=np.full((1740,1300,3),255,np.uint8)
for i in range(14):
    cv2.putText(img,'PDF TEST 123456 '+str(i),(120,100+100*i),cv2.FONT_HERSHEY_SIMPLEX,1.7,(0,0,0),3)
img=cv2.warpAffine(img,cv2.getRotationMatrix2D((650,870),-4,1),(1300,1740),borderValue=(255,255,255))
p=doc.new_page()
p.insert_image(p.rect,stream=cv2.imencode('.jpg',img)[1].tobytes())
p=doc.new_page()
p.insert_text((50,100),'Page five')
data=doc.tobytes()
(folder/'test.pdf').write_bytes(data)
other=opened(data)
other[0].insert_text((60,450),'changed')
other.new_page(pno=2).insert_text((50,160),'inserted')
(folder/'other.pdf').write_bytes(other.tobytes())
w=Document();w.add_paragraph('Office file 123');w.save(folder/'sample.docx')
wb=Workbook();wb.active['A1']='Excel 456';wb.save(folder/'sample.xlsx')
pr=Presentation();s=pr.slides.add_slide(pr.slide_layouts[0]);s.shapes.title.text='Slides 789';pr.save(folder/'sample.pptx')
errors=[]
def test(label,func):
    try: print(label,func(),flush=True)
    except Exception as e:
        import traceback
        traceback.print_exc()
        errors.append(label)
def check():
    f=system_fonts()
    name=next((j for j,v in enumerate(f) if '微软雅黑' in v[0]),0)
    buf=font_bytes(name)
    assert buf[:4] in [b'\0\1\0\0',b'OTTO']
    return len(f),f[name],len(buf)
test('fonts',check)
test('blank',lambda:[h['page'] for h in blank_pages(doc,.1)])
def run(name,res):
    buf,msg=res
    (folder/name).write_bytes(buf)
    if name.endswith('.pdf'): print('pages',len(opened(buf)))
    if name.endswith('.docx'): assert 'Editor' in ''.join(p.text for p in Document(io.BytesIO(buf)).paragraphs)
    if name.endswith('.xlsx'): assert load_workbook(io.BytesIO(buf)).active['B2'].value=='Item 11'
    if name.endswith('.zip'): assert zipfile.ZipFile(io.BytesIO(buf)).namelist()
    return msg
test('compare',lambda:run('diff.pdf',compare(doc,other)))
test('images',lambda:run('images.zip',extract_images(doc)))
test('docx',lambda:run('word.docx',word(data)))
test('xlsx',lambda:run('table.xlsx',excel(doc)))
test('deskew',lambda:run('straight.pdf',deskew(doc)))
for mode in ('2','4','6','9','book'):
    test(mode,lambda:run(mode+'.pdf',impose(opened(data),mode)))
test('compress',lambda:run('reduced.pdf',compress(doc,data,100*1024)))
for ext in (('docx','xlsx','pptx') if '--office' in sys.argv else ()):
    test(ext+' to pdf',lambda:run(ext+'.pdf',office_pdf((folder/('sample.'+ext)).read_bytes(),ext)))
print('Failed:',errors)
sys.exit(bool(errors))
