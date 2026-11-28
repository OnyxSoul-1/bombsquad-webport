#!/usr/bin/env python3
# PORT BY ONYX$OUL-1 | Python 3.8+, stdlib only. Offline even on first launch.
"""Serve one personal game on loopback. --lan separately enables an input-only pad on ONE private IPv4 interface."""
import argparse, collections, hmac, ipaddress, json, re, secrets, shutil, socket, subprocess, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
PAD_HTML = '__INLINE_PAD_PAGE__'  # replaced with the public controller page at build time
LAN_RANGES=tuple(map(ipaddress.IPv4Network, ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16','169.254.0.0/16')))
def local_ip(text):
    try:return any(ipaddress.IPv4Address(text) in n for n in LAN_RANGES)
    except ValueError:return False

def interfaces():
    found=[]
    try:
        for dev in json.loads(subprocess.check_output(['ip','-j','-4','addr','show','up'],stderr=subprocess.DEVNULL,timeout=2)):
            for a in dev['addr_info']:
                if local_ip(a['local']):found.append((dev['ifname'],a['local']))
    except (ValueError,KeyError,OSError,subprocess.SubprocessError):pass
    if not found:
        try:found=[('network',i[4][0]) for i in socket.getaddrinfo(socket.gethostname(),None,socket.AF_INET) if local_ip(i[4][0])]
        except OSError:pass
    return sorted(set(found),key=lambda x:(not x[0].startswith(('wl','wi')),x[0].startswith(('br','docker','tun','veth','lxd')),x))

class Link:
    def __init__(self):
        self.pin=f'{secrets.randbelow(1000000):06d}';self.key=secrets.token_hex(24);self.condition=threading.Condition();self.seq=0;self.history=collections.deque(maxlen=1200);self.pads={};self.fail=collections.deque(maxlen=200);self.hosts=0;self.address='';self.serial=0
    def emit(self,*message):
        self.seq+=1;self.history.append((self.seq,message));self.condition.notify_all()
    def stop(self,token):
        p=self.pads.pop(token,None)
        if p:self.emit('gone',p['id'])
    def prune(self):
        now=time.monotonic()
        for k,p in list(self.pads.items()):
            if now-p['seen']>7:self.stop(k)
            elif now-p['seen']>1.3 and p['state']!=[0,0,0]:p['state']=[0,0,0];self.emit('input',p['id'],p['state'])
    def snapshot(self):return ['hello',self.address,self.pin,[[p['id'],p['state']] for p in self.pads.values()]]

class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1';wbufsize=0;disable_nagle_algorithm=True;timeout=7
    def log_message(self,*_):pass
    def headers_for(self,status,kind,size=None):
        self.send_response(status)
        h={'Content-Type':kind,'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY','Cross-Origin-Resource-Policy':'same-origin'}
        if self.server.kind=='host':h.update({'Cross-Origin-Opener-Policy':'same-origin','Cross-Origin-Embedder-Policy':'require-corp'})
        if size is not None:h['Content-Length']=str(size)
        for k,v in h.items():self.send_header(k,v)
        self.end_headers()
    def reply(self,status,doc):
        b=json.dumps(doc,separators=(',',':')).encode();self.headers_for(status,'application/json',len(b));
        if self.command!='HEAD':self.wfile.write(b)
    def deny(self,status,text):self.close_connection=True;self.reply(status,{'error':text})
    def allowed(self):
        ip,port=self.server.server_address;names={f'{ip}:{port}'}
        if self.server.kind=='host':names.add(f'localhost:{port}')
        host=self.headers.get('Host');origin=self.headers.get('Origin')
        if host not in names or self.headers.get('Sec-Fetch-Site') in ('cross-site','same-site') or (origin and origin!='http://'+host) or (self.server.kind=='pad' and not local_ip(self.client_address[0])):
            self.deny(403,'Local requests only.');return False
        return True
    def do_HEAD(self):self.page(False)
    def do_GET(self):self.page(True)
    def page(self,body):
        if not self.allowed():return
        s=self.server;u=urlsplit(self.path);link=s.link
        if self.path in ('/','/pad') and s.kind=='pad':
            b=PAD_HTML.encode();self.headers_for(200,'text/html; charset=utf-8',len(b));
            if body:self.wfile.write(b)
        elif s.kind=='host' and getattr(s,'public',None) and u.path in s.public:
            self.static(s.public[u.path],body)
        elif self.path=='/' and s.kind=='host' and s.file is not None:
            self.headers_for(200,'text/html; charset=utf-8',s.file.stat().st_size)
            if body:
                try:
                    with s.file.open('rb') as f:shutil.copyfileobj(f,self.wfile,256*1024)
                except (BrokenPipeError,ConnectionResetError):pass
        elif body and s.kind=='host' and link and u.path=='/host/events' and hmac.compare_digest(parse_qs(u.query).get('key',[''])[0],link.key):
            self.events(link)
        else:self.deny(404,'Not found. This address never lists files.')
    def static(self,file,body):
        mime={'.html':'text/html; charset=utf-8','.mjs':'text/javascript','.js':'text/javascript','.css':'text/css','.wasm':'application/wasm','.json':'application/json','.txt':'text/plain; charset=utf-8','.py':'application/octet-stream','.zip':'application/zip'}.get(file.suffix,'application/octet-stream')
        self.headers_for(200,mime,file.stat().st_size)
        if body:
            try:
                with file.open('rb') as f:shutil.copyfileobj(f,self.wfile,256*1024)
            except (BrokenPipeError,ConnectionResetError):pass
    def events(self,l):
        # Only the loopback owner gets the PIN and controller events. History never contains game data.
        with l.condition:
            if l.hosts:self.deny(409,'Keep just one host tab open.');return
            l.hosts+=1;cursor=l.seq;hello=l.snapshot()
        def send(doc):self.wfile.write(b'data: '+json.dumps(doc,separators=(',',':')).encode()+b'\n\n')
        try:
            self.headers_for(200,'text/event-stream');self.close_connection=True;send(hello)
            while True:
                with l.condition:
                    l.prune()
                    if l.seq==cursor:l.condition.wait(.55)
                    if l.history and cursor<l.history[0][0]-1:todo=[l.snapshot()]
                    else:todo=[v for n,v in l.history if n>cursor]
                    cursor=l.seq
                if todo:
                    for v in todo:send(v)
                else:self.wfile.write(b': local heartbeat\n\n')
        except (BrokenPipeError,ConnectionError,OSError):pass
        finally:
            with l.condition:l.hosts-=1
    def do_POST(self):
        if not self.allowed():return
        if self.headers.get('Origin')!='http://'+self.headers['Host'] or self.headers.get_content_type()!='application/json' or self.headers.get('Transfer-Encoding'):
            self.deny(403,'Same-origin JSON required.');return
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 1<=n<=1500:raise ValueError()
            d=json.loads(self.rfile.read(n));assert isinstance(d,dict)
        except (ValueError,AssertionError,OSError):self.deny(400,'Invalid message.');return
        l=self.server.link
        if l is None:self.deny(404,'Solo mode.');return
        with l.condition:
            l.prune();now=time.monotonic();ip=self.client_address[0]
            if self.server.kind=='host':
                if self.path!='/host/pad' or d.get('key')!=l.key:self.deny(403,'Not permitted.');return
                for k,p in list(l.pads.items()):
                    if p['id']==d.get('id'):
                        if d.get('kick') is True:l.stop(k)
                        elif type(d.get('slot')) is int and 1<=d['slot']<=8:p['slot']=d['slot']
                self.reply(200,{});return
            if self.path=='/join':
                while l.fail and now-l.fail[0][0]>60:l.fail.popleft()
                if len(l.fail)>=80 or sum(a==ip for _,a in l.fail)>=8:self.deny(429,'Too many attempts. Wait one minute.');return
                if not isinstance(d.get('pin'),str) or not re.fullmatch(r'[0-9]{6}',d['pin']) or not hmac.compare_digest(d['pin'],l.pin):l.fail.append((now,ip));self.deny(403,'Wrong PIN. Check the six digits on the host.');return
                if not l.hosts:self.deny(409,'Open the printed HOST GAME address on Linux first.');return
                if len(l.pads)>=8:self.deny(409,'All eight LAN pads are in use.');return
                tok=secrets.token_urlsafe(24);l.serial+=1;l.pads[tok]={'id':l.serial,'state':[0,0,0],'seen':now,'slot':0,'from':ip,'credit':150,'stamp':now};l.emit('new',l.serial);self.reply(200,{'token':tok});return
            if self.path not in ('/input','/leave'):self.deny(404,'Controller endpoints only.');return
            tok=d.get('token');p=l.pads.get(tok) if isinstance(tok,str) else None
            if not p or p['from']!=ip:self.deny(403,'Pad expired or disconnected.');return
            if self.path=='/leave':l.stop(tok);self.reply(200,{});return
            batch=d.get('batch');ok=isinstance(batch,list) and 1<=len(batch)<=20 and all(isinstance(s,list) and len(s)==3 and all(type(v) is int for v in s) and abs(s[0])<=100 and abs(s[1])<=100 and 0<=s[2]<=31 for s in batch)
            if not ok:self.deny(400,'Invalid controller sample.');return
            p['credit']=min(150,p['credit']+150*(now-p['stamp']));p['stamp']=now
            if p['credit']<len(batch):self.deny(429,'Too many controller samples.');return
            p['credit']-=len(batch);p['seen']=now
            for s in batch:
                if s!=p['state']:p['state']=s;l.emit('input',p['id'],s)
            self.reply(200,{'slot':p['slot']})

def main(public=None):
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('html',nargs='?',type=Path);ap.add_argument('--lan',action='store_true',help='enable Chromebook/phone controllers on trusted private Wi-Fi');ap.add_argument('--ip',help='host Wi-Fi IPv4 address to bind (implies --lan)');ap.add_argument('--port',type=int,default=8784);ap.add_argument('--pad-port',type=int,default=8785);ap.add_argument('--no-open',action='store_true');ap.add_argument('--show-ips',action='store_true');a=ap.parse_args();devs=interfaces() if a.lan or a.ip or a.show_ips else []
    if a.show_ips:
        for dev,addr in devs:print(dev,addr)
        return
    file=None
    if public is None:
        file=a.html
        if file is None:
            fs=sorted(Path(__file__).resolve().parent.glob('BombSquad-Party-Lab-Offline*.html'))
            if len(fs)!=1:ap.error('Put one downloaded web.5 HTML next to this script, or pass its quoted filename.')
            file=fs[0]
        file=file.expanduser().resolve()
        if not file.is_file():ap.error('Personal HTML not found: '+str(file))
        with file.open('rb') as f:
            if b'BA-PERSONAL-HTML-5' not in f.read(2048):ap.error('Choose the personal HTML exported by the web.5 test site.')
    elif a.html:ap.error('Attach your .baw in the browser. To open a personal HTML, use play-offline.py instead.')
    link=Link() if a.lan or a.ip else None
    if link:
        addr=a.ip or (devs[0][1] if devs else '')
        if not local_ip(addr):ap.error('No private IPv4 interface selected. Connect to home Wi-Fi and run with --ip YOUR_WIFI_IP. No public IP or 0.0.0.0 is accepted.')
        if len(devs)>1:print('Interfaces:',', '.join(k+' '+v for k,v in devs),'| override with --ip if needed.')
    pad=None
    try:
        with ThreadingHTTPServer(('127.0.0.1',a.port),Handler) as host:
            host.kind='host';host.link=link;host.file=file;host.public=public;url=f'http://127.0.0.1:{host.server_port}/'
            if link:
                pad=ThreadingHTTPServer((addr,a.pad_port),Handler);pad.kind='pad';pad.link=link;link.address=f'http://{addr}:{pad.server_port}/';threading.Thread(target=pad.serve_forever,daemon=True).start();url+='#pads='+link.key
                print('CHROMEBOOK PAD:',link.address,'  PIN:',link.pin,'\nUse the other device’s normal browser, on the same non-guest Wi-Fi. Do not forward this port on your router.')
            print('HOST GAME:',url,'\nOnly the host sees the game. Keep terminal open; Ctrl+C stops play.',flush=True)
            if not a.no_open:webbrowser.open(url)
            host.serve_forever()
    except KeyboardInterrupt:pass
    except OSError as e:ap.exit(1,'Could not start: '+str(e)+'. Close the previous launcher, or choose another --port / --pad-port / --ip.\n')
    finally:
        if pad:pad.shutdown();pad.server_close()
if __name__=='__main__':main()
