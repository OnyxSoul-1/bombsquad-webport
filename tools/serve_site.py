#!/usr/bin/env python3
# PORT BY ONYX$OUL-1. Serve a bounded, public-only static export. No media upload, private pack endpoint or directory listing.
import argparse, mimetypes, shutil
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('site',type=Path);p.add_argument('--port',type=int,default=8252);p.add_argument('--bind',default='127.0.0.1');p.add_argument('--prefix',default='/');p.add_argument('--pages',action='store_true',help='test a static host without custom isolation headers');a=p.parse_args();root=a.site.resolve();prefix='/'+a.prefix.strip('/')+'/' if a.prefix.strip('/') else '/'
    names=('index.html boot.mjs launcher.mjs keyboards.mjs local-data.mjs browser-pack.mjs caps.mjs ballisticakit.mjs ballisticakit.wasm runtime.baw notices.txt party.css setup.mjs studio.mjs play-offline.py catalog.mjs arenas.json pads.mjs lan.mjs pad.html phone.mjs vendor/qrcode.js vendor/jsQR.js vendor/LICENSE-jsQR.txt vendor/LICENSE-qrcode.txt offline-player-v4.html offline-player-v5.html offline-player-v5-keys.html field-guide.html party-lab-linux.zip linux-guide.txt lantern.pack.json offline-spec.json offline-export.mjs offline-check.mjs offline-validate.mjs offline-host.mjs offline-view.html offline-phone.html sw.js receive.html receive.mjs asset-tools.zip').split()
    allowed={prefix+n:root/n for n in names};allowed[prefix]=root/'index.html';assert all(p.is_file() and not p.is_symlink() for p in allowed.values())
    class H(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def route(self,body):
            u=urlsplit(self.path);f=allowed.get(u.path)
            if not f:self.send_error(404);return
            typ={'.mjs':'text/javascript','.js':'text/javascript','.wasm':'application/wasm','.baw':'application/octet-stream'}.get(f.suffix) or mimetypes.guess_type(f.name)[0] or 'application/octet-stream';self.send_response(200);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(f.stat().st_size));self.send_header('Referrer-Policy','no-referrer');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-cache')
            if not a.pages and f.name not in {'receive.html','receive.mjs'}:
                self.send_header('Cross-Origin-Opener-Policy','same-origin');self.send_header('Cross-Origin-Embedder-Policy','require-corp');self.send_header('Cross-Origin-Resource-Policy','same-origin')
            self.end_headers()
            if body:
                try:
                    with f.open('rb') as g:shutil.copyfileobj(g,self.wfile,256*1024)
                except (ConnectionError,BrokenPipeError):pass
        def do_HEAD(self):self.route(False)
        def do_GET(self):self.route(True)
    with ThreadingHTTPServer((a.bind,a.port),H) as s:
        print('Public Party Lab site on port',s.server_port,prefix,flush=True)
        try:s.serve_forever()
        except KeyboardInterrupt:pass
if __name__=='__main__':main()
