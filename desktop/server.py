"""Only serve the built app on loopback. Each desktop session has its own key."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qsl, unquote, quote
from pathlib import Path
import secrets, sys, threading, mimetypes, json, shutil, traceback

ROOT=Path(__file__).resolve().parents[1]/'dist'
KEY=secrets.token_hex(32)
LOCK=threading.Lock()
MAX=512*1024**2
MIME={'.js':'application/javascript','.wasm':'application/wasm','.mjs':'application/javascript','.css':'text/css','.woff2':'font/woff2','.html':'text/html; charset=utf-8'}
def job(action,params,body):

    if action in ('batch-folder','batch-probe','batch-export'):
        return batch.handle(action, body), ''
    import tools_local as t
    if action=='fonts': return [v[0] for v in t.system_fonts()],''
    if action=='font': return t.font_bytes(int(params['id'])),''
    if action=='office':
        from office import office_pdf
        return office_pdf(body,params['ext'])
    size=int(params['size']) if action in ('compare','images') and 'size' in params else len(body)
    t.require(0<size<=len(body),'输入文件无效。')
    with t.opened(body[:size]) as doc:
        if action=='compare':
            with t.opened(body[size:]) as second: return t.compare(doc,second)
        if action=='blank': return t.blank_pages(doc,max(0,min(5,float(params['threshold'])))),''
        if action=='images':
            extra=[]
            position=size
            for value in filter(None,params.get('extra','').split(',')):
                length=int(value)
                t.require(length>0 and position+length<=len(body),'请检查追加的 PDF。')
                extra.append(body[position:position+length])
                position+=length
            return t.extract_images(doc,extra)
        if action=='excel': return t.excel(doc)
        if action=='word': return t.word(body)
        if action=='deskew': return t.deskew(doc)
        if action=='layout': return t.impose(doc,params['mode'])
        if action=='compress': return t.compress(doc,body,int(params['target']))
        raise ValueError('未知工具。')

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def reply(self,data,code=200,kind='application/json',note=''):
        if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        if note:self.send_header('X-Result',quote(note))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.headers.get('Host')!=self.server.host: return self.send_error(403)
        path=(ROOT/(unquote(urlsplit(self.path).path).lstrip('/') or 'index.html')).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file(): return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type',MIME.get(path.suffix) or mimetypes.guess_type(path)[0] or 'application/octet-stream')
        self.send_header('Content-Length',str(path.stat().st_size))
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Cache-Control','no-cache')
        self.send_header('Referrer-Policy','no-referrer')
        self.end_headers()
        try:
            with path.open('rb') as fp: shutil.copyfileobj(fp,self.wfile)
        except ConnectionError: pass
    def do_POST(self):
        host=self.server.host
        if (self.headers.get('Host')!=host or self.headers.get('Origin')!='http://'+host or
            not secrets.compare_digest(self.headers.get('X-Desktop-Key',''),KEY)):
            return self.send_error(403)
        url=urlsplit(self.path)
        if not url.path.startswith('/desktop/'): return self.send_error(404)
        if not LOCK.acquire(False): return self.reply('上一项操作还在运行，请稍后重试。',409)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<=n<=MAX: return self.reply('单次输入文件合计不能超过 512 MB。',413)
            data=self.rfile.read(n) if n else b''
            if len(data)!=n: return
            output,note=job(url.path.split('/')[-1],dict(parse_qsl(url.query)),data)
            self.reply(output,kind='application/octet-stream' if isinstance(output,bytes) else 'application/json',note=note)
        except ConnectionError: pass
        except Exception as e:
            traceback.print_exc(file=sys.stderr)
            self.reply(str(e)[:400] or '处理失败，请检查文件格式。',422)
        finally: LOCK.release()

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import contextlib
    with contextlib.redirect_stdout(sys.stderr):
        import tools_local, openpyxl, pdf2docx
        from batch_pdf import BatchPDF
        batch = BatchPDF()
    if not (ROOT/'index.html').exists(): sys.exit('Missing PDF-Editor/dist')
    # Windows can route requests to the wrong listener when SO_REUSEADDR
    # is enabled. Claim a private port before sending the session key.
    import socket
    class LocalServer(ThreadingHTTPServer):
        allow_reuse_address=False
        def server_bind(self):
            self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
            super().server_bind()
    try: server=LocalServer(('127.0.0.1',42197),Handler)
    except OSError: server=LocalServer(('127.0.0.1',0),Handler)
    server.host='127.0.0.1:'+str(server.server_port)
    print(server.host+' '+KEY,flush=True)
    def watch():
        # Avoid holding the Windows CRT stdin lock during native library loads.
        import ctypes, msvcrt
        handle=ctypes.c_void_p(msvcrt.get_osfhandle(sys.stdin.fileno()))
        import time
        while ctypes.windll.kernel32.PeekNamedPipe(handle,None,0,None,None,None):
            time.sleep(0.5)
        server.shutdown()
    threading.Thread(target=watch,daemon=True).start()
    server.serve_forever()
