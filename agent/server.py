import json,os
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from . import core
ROOT=Path(__file__).resolve().parent.parent
class Handler(BaseHTTPRequestHandler):
    def reply(self,status,obj):
        b=json.dumps(obj,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path=='/':
            b=(ROOT/'web/index.html').read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
        elif self.path=='/health':self.reply(200,{'status':'ok'})
        else:self.reply(404,{'error':'Not found'})
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=8192:raise ValueError('Invalid body size')
            p=json.loads(self.rfile.read(n))
            if self.path=='/api/start':s=core.start(p['question'],p.get('version','v2'),1 if p.get('pause') is True else None)
            elif self.path=='/api/resume':s=core.run(p['id'])
            elif self.path=='/api/decision':
                if type(p.get('approve')) is not bool or core.get(p['id'])['phase']!='approval':raise ValueError('No valid pending approval')
                s=core.run(p['id'],decision=p['approve'])
            else:self.reply(404,{'error':'Not found'});return
            self.reply(200,s)
        except (KeyError,ValueError,TypeError) as e:self.reply(400,{'error':str(e)})
if __name__=='__main__':
    host=os.getenv('HOST','127.0.0.1');port=int(os.getenv('PORT','8000'));print(f'IT Agent at http://{host}:{port}',flush=True);ThreadingHTTPServer((host,port),Handler).serve_forever()
