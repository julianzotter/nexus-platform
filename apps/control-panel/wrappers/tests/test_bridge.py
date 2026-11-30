"""Synthetic local HTTP contract tests. Never target the user's production stack."""
import copy, http.client, json, secrets, tempfile, threading, unittest, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bridge as b

class FixtureHandler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.server.calls.append(req)
        method=req['method']; p=req['params']; mode=self.server.mode
        ok=(self.path=='/mcp' and self.headers.get('Authorization')=='Bearer '+self.server.token and self.headers.get('MCP-Protocol-Version')==b.PROTOCOL and self.headers.get('Mcp-Method')==method and p['_meta'][b.META]==b.PROTOCOL)
        if method=='tools/call':ok=ok and self.headers.get('Mcp-Name')==p.get('name')
        if not ok:self.send_error(403);return
        if mode=='upstream_auth':self.send_error(401);return
        if mode=='redirect':self.send_response(302);self.send_header('Location','/not-mcp');self.end_headers();return
        if method=='tools/list':
            tools=[]
            for name,args in b.ALLOWED.items():
                props={k:{'type':'integer' if isinstance(v,int) else 'string'} for k,v in args.items()}
                if name=='work_list':props['limit'].update(minimum=1,maximum=500)
                tools.append({'name':name,'inputSchema':{'type':'object','additionalProperties':False,'properties':props},'annotations':{'readOnlyHint':True}})
            tools.append({'name':'local_llm','inputSchema':{'type':'object'},'annotations':{'readOnlyHint':True}})
            if mode=='schema_drift':tools[0]['inputSchema']['additionalProperties']=True
            if mode=='duplicate':tools.append(copy.deepcopy(tools[0]))
            if mode=='missing':tools=tools[1:]
            result={'tools':tools}
        elif method=='tools/call':
            result={'structuredContent':{'fixture':True,'tool':p['name'],'arguments':p['arguments']},'isError':mode=='tool_error'}
        else:self.send_error(404);return
        raw=b.dumps({'jsonrpc':'2.0','id':'wrong' if mode=='wrong_id' else req['id'],'result':result})
        self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)

class BridgeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.root=Path(cls.tmp.name); cls.path=cls.root/'panel_state.json';cls.side=cls.root/'panel_state.json.sha256';cls.token=secrets.token_hex(32); cls.mcp_token=secrets.token_hex(32);cls.token_path=cls.root/'fixture-token.txt';cls.token_path.write_text(cls.mcp_token)
        cls.up=ThreadingHTTPServer(('127.0.0.1',0),FixtureHandler);cls.up.token=cls.mcp_token;cls.up.mode='ok';cls.up.calls=[];cls.up.daemon_threads=True
        threading.Thread(target=cls.up.serve_forever,daemon=True).start()
        cls.s=b.Server(0,cls.path,cls.token,b.MCP(cls.token_path,f'http://127.0.0.1:{cls.up.server_port}/mcp'),b.ROOT/'localhost_mcp_sse_bridge.html',poll_s=.05)
        threading.Thread(target=cls.s.serve_forever,daemon=True).start()
    @classmethod
    def tearDownClass(cls):
        for server in (cls.s,cls.up):server.shutdown();server.server_close()
        cls.tmp.cleanup()
    def setUp(self):
        self.up.mode='ok';self.up.calls.clear();self.token_path.write_text(self.mcp_token)
        self.fixture={'schemaVersion':'4.2.0','asOf':'2025-01-01T00:00:00Z','projects':[{'id':'P','title':'Fixture','state':'GREEN'}],'orders':[['WO-T','P0','P','Fixture','TEST','TEST','GREEN','NONE','TEST']]}
        self.write(self.fixture)
    def write(self,x,side=True):
        raw=b.dumps(x); self.path.write_bytes(raw)
        if side:self.side.write_text(b.sha(raw)+'  '+self.path.name+'\n')
        elif self.side.exists():self.side.unlink()
        return raw
    def request(self,path,method='GET',data=None,headers=None,auth=True):
        c=http.client.HTTPConnection('127.0.0.1',self.s.server_port,timeout=4)
        h={'Authorization':'Bearer '+self.token} if auth else {}
        if data is not None:h['Content-Type']='application/json'
        h.update(headers or {});c.request(method,path,body=data,headers=h);r=c.getresponse();v=(r.status,dict(r.getheaders()),r.read());c.close();return v
    def call(self,name,args):return self.request('/api/mcp/call','POST',b.dumps({'name':name,'arguments':args}))
    def test_html(self):
        status,h,raw=self.request('/',auth=False);self.assertEqual(status,200);self.assertIn(b'2.3.0',raw);self.assertNotIn(self.token.encode(),raw);self.assertEqual(h['X-Frame-Options'],'DENY')
    def test_auth_missing(self):self.assertEqual(self.request('/api/panel',auth=False)[0],401)
    def test_auth_wrong(self):self.assertEqual(self.request('/api/panel',headers={'Authorization':'Bearer bad'})[0],401)
    def test_host(self):self.assertEqual(self.request('/api/panel',headers={'Host':'evil.invalid'})[0],403)
    def test_origin(self):self.assertEqual(self.request('/api/panel',headers={'Origin':'https://evil.invalid'})[0],403)
    def test_cross_site(self):self.assertEqual(self.request('/api/panel',headers={'Sec-Fetch-Site':'cross-site'})[0],403)
    def test_forwarding(self):self.assertEqual(self.request('/api/panel',headers={'X-Forwarded-For':'10.1.2.3'})[0],403)
    def test_bytehash_and_etag(self):
        st,h,raw=self.request('/api/panel');self.assertEqual(st,200);self.assertEqual(h['ETag'],'"'+b.sha(raw)+'"');self.assertEqual(h['X-Nexus-Integrity'],'SIDECAR_BYTE_MATCH');self.assertEqual(json.loads(raw),self.fixture)
        st2,h2,raw2=self.request('/api/panel',headers={'If-None-Match':h['ETag']});self.assertEqual((st2,raw2),(304,b''));self.assertEqual(h2['ETag'],h['ETag'])
    def test_sidecar_changes_on_304(self):
        st,h,_=self.request('/api/panel');self.side.unlink();st2,h2,_=self.request('/api/panel',headers={'If-None-Match':h['ETag']});self.assertEqual(st2,304);self.assertEqual(h2['X-Nexus-Integrity'],'BYTE_HASH_ONLY')
    def test_hash_mismatch(self):self.side.write_text('0'*64);self.assertEqual(self.request('/api/panel')[0],409)
    def test_missing_file(self):self.path.unlink();self.assertEqual(self.request('/api/panel')[0],503)
    def test_corrupt_file(self):self.path.write_bytes(b'{broken');self.assertEqual(self.request('/api/panel')[0],503)
    def test_duplicate_row(self):self.fixture['orders']*=2;self.write(self.fixture);self.assertEqual(self.request('/api/panel')[0],503)
    def test_duplicate_json_key(self):self.path.write_bytes(b'{"a":1,"a":2}');self.assertEqual(self.request('/api/panel')[0],503)
    def test_envelope(self):
        self.write({'schema':'nexus-local-panel/1','sources':{'control':{'status':'OK','as_of':self.fixture['asOf'],'data':{'panel_version':'4.2.0','projects':self.fixture['projects'],'orders':[dict(zip(b.KEYS,self.fixture['orders'][0]))]}}}});self.assertEqual(self.request('/api/panel')[0],200)
    def test_discovery(self):
        st,_,raw=self.request('/api/mcp/tools');self.assertEqual(st,200);r=json.loads(raw);self.assertEqual(r['excluded_count'],1);self.assertEqual([t['status'] for t in r['tools']],['AVAILABLE']*3);self.assertEqual(self.up.calls[0]['method'],'tools/list')
    def test_tool_call(self):
        st,_,raw=self.call('work_list',b.ALLOWED['work_list']);self.assertEqual(st,200);r=json.loads(raw);self.assertEqual(r['status'],'TOOL_RESPONSE');self.assertEqual(r['receipt']['result_sha256'],b.sha(b.dumps(r['result'])));self.assertEqual([x['method'] for x in self.up.calls],['tools/list','tools/call'])
    def test_non_allowlisted(self):self.assertEqual(self.call('local_llm',{'prompt':'test'})[0],403);self.assertFalse(self.up.calls)
    def test_args_scope(self):self.assertEqual(self.call('work_list',{'subdir':'..','pattern':'*','limit':500})[0],403);self.assertFalse(self.up.calls)
    def test_schema_drift(self):self.up.mode='schema_drift';self.assertEqual(self.call('panel_state',{})[0],409);self.assertEqual(len(self.up.calls),1)
    def test_missing_tool(self):self.up.mode='missing';self.assertEqual(self.call('panel_state',{})[0],409)
    def test_duplicate_tool(self):self.up.mode='duplicate';self.assertEqual(self.request('/api/mcp/tools')[0],502)
    def test_rpc_id(self):self.up.mode='wrong_id';self.assertEqual(self.request('/api/mcp/tools')[0],502)
    def test_tool_error(self):self.up.mode='tool_error';self.assertEqual(self.call('panel_state',{})[0],502)
    def test_upstream_auth(self):self.up.mode='upstream_auth';self.assertEqual(self.request('/api/mcp/tools')[0],502)
    def test_redirect(self):self.up.mode='redirect';self.assertEqual(self.request('/api/mcp/tools')[0],502)
    def test_token_missing(self):self.token_path.unlink();self.assertEqual(self.request('/api/mcp/tools')[0],503)
    def test_body_limit(self):self.assertEqual(self.request('/api/mcp/call','POST',b'x'*4097)[0],413)
    def test_no_mutation(self):self.assertEqual(self.request('/api/write','POST',b'{}')[0],404)
    def test_no_external_upstream(self):
        with self.assertRaises(ValueError):b.MCP(self.token_path,'https://example.invalid/mcp')
    def test_sse_actual_delta(self):
        c=http.client.HTTPConnection('127.0.0.1',self.s.server_port,timeout=4)
        c.request('GET','/api/events',headers={'Authorization':'Bearer '+self.token});r=c.getresponse();self.assertEqual(r.status,200)
        def event():
            a=r.fp.readline().decode().strip();d=json.loads(r.fp.readline().decode()[6:]);r.fp.readline();return a,d
        first,d=event();self.assertEqual(first,'event: change');self.assertEqual(d['sha256'],b.sha(self.path.read_bytes()))
        self.fixture['orders'][0][3]='Changed';raw=self.write(self.fixture)
        for _ in range(3):
            name,x=event()
            if name=='event: change' and x['sha256']==b.sha(raw):break
        else:self.fail('no changed event')
        self.side.write_text('0'*64)
        name,x=event();self.assertEqual(name,'event: invalid');self.assertEqual(x['error'],'SIDECAR_HASH_MISMATCH');r.close();c.close()
    def test_port_collision(self):
        with self.assertRaises(OSError):b.Server(self.s.server_port,self.path,self.token,self.s.mcp,self.s.html)

if __name__=='__main__':unittest.main()
