#!/usr/bin/env python3
# PORT BY ONYX$OUL-1
"""Open one personal Party Lab HTML on this computer. No packages, public listener, directory listing or Internet access."""
import argparse, shutil, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('html', nargs='?', type=Path, help='your personal exported .html (default: alongside this launcher)')
    ap.add_argument('--port', type=int, default=8784, help='loopback port; keep the same port for local saves')
    ap.add_argument('--no-open', action='store_true', help='only print the local URL')
    a = ap.parse_args()
    file = a.html
    if file is None:
        matches = sorted(Path(__file__).resolve().parent.glob('BombSquad-Party-Lab-Offline*.html'))
        if len(matches) != 1: ap.error('Pass the path to ONE personal HTML, e.g. python3 play-offline.py "BombSquad-Party-Lab-Offline.html"')
        file = matches[0]
    file = file.expanduser().resolve()
    if file.suffix.lower() != '.html' or not file.is_file(): ap.error('Not an HTML file: ' + str(file))
    with file.open('rb') as f:
        if b'BA-PERSONAL-HTML-4' not in f.read(2048): ap.error('Choose a personal Party Lab export, not the public website.')
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args): pass
        def send_page(self, body):
            if self.headers.get('Host') not in {f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'}: self.send_error(403); return
            if urlsplit(self.path).path != '/' or self.headers.get('Sec-Fetch-Site') in ('cross-site','same-site'): self.send_error(404); return
            self.send_response(200)
            for k,v in {'Content-Type':'text/html; charset=utf-8','Content-Length':str(file.stat().st_size),'Cache-Control':'private, no-store','Cross-Origin-Opener-Policy':'same-origin','Cross-Origin-Embedder-Policy':'require-corp','Cross-Origin-Resource-Policy':'same-origin','Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY'}.items(): self.send_header(k,v)
            self.end_headers()
            if body:
                try:
                    with file.open('rb') as f: shutil.copyfileobj(f,self.wfile,256*1024)
                except (BrokenPipeError,ConnectionResetError): pass
        def do_GET(self): self.send_page(True)
        def do_HEAD(self): self.send_page(False)
    with ThreadingHTTPServer(('127.0.0.1',a.port),Handler) as server:
        address=f'http://127.0.0.1:{server.server_port}/'; print('Playing from your personal HTML: '+address+'\nKeep this terminal open. Ctrl+C stops it.',flush=True)
        if not a.no_open: webbrowser.open(address)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
if __name__ == '__main__': main()
