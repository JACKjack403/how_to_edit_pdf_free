import {useRef, useState} from 'react';
import {Files, FolderOpen, LoaderCircle, X} from 'lucide-react';
import {requestTool} from './api';

const labels = {
  pending: '待检测', locked: '需要密码', skipped: '无需密码，已跳过',
  wrong: '密码不正确', owner: '权限受限，请输入所有者密码', saved: '已导出',
  invalid: '无法读取此文件', large: '超过 512 MB', writeError: '写入失败，请检查输出目录',
  destination: '请重选输出文件夹', failed: '处理失败，请重试',
};
type State = keyof typeof labels;
type Result = {state: State; name?: string};
type Row = Result & {file: File; password: string};
type Folder = {ticket: string; path: string};
const ready = (row: Row) => ['locked','wrong','owner','writeError','destination','failed'].includes(row.state);
const filename = (file: File) => file.webkitRelativePath || file.name;

export function BatchExport({busy, setBusy}: {busy: boolean; setBusy: (value: boolean) => void}) {
  const [rows, setRows] = useState<Row[]>([]);
  const [common, setCommon] = useState('');
  const [folder, setFolder] = useState<Folder>();
  const [notice, setNotice] = useState('');
  const [progress, setProgress] = useState('');
  const files = useRef<HTMLInputElement>(null);
  const directory = useRef<HTMLInputElement>(null);
  const stop = useRef(false);
  const waiting = rows.filter(ready);
  const count = (state: State) => rows.filter(r => r.state === state).length;
  const jobs = waiting.filter(row => row.password || common);
  const errors = rows.filter(r => !['locked','skipped','saved','pending'].includes(r.state)).length;

  async function chooseOutput() {
    setBusy(true);
    setNotice('');
    try {
      const result = await (await requestTool('batch-folder')).json();
      if (result.ticket) setFolder(result);
      else if (result.state !== 'cancelled') setNotice('无法选择输出文件夹，请重试。');
    } catch {
      setNotice('无法连接本地服务，请重新打开应用。');
    } finally { setBusy(false); }
  }

  async function process(list: Row[], scan: boolean) {
    stop.current = false;
    setBusy(true);
    setNotice('');
    let done = 0;
    try {
      for (const row of list) {
        if (stop.current) break;
        setProgress((scan ? '检测中 ' : '导出中 ') + (done + 1) + ' / ' + list.length);
        let result: Result;
        try {
          const body = scan ? row.file : new Blob([
            JSON.stringify({ticket: folder?.ticket, name: row.file.name, password: row.password || common}),
            '\n', row.file,
          ]);
          if (body.size > 512 * 1024 ** 2) result = {state: 'large'};
          else result = await (await requestTool(scan ? 'batch-probe' : 'batch-export', {}, body)).json();
        } catch {
          result = {state: scan ? 'invalid' : 'failed'};
        }
        setRows(current => current.map(item => item === row ? {...item, ...result, password: ''} : item));
        done++;
      }
    } finally {
      if (!scan) {
        setCommon('');
        setRows(current => current.map(row => ({...row, password: ''})));
      }
      if (done < list.length) setNotice('已停止。已保存的文件会保留。');
      setProgress('');
      setBusy(false);
    }
  }

  function add(input: HTMLInputElement) {
    const selected = Array.from(input.files ?? []).filter(file => /\.pdf$/i.test(file.name));
    input.value = '';
    if (!selected.length) { setNotice('所选内容中没有 PDF 文件。'); return; }
    const added: Row[] = selected.map(file => ({file, state: 'pending', password: ''}));
    setRows([...rows, ...added]);
    void process([...rows.filter(r => r.state === 'pending'), ...added], true);
  }

  return <div className="dt-batch">
    <input type="file" hidden multiple accept=".pdf" ref={files} onChange={e => add(e.currentTarget)}/>
    <input type="file" hidden multiple ref={el => {directory.current = el; el?.setAttribute('webkitdirectory', '');}}
      onChange={e => add(e.currentTarget)}/>
    <div className="dt-actions">
      <button disabled={busy} onClick={() => files.current?.click()}><Files size={16}/>选择文件</button>
      <button disabled={busy} onClick={() => directory.current?.click()}><FolderOpen size={16}/>添加文件夹</button>
      {!!rows.length && <button disabled={busy} onClick={() => {setRows([]); setCommon(''); setNotice('');}}>清空列表</button>}
    </div>
    {!rows.length && <div className="dt-hint">可一次选择多份文档，或添加整个文件夹及其子文件夹。检测后再输入密码。</div>}
    {!!rows.length && <>
      <div role="status">共 {rows.length} 份 · 待处理 {count('locked')} · 跳过 {count('skipped')} · 已导出 {count('saved')}
        {!!errors && <span className="dt-warning"> · 异常 {errors}</span>}
      </div>
      <div className="dt-queue">
        {rows.map((row, index) => <div className="dt-row" key={index}>
          <div><div title={filename(row.file)}>{filename(row.file)}</div>
            <small className={row.state === 'saved' ? 'dt-success' : ['locked','pending','skipped'].includes(row.state) ? '' : 'dt-warning'}>
              {labels[row.state]} {row.name && <span title={row.name}>{row.name}</span>}
            </small>
          </div>
          {ready(row) && <input type="password" autoComplete="off" disabled={busy} value={row.password}
            aria-label={filename(row.file) + ' 的单独密码'} placeholder={row.state === 'owner' ? '所有者密码' : '单独密码（可选）'}
            onChange={e => setRows(rows.map(r => r === row ? {...r, password: e.target.value} : r))}/>}
          <button disabled={busy} aria-label={'移除 ' + filename(row.file)}
            onClick={() => {setRows(rows.filter(r => r !== row)); if (waiting.length <= 1 && ready(row)) setCommon('');}}>
            <X size={15}/>
          </button>
        </div>)}
      </div>
      {count('skipped') === rows.length && <div>全部文件都无需打开密码，没有生成副本。</div>}
      {!!count('pending') && !busy && <button onClick={() => process(rows.filter(r => r.state === 'pending'), true)}>继续检测</button>}
      {!!waiting.length && <label>统一密码
        <input type="password" autoComplete="off" disabled={busy} value={common}
          placeholder="用于所有未填写单独密码的文件" onChange={e => setCommon(e.target.value)}/>
      </label>}
      {(!!waiting.length || !!count('saved')) && <div className="dt-actions">
        {!!waiting.length && <button disabled={busy} onClick={chooseOutput}><FolderOpen size={16}/>选择输出文件夹</button>}
        <span title={folder?.path}>{folder?.path || '同名文件自动编号'}</span>
      </div>}
      <div className="dt-actions">
        {progress ? <><LoaderCircle size={16} className="dt-spin"/>{progress}
          <button onClick={() => {stop.current = true; setNotice('当前文件完成后停止。');}}>停止</button></> :
          !!waiting.length && <button className="dt-primary" disabled={busy || !folder || !jobs.length}
            onClick={() => process(jobs, false)}>导出无密码副本（{jobs.length}）</button>}
      </div>
    </>}
    {notice && <div role="alert">{notice}</div>}
  </div>;
}
