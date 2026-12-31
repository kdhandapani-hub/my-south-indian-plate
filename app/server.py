"""Local-only standard-library app. Run: python3 -m app.server"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from app.compare import CATALOG, review
from app.settings import Settings

STATIC = Path(__file__).parent / 'static'


class Handler(BaseHTTPRequestHandler):
    def allowed_host(self):
        return self.headers.get('Host','') in [f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}']

    def log_message(self, *_):
        pass  # Do not persist meal questions or profile information in request logs.

    def send(self,status,body,content_type='application/json; charset=utf-8'):
        data = json.dumps(body,allow_nan=False).encode() if content_type.startswith('application/json') else body
        self.send_response(status)
        self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self.allowed_host(): return self.send(403,{'error':'Use the local app address.'})
        path=urlsplit(self.path).path
        if path=='/api/review':
            from app.reviews import review_packet
            return self.send(200,review_packet())
        if path=='/api/status':
            return self.send(200,Settings.load().status())
        if path=='/api/recipes':
            # Exclude unmeasured ingredient masses to prevent them being mistaken for cooked serving weights.
            recipes=[{k:r[k] for k in ['recipe_id','name','source_unit','use_status','flags','ingredient_names','source_locators']} for r in CATALOG['recipes']]
            return self.send(200,{'recipes':recipes,'version':CATALOG['dataset_version']})
        files={'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','application/javascript; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8'),'/review':('review.html','text/html; charset=utf-8'),'/review.js':('review.js','application/javascript; charset=utf-8')}
        if path not in files: return self.send(404,{'error':'Not found'})
        filename,kind=files[path]
        self.send(200,(STATIC/filename).read_bytes(),kind)

    def do_POST(self):
        if not self.allowed_host(): return self.send(403,{'error':'Use the local app address.'})
        path=urlsplit(self.path).path
        if path not in ['/api/compare','/api/agent','/api/review']: return self.send(404,{'error':'Not found'})
        # Same-origin browser requests only; no cross-origin writes to a local health-context app.
        origin=self.headers.get('Origin')
        if origin and origin != 'http://'+self.headers.get('Host',''):
            return self.send(403,{'error':'Open this app directly to compare meals.'})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=20000: raise ValueError('Request is empty or too large.')
            payload=json.loads(self.rfile.read(length))
            if path=='/api/review':
                from app.reviews import save_review
                result=save_review(payload)
            elif path=='/api/agent':
                # Browser cannot opt into full-content tracing or inject expected labels.
                allowed={'question','recipe_ids','meal_a','meal_b','source_units_confirmed','age_category','exclusions'}
                if not isinstance(payload,dict) or set(payload)-allowed:
                    raise ValueError('Unsupported agent request fields.')
                from app.agent import run_agent
                result=run_agent(payload)
            else:
                result=review(payload)
        except (ValueError,TypeError) as exc:
            return self.send(400,{'error':str(exc)})
        self.send(200,result)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8094)
    args=parser.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    print(f'My South Indian Plate: http://127.0.0.1:{args.port}',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()


if __name__=='__main__': main()
