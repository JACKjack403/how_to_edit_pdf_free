"""Run Microsoft's native export on a private, read-only copy."""
import sys, tempfile, subprocess, os
from pathlib import Path

def office_pdf(data,ext):
    if ext not in ('doc','docx','xlsx','xls','ppt','pptx'):
        raise ValueError('请选择 Word、Excel 或 PowerPoint 文件。')
    with tempfile.TemporaryDirectory() as tmp:
        source=Path(tmp)/('original.'+ext)
        result=Path(tmp)/'converted.pdf'
        source.write_bytes(data)
        try:
            job=subprocess.run([sys.executable,'-B','-X','utf8',__file__,str(source),str(result)],
                stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=145,creationflags=subprocess.CREATE_NO_WINDOW)
        except subprocess.TimeoutExpired:
            raise ValueError('Office 转换超时。请检查本机 Office 是否已激活、文件是否加密。')
        if job.returncode or not result.is_file():
            raise ValueError('Office 未能打开或导出文件，请确认格式、密码和本机 Office 状态。'+job.stderr.decode('utf8','replace').splitlines()[-1][:180] if job.stderr else 'Office 导出失败。')
        return result.read_bytes(),'已用本机 Office 生成 PDF，请检查分页及字体。'

def convert(src,dest):
    from win32com.client import DispatchEx
    kind={'.doc':'Word','.docx':'Word','.xls':'Excel','.xlsx':'Excel','.ppt':'PowerPoint','.pptx':'PowerPoint'}[Path(src).suffix]
    app=DispatchEx(kind+'.Application')
    doc=None
    security=app.AutomationSecurity
    alerts=app.DisplayAlerts
    try:
        app.AutomationSecurity=3
        if kind=='Word':
            app.DisplayAlerts=0
            doc=app.Documents.Open(src,False,True,False,'', '',False,'','',0)
            doc.ExportAsFixedFormat(dest,17)
        elif kind=='Excel':
            app.DisplayAlerts=False
            app.EnableEvents=False
            doc=app.Workbooks.Open(src,0,True,None,'','',True)
            doc.ExportAsFixedFormat(0,dest)
        else:
            app.DisplayAlerts=1
            doc=app.Presentations.Open(src,-1,0,0)
            doc.SaveAs(dest,32)
    finally:
        if doc is not None:
            if kind=='PowerPoint': doc.Close()
            else: doc.Close(False)
        app.AutomationSecurity=security
        app.DisplayAlerts=alerts
        if kind!='PowerPoint': app.Quit()
        elif not app.Presentations.Count: app.Quit()

if __name__=='__main__':
    convert(*sys.argv[1:])
