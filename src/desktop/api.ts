export const desktopKey = (window as Window & {pdfDesktopKey?:string}).pdfDesktopKey;

export async function requestTool(action:string, args:Record<string,string>={}, body:Blob=new Blob(), signal?:AbortSignal) {
  if (!desktopKey) throw new Error('请在 Windows 桌面版中使用此工具。');
  const res = await fetch('/desktop/'+action+'?'+new URLSearchParams(args),{
    method:'POST', body, signal, headers:{'X-Desktop-Key':desktopKey},
  });
  if (!res.ok) throw new Error(await res.json().catch(()=> '本地服务未响应，请重新打开应用。'));
  return res;
}
