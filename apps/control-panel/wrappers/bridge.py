"""NEXUS v2.3 read-only review adapter. No SSOT writes or arbitrary tool dispatch."""
from __future__ import annotations
import argparse, hashlib, hmac, json, os, re, secrets, sys, threading, time, urllib.request, urllib.error, webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

VERSION='2.3.0'
PORT=8784
GATEWAY='http://127.0.0.1:8766/mcp'
PROTOCOL='2026-07-28'
META='io.modelcontextprotocol/protocolVersion'
MAX=10*1024*1024
TOOL_MAX=512*1024
ROOT=Path(__file__).resolve().parent
ALLOWED={'panel_state':{},'nexus_status':{},'work_list':{'subdir':'.','pattern':'*.md','limit':20}}
KEYS=('id','prio','project','title','creator','assignee','state','ack','next')
HEX=re.compile(r'^[a-f0-9]{32,128}$')
def utc():return datetime.now(timezone.utc).isoformat()
def sha(data):return hashlib.sha256(data).hexdigest()
def dumps(obj):return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
class Fault(Exception):
    def __init__(self,code,status=400): super().__init__(code);self.status=status

def strict_json(raw):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate key')
            out[k]=v
        return out
    return json.loads(raw.decode('utf-8-sig'),object_pairs_hook=pairs,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite')))

def bounded_read(p,limit):
    with p.open('rb') as f:b=f.read(limit+1)
    if len(b)>limit:raise Fault('FILE_TOO_LARGE',413)
    return b

def validate_rows(data, mapped=False):
    projects=data.get('projects');orders=data.get('orders')
    if not isinstance(projects,list) or not isinstance(orders,list) or len(projects)>2000 or len(orders)>10000:raise ValueError('row limit')
    ids=set()
    for project in projects:
        if not isinstance(project,dict) or not isinstance(project.get('id'),str) or not project['id'] or project['id'] in ids or not isinstance(project.get('title'),str) or not project['title']:raise ValueError('project identity')
        ids.add(project['id'])
    ids=set()
    for row in orders:
        if mapped:
            if not isinstance(row,dict):raise ValueError('order object')
            row=[row.get(k) for k in KEYS]
        if not isinstance(row,list) or len(row)!=9 or not isinstance(row[0],str) or not row[0] or row[0] in ids or any(x is not None and not isinstance(x,str) for x in row):raise ValueError('order identity')
        ids.add(row[0])

def snapshot(p):
    try:
        b=bounded_read(p,MAX);v=strict_json(b)
        if not isinstance(v,dict):raise ValueError()
        if v.get('schema')=='nexus-local-panel/1':
            sources=v.get('sources');c=sources.get('control') if isinstance(sources,dict) else None
            if not isinstance(c,dict):raise ValueError()
            d=c.get('data')
            if d is not None:
                if not isinstance(d,dict) or d.get('panel_version') not in ('4.1.0','4.2.0'):raise ValueError()
                validate_rows(d,True)
        elif v.get('schemaVersion') in ('4.1.0','4.2.0'):
            validate_rows(v)
        else:raise ValueError()
        digest=sha(b);side=p.with_name(p.name+'.sha256');integrity='BYTE_HASH_ONLY'
        try: raw=bounded_read(side,512).decode('utf-8').strip()
        except FileNotFoundError:raw=None
        if raw is not None:
            m=re.fullmatch(r'([a-fA-F0-9]{64})(?:\s+\*?([^\r\n]+))?',raw)
            if not m or (m[2] is not None and m[2]!=p.name) or not hmac.compare_digest(m[1].lower(),digest):raise Fault('SIDECAR_HASH_MISMATCH',409)
            integrity='SIDECAR_BYTE_MATCH'
        return b,digest,integrity
    except Fault:raise
    except (OSError,UnicodeError,ValueError,TypeError):raise Fault('SNAPSHOT_UNAVAILABLE_OR_INVALID',503)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise Fault('UPSTREAM_REDIRECT_REJECTED',502)
class MCP:
    def __init__(self,token_path,url=GATEWAY):
        if not re.fullmatch(r'http://127\.0\.0\.1:[1-9][0-9]{0,4}/mcp',url):raise ValueError('loopback MCP endpoint required')
        self.token_path=token_path;self.url=url
    def rpc(self,method,params):
        try:token=bounded_read(self.token_path,512).decode('ascii').strip()
        except (OSError,UnicodeError,Fault):raise Fault('MCP_TOKEN_UNAVAILABLE',503)
        if not HEX.fullmatch(token):raise Fault('MCP_TOKEN_INVALID',503)
        rid=secrets.token_hex(12);payload={'jsonrpc':'2.0','id':rid,'method':method,'params':{**params,'_meta':{META:PROTOCOL}}}
        hdr={'Authorization':'Bearer '+token,'Content-Type':'application/json','Accept':'application/json','MCP-Protocol-Version':PROTOCOL,'Mcp-Method':method}
        if method=='tools/call':hdr['Mcp-Name']=params['name']
        started=time.monotonic()
        try:
            # No environment proxy, redirects or externally supplied URL.
            op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
            with op.open(urllib.request.Request(self.url,data=dumps(payload),headers=hdr,method='POST'),timeout=8) as r:
                if r.headers.get_content_type()!='application/json':raise Fault('MCP_CONTENT_TYPE',502)
                raw=r.read(TOOL_MAX+1)
            if len(raw)>TOOL_MAX:raise Fault('MCP_RESPONSE_LIMIT',502)
            x=strict_json(raw)
            if not isinstance(x,dict) or x.get('jsonrpc')!='2.0' or x.get('id')!=rid or 'error' in x or not isinstance(x.get('result'),dict):raise Fault('MCP_RPC_ERROR',502)
            return x['result'],{'observed_at':utc(),'elapsed_ms':round((time.monotonic()-started)*1000,3),'raw_response_sha256':sha(raw),'protocol':PROTOCOL,'method':method,'authority':'NOT_INFERRED'}
        except Fault:raise
        except urllib.error.HTTPError as e:raise Fault('MCP_HTTP_'+str(e.code),502)
        except (OSError,ValueError,TypeError,UnicodeError):raise Fault('MCP_UNAVAILABLE_OR_INVALID',502)
    def discovery(self):
        r,receipt=self.rpc('tools/list',{});tools=r.get('tools')
        if not isinstance(tools,list) or len(tools)>200:raise Fault('BLOCKED_INVALID_SCHEMA',502)
        by={}
        for t in tools:
            if not isinstance(t,dict) or not isinstance(t.get('name'),str) or t['name'] in by:raise Fault('BLOCKED_INVALID_SCHEMA',502)
            by[t['name']]=t
        enabled=[]
        for name,args in ALLOWED.items():
            t=by.get(name,{});s=t.get('inputSchema',{});p=s.get('properties',{}) if isinstance(s,dict) else {}
            ok=(isinstance(s,dict) and s.get('type')=='object' and s.get('additionalProperties') is False and isinstance(p,dict) and set(p)==set(args) and not s.get('required') and isinstance(t.get('annotations'),dict) and t['annotations'].get('readOnlyHint') is True)
            if ok and name=='work_list':
                ok=all(isinstance(p[k],dict) and p[k].get('type')==typ for k,typ in [('subdir','string'),('pattern','string'),('limit','integer')]) and p['limit'].get('minimum')==1 and p['limit'].get('maximum')==500
            enabled.append({'name':name,'status':'AVAILABLE' if ok else 'BLOCKED_INVALID_SCHEMA','arguments':args,'input_schema':s if ok else None})
        return {'tools':enabled,'advertised_count':len(tools),'excluded_count':len(set(by)-set(ALLOWED)),'receipt':receipt,'scope':'READ_ONLY_ALLOWLIST'}
    def call(self,name,args):
        if not isinstance(name,str) or name not in ALLOWED or not isinstance(args,dict) or dumps(args)!=dumps(ALLOWED[name]):raise Fault('TOOL_OR_ARGUMENTS_NOT_ALLOWED',403)
        d=self.discovery()
        if not any(t['name']==name and t['status']=='AVAILABLE' for t in d['tools']):raise Fault('BLOCKED_INVALID_SCHEMA',409)
        r,receipt=self.rpc('tools/call',{'name':name,'arguments':args})
        if r.get('isError') is not False or not isinstance(r.get('structuredContent'),dict):raise Fault('MCP_TOOL_ERROR',502)
        out=r['structuredContent'];receipt.update({'tool':name,'arguments_sha256':sha(dumps(args)),'result_sha256':sha(dumps(out))})
        return {'status':'TOOL_RESPONSE','result':out,'receipt':receipt,'release':'NO_RELEASE'}

class Server(ThreadingHTTPServer):
    daemon_threads=True;allow_reuse_address=False
    def __init__(self,port,path,token,mcp,html,extension_id=None,poll_s=2):
        self.path=path;self.token=token;self.mcp=mcp;self.html=html;self.extension_origin='chrome-extension://'+extension_id if extension_id else None;self.poll_s=poll_s;self.slots=threading.BoundedSemaphore(3)
        super().__init__(('127.0.0.1',port),Handler,bind_and_activate=False)
        try:
            if os.name=='nt':
                import socket
                self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
            self.server_bind();self.server_activate()
        except OSError:self.server_close();raise
        self.host='127.0.0.1:'+str(self.server_port);self.origin='http://'+self.host
class Handler(BaseHTTPRequestHandler):
    timeout=12;server_version='NEXUS-review';sys_version=''
    def log_message(self,*a):pass
    def guard(self,auth=True):
        s=self.server;orig=self.headers.get('Origin')
        if self.client_address[0]!='127.0.0.1' or self.headers.get_all('Host')!=[s.host] or self.headers.get('Forwarded') or self.headers.get('X-Forwarded-For'):raise Fault('HOST_REJECTED',403)
        if orig is not None and orig not in {s.origin,s.extension_origin}:raise Fault('ORIGIN_REJECTED',403)
        if self.headers.get('Sec-Fetch-Site')=='cross-site' and not (s.extension_origin and orig==s.extension_origin):raise Fault('CROSS_SITE_REJECTED',403)
        if auth and not hmac.compare_digest(self.headers.get('Authorization','').encode('utf-8'),('Bearer '+s.token).encode('utf-8')):raise Fault('UNAUTHORIZED',401)
    def headers_base(self,code,ctype,extra=None):
        self.send_response(code);self.send_header('Content-Type',ctype)
        for k,v in {'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY','Content-Security-Policy':"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self' https://api.github.com; img-src data: blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",**(extra or {})}.items():self.send_header(k,v)
        if self.server.extension_origin and self.headers.get('Origin')==self.server.extension_origin:
            self.send_header('Access-Control-Allow-Origin',self.server.extension_origin);self.send_header('Vary','Origin');self.send_header('Access-Control-Expose-Headers','ETag, X-Nexus-Integrity')
    def send(self,code,b=b'',ctype='application/json; charset=utf-8',extra=None):
        self.headers_base(code,ctype,extra);self.send_header('Content-Length',str(len(b)));self.end_headers()
        if b:self.wfile.write(b)
    def json(self,code,x):self.send(code,dumps(x))
    def do_OPTIONS(self):
        try:
            self.guard(False)
            if not self.server.extension_origin or self.headers.get('Origin')!=self.server.extension_origin or self.path not in {'/api/panel','/api/mcp/tools','/api/mcp/call','/api/events'}:raise Fault('PREFLIGHT_DENIED',403)
            self.send(204,extra={'Access-Control-Allow-Methods':'GET, POST','Access-Control-Allow-Headers':'Authorization, Content-Type, If-None-Match','Access-Control-Max-Age':'60'})
        except Fault as e:self.json(e.status,{'error':str(e)})
    def do_GET(self):
        try:
            self.guard(self.path!='/')
            if self.path=='/':return self.send(200,self.server.html.read_bytes(),'text/html; charset=utf-8')
            if self.path=='/api/panel':
                b,d,i=snapshot(self.server.path);h={'ETag':'"'+d+'"','X-Nexus-Integrity':i}
                return self.send(304 if self.headers.get('If-None-Match')==h['ETag'] else 200,b'' if self.headers.get('If-None-Match')==h['ETag'] else b,extra=h)
            if self.path=='/api/mcp/tools':return self.json(200,self.server.mcp.discovery())
            if self.path=='/api/events':return self.events()
            raise Fault('NOT_FOUND',404)
        except Fault as e:self.json(e.status,{'error':str(e)})
        except (OSError,ValueError,TypeError,AttributeError):self.json(500,{'error':'LOCAL_OPERATION_FAILED'})
    def events(self):
        if not self.server.slots.acquire(False):raise Fault('STREAM_LIMIT',429)
        try:
            self.headers_base(200,'text/event-stream; charset=utf-8',{'Connection':'close'});self.end_headers();self.close_connection=True;last=None;start=time.monotonic();sent=0
            while time.monotonic()-start<55:
                try:
                    _,d,i=snapshot(self.server.path);key=('change',d,i);payload={'sha256':d,'integrity':i,'observed_at':utc()}
                except Fault as e:key=('invalid',str(e));payload={'error':str(e),'observed_at':utc()}
                if key!=last or time.monotonic()-sent>10:
                    ev=key[0] if key!=last else 'tick';self.wfile.write(b'event: '+ev.encode()+b'\ndata: '+dumps(payload)+b'\n\n');self.wfile.flush();last=key;sent=time.monotonic()
                time.sleep(self.server.poll_s)
        except OSError:pass
        finally:self.server.slots.release()
    def do_POST(self):
        try:
            self.guard()
            if self.path!='/api/mcp/call':raise Fault('NOT_FOUND',404)
            if self.headers.get('Transfer-Encoding') or self.headers.get('Content-Type','').split(';')[0]!='application/json':raise Fault('INVALID_REQUEST',415)
            length=self.headers.get('Content-Length','');
            if not length.isdigit() or not 0<int(length)<=4096:raise Fault('BODY_LIMIT',413)
            body=strict_json(self.rfile.read(int(length)))
            if not isinstance(body,dict) or set(body)!={'name','arguments'}:raise Fault('INVALID_BODY')
            return self.json(200,self.server.mcp.call(body['name'],body['arguments']))
        except Fault as e:self.json(e.status,{'error':str(e)})
        except (ValueError,UnicodeError,TypeError):self.json(400,{'error':'INVALID_JSON'})
        except (OSError,AttributeError):self.json(500,{'error':'LOCAL_OPERATION_FAILED'})

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--mcp-token-file',type=Path,required=True);p.add_argument('--no-browser',action='store_true');a=p.parse_args()
    if a.snapshot.name not in {'panel_state.json','control-data.json'}:p.error('Nur vorhandener Panel-Export als Datenquelle.')
    # Explicit user pairing uses a fresh bridge-only token, never the upstream token.
    token=secrets.token_hex(32)
    s=Server(PORT,a.snapshot,token,MCP(a.mcp_token_file),ROOT/'localhost_mcp_sse_bridge.html')
    print('NEXUS REVIEW http://127.0.0.1:8784/ | read only | Ctrl+C stop | keine Cloud-Freigabe',flush=True)
    if not a.no_browser:webbrowser.open(s.origin+'/#t='+token)
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.server_close()
if __name__=='__main__':main()
