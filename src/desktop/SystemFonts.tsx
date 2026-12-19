import { t } from '../i18n';
import {useEffect, useState} from 'react';
import {requestTool} from './api';
import {fontLibrary,importFontFile} from '../fonts/fontLibrary';
import {publishFontLibrary} from '../store/fontLibraryStore';
import type {FontAsset} from '../fonts/fontAsset';

export function SystemFonts({choose}:{choose?:(font:FontAsset)=>void}) {
  const [names,setNames]=useState<string[]>([]), [query,setQuery]=useState(''), [busy,setBusy]=useState(true);
  const [msg,setMsg]=useState('正在读取 Windows 字体…'), [id,setId]=useState<number>();
  useEffect(()=>{
    const ac=new AbortController();
    const timer=setTimeout(()=>void requestTool('fonts',{},undefined,ac.signal)
      .then(r=>r.json()).then((list:string[])=>{setNames(list);setMsg('');})
      .catch(e=>{if(!ac.signal.aborted)setMsg(e.message);}).finally(()=>setBusy(false)),40);
    return ()=>{clearTimeout(timer);ac.abort();};
  },[]);
  const filtered=names.map((name,i)=>({name,i})).filter(f=>f.name.toLowerCase().includes(query.toLowerCase()));
  const selected=filtered.find(f=>f.i===id)??filtered[0];
  async function pick() {
    if(!selected||busy)return;
    setBusy(true);setMsg('正在检查字体…');
    try {
      const file=await (await requestTool('font',{id:String(selected.i)})).blob();
      const asset=await importFontFile(new File([file],selected.name+'.ttf'));
      publishFontLibrary(await fontLibrary({add:asset}));
      setMsg('已添加 '+asset.name+'，可在编辑文本的字体列表中选用。');
      choose?.(asset);
    } catch(e){setMsg(e instanceof Error?e.message:String(e));}
    finally{setBusy(false);}
  }
  return <div style={{display:'grid',gap:10,marginBlock:12}}>
    <input type="search" aria-label="搜索系统字体" placeholder="搜索系统字体，如 微软雅黑" value={query} onChange={e=>setQuery(e.target.value)}/>
    <select size={6} value={selected?.i??''} aria-label={t('desktop.fonts')} onChange={e=>setId(Number(e.target.value))}>
      {filtered.map(({name,i})=><option key={i} value={i}>{name}</option>)}
    </select>
    <button type="button" className="dt-primary" disabled={busy||!selected} onClick={pick}>{choose?'添加并使用':'添加到字体库'}{selected?' · '+selected.name:''}</button>
    <small role="status">{msg||('找到 '+filtered.length+' 款字体。仅所选字体会加入本地字体库。')}</small>
  </div>;
}
