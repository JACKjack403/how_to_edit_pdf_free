import { t } from '../i18n';
import {useEffect,useRef,useState} from 'react';
import {Type,Columns2,FileMinus2,Images,FileText,Table2,ScanLine,LayoutGrid,Minimize2,FileInput,LockKeyholeOpen,X,Download,ArrowUpRight,LoaderCircle} from 'lucide-react';
import {requestTool} from './api';
import {SystemFonts} from './SystemFonts';
import {BatchExport} from './BatchExport';
import './tools.css';

const items=[
  ['fonts','系统字体',Type,'从这台电脑选择字体，添加后可在「编辑文本」的字体列表中选用。',''],
  ['compare','版本对比',Columns2,'选择另一份 PDF。逐页匹配后并排标记可见差异，生成对比报告。','pdf'],
  ['blank','清理空白页',FileMinus2,'先检测再勾选。含文字、表单、批注或链接的页面会保留。删除后可撤销。',''],
  ['batch','批量移除打开密码',LockKeyholeOpen,'可以混选。只导出需要打开密码的 PDF，自动跳过无密码文件，原件保持不变。',''],
  ['images','提取图片',Images,'按页提取内嵌位图并打包成 ZIP，共用的资源只导出一次。','zip'],
  ['word','PDF 转 Word',FileText,'将文字、表格与图片转换为可编辑的 DOCX。扫描件建议先做 OCR。','docx'],
  ['excel','表格转 Excel',Table2,'识别有边框或按列对齐的文字表格，每个表格导出到单独的工作表。','xlsx'],
  ['deskew','扫描纠偏',ScanLine,'自动校正约 0.25° 至 12° 的倾斜。校正页将转为图像，建议在 OCR 前使用。','pdf'],
  ['layout','多页合一与小册子',LayoutGrid,'将多个页面排到 A4 纸张。小册子自动补齐空页，并按双面折页顺序排版。','pdf'],
  ['compress','目标大小压缩',Minimize2,'先优化文件结构，再逐步降低图片分辨率和质量。保留文字，无法保证达到指定大小。','pdf'],
  ['office','Office 转 PDF',FileInput,'用本机 Word、Excel 或 PowerPoint 转换文档。请仅选择可信文件。','pdf'],
] as const;
type Tool=typeof items[number][0];
type Candidate={page:number;ink:number;safe:boolean;preview:string};
type Result={file:File;note:string};
type Props={
  active:boolean;pages:number;name:string;close:()=>void;
  prepare:(signal:AbortSignal)=>Promise<{data:Uint8Array<ArrayBuffer>;fileName:string}>;
  remove:(pages:number[])=>Promise<void>;open:(file:File)=>void;
};
export default function DesktopTools({active,pages,name,close,prepare,remove,open}:Props) {
  const dialog=useRef<HTMLDialogElement>(null);
  const [tool,setTool]=useState<Tool>(active?'compare':'office');
  const [,title,Icon,desc,ext]=items.find(i=>i[0]===tool)!;
  const [other,setOther]=useState<File>(), [mode,setMode]=useState('2'),[size,setSize]=useState('1'),[unit,setUnit]=useState('MB');
  const [additional,setAdditional]=useState<File[]>([]);
  const [threshold,setThreshold]=useState('0.1');
  const [busy,setBusy]=useState(false),[error,setError]=useState(''),[result,setResult]=useState<Result>();
  const [blanks,setBlanks]=useState<Candidate[]>(),[picked,setPicked]=useState<number[]>([]);
  const controller=useRef<AbortController|null>(null);
  const needsPdf=tool!=='batch'&&tool!=='office'&&tool!=='fonts';
  useEffect(()=>{
    const el=dialog.current;el?.showModal();
    return ()=>{controller.current?.abort();el?.close();};
  },[]);
  function clear(){setError('');setBlanks(undefined);setPicked([]);setResult(undefined);}
  function select(id:Tool){setTool(id);setAdditional([]);setOther(undefined);clear();}
  async function run(){
    if(busy)return;
    const ac=new AbortController();controller.current=ac;
    clear();setBusy(true);
    try{
      const prepared=needsPdf?await prepare(ac.signal):undefined;
      let body=prepared?new Blob([prepared.data]):other!;
      const args:Record<string,string>={};
      if(tool==='office')args.ext=other!.name.split('.').pop()!.toLowerCase();
      if(tool==='compare'){args.size=String(body.size);body=new Blob([body,other!]);}
      if(tool==='images'&&additional.length){
        args.size=String(body.size);args.extra=additional.map(f=>f.size).join(',');
        body=new Blob([body,...additional]);
      }
      if(tool==='layout')args.mode=mode;
      if(tool==='blank')args.threshold=threshold;
      if(tool==='compress'){
        const target=Math.round(Number(size)*(unit==='MB'?1048576:1024));
        if(!(target>=1024&&target<=1073741824))throw new Error('请输入 1 KB 至 1024 MB 之间的目标大小。');
        args.target=String(target);
      }
      const res=await requestTool(tool,args,body,ac.signal);
      if(tool==='blank'){
        const list:Candidate[]=await res.json();setBlanks(list);setPicked(list.filter(c=>c.safe).map(c=>c.page));return;
      }
      const blob=await res.blob();
      const stem=(prepared?.fileName??other!.name).replace(/\.[^.]+$/,'');
      const file=new File([blob],stem+'-'+title+'.'+ext,{type:ext==='pdf'?'application/pdf':blob.type});
      setResult({file,note:decodeURIComponent(res.headers.get('X-Result')??'')});
    }catch(e){if(!ac.signal.aborted)setError(e instanceof Error?e.message:String(e));}
    finally{setBusy(false);}
  }
  function save(file:File){
    const a=document.createElement('a');a.href=URL.createObjectURL(file);a.download=file.name;
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),60000);
  }
  async function apply(){
    setBusy(true);
    try{await remove(picked);close();}
    catch(e){setError(e instanceof Error?e.message:String(e));}
    finally{setBusy(false);}
  }
  return <dialog className="dt-tools" ref={dialog} aria-label="桌面工具" onCancel={e=>{e.preventDefault();if(!busy||tool!=='batch')close();}} onKeyDown={e=>e.stopPropagation()}>
    <header><strong>桌面工具</strong><button disabled={busy&&tool==='batch'} onClick={close} aria-label="关闭桌面工具"><X size={19}/></button></header>
    <div className="dt-body">
      <nav>{items.map(([id,label,Symbol])=><button key={id} disabled={busy} aria-pressed={id===tool} onClick={()=>select(id)}><Symbol size={17}/>{label}</button>)}</nav>
      <section>
        <h2><Icon size={22}/>{title}</h2><p>{desc}</p>
        {needsPdf&&<div className="dt-file">{active?<><span title={name}>{name}</span><b>{pages} 页</b></>:'请先关闭此窗口并打开一份 PDF。'}</div>}
        {tool==='fonts'&&<SystemFonts/>}
        {tool==='batch'&&<BatchExport busy={busy} setBusy={setBusy}/>}
        {(!needsPdf||active)&&tool!=='fonts'&&tool!=='batch'&&<>
          <fieldset disabled={busy} key={tool}>
            {(tool==='compare'||tool==='office')&&<label className="dt-choose">{tool==='compare'?'选择对比文档':'选择 Office 文件'}
              <input aria-label={tool==='compare'?'选择对比文档':'选择 Office 文件'} type="file" accept={tool==='compare'?'.pdf':'.doc,.docx,.xls,.xlsx,.ppt,.pptx'} onChange={e=>{clear();setOther(e.target.files?.[0]);}}/>
            </label>}
            {tool==='images'&&<label className="dt-choose">{t('desktop.addFiles')}
              <input aria-label={t('desktop.additionalPDF')} type="file" accept=".pdf" multiple onChange={e=>{clear();setAdditional(Array.from(e.target.files??[]));}}/>
            </label>}
            {tool==='layout'&&<label>每张纸的排版<select value={mode} onChange={e=>{clear();setMode(e.target.value);}}>
              <option value="2">2 合 1 · 横向</option><option value="4">4 合 1 · 纵向</option><option value="6">6 合 1 · 横向</option><option value="9">9 合 1 · 纵向</option><option value="book">小册子 · 双面短边翻转</option>
            </select></label>}
            {tool==='compress'&&<label>目标大小<input type="number" step="any" min="0" value={size} onChange={e=>{clear();setSize(e.target.value);}}/><select aria-label="大小单位" value={unit} onChange={e=>{clear();setUnit(e.target.value);}}><option value="MB">{t('desktop.mb')}</option><option value="KB">{t('desktop.kb')}</option></select></label>}
            {tool==='blank'&&<label>非白像素上限<select value={threshold} onChange={e=>{clear();setThreshold(e.target.value);}}>
              <option value="0">0% · 仅纯白</option><option value="0.1">0.1% · 严格</option><option value="0.5">0.5% · 标准</option><option value="1">1% · 有扫描噪点</option>
            </select></label>}
            <button className="dt-primary" disabled={busy||((tool==='compare'||tool==='office')&&!other)} onClick={run}>
              {busy?<><LoaderCircle className="dt-spin" size={16}/>正在本机处理…</>:tool==='blank'?'检测空白页':tool==='compare'?'生成对比报告':tool==='images'?'批量提取':tool==='compress'?'开始压缩':'开始处理'}
            </button>
          </fieldset>
          {blanks&&<><p role="status">{blanks.length?'找到 '+blanks.length+' 个候选页，已选 '+picked.length+' 页。请检查缩略图后再删除。':'没有发现空白页。'}</p>
            {!!blanks.length&&<><div className="dt-blanks">{blanks.map(c=><label key={c.page}>
              <img src={c.preview} alt={'第 '+c.page+' 页预览'}/><span><input type="checkbox" checked={picked.includes(c.page)} onChange={e=>setPicked(e.target.checked?[...picked,c.page]:picked.filter(n=>n!==c.page))}/> 第 {c.page} 页</span><small>非白 {c.ink}%</small>
            </label>)}</div>
            <button className="dt-delete" disabled={busy||!picked.length||picked.length>=pages} onClick={apply}>删除所选 {picked.length} 页</button>
            {picked.length>=pages&&<p>文档需保留至少一页。</p>}</>}
          </>}
          {result&&<div className="dt-result" role="status">
            <strong>{result.file.name}</strong><p>{result.note}</p>
            <div><button className="dt-primary" onClick={()=>save(result.file)}><Download size={16}/>另存为</button>
            {ext==='pdf'&&<button onClick={()=>{close();open(result.file);}}><ArrowUpRight size={16}/>在编辑器中打开</button>}</div>
          </div>}
        </>}
        {error&&<p role="alert">{error}</p>}
      </section>
    </div>
  </dialog>;
}
