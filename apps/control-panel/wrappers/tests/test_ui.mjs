import {readFileSync,writeFileSync,mkdtempSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import test from 'node:test';
const root=dirname(dirname(fileURLToPath(import.meta.url)));
const get=p=>readFileSync(join(root,p),'utf8');
const tmp=mkdtempSync(join(tmpdir(),'nexus-v23-'));
const pages=['standalone_js_control_panel.html','localhost_mcp_sse_bridge.html','browser_companion_preview.html'];
const js=pages.map(p=>get(p).match(/<script>([\s\S]*?)<\/script>/)[1]);
for(const [i,source] of js.entries())test(`syntax ${pages[i]}`,()=>{const p=join(tmp,`page-${i}.js`);writeFileSync(p,source);assert.equal(spawnSync(process.execPath,['--check',p],{encoding:'utf8'}).status,0);assert(!get(pages[i]).match(/<script\s+src=/i));});
function helper(source,start,end){const a=source.indexOf(start),b=source.indexOf(end,a);assert(a>=0&&b>a);return source.slice(a,b)}
const fixture=()=>({schemaVersion:'4.2.0',asOf:new Date().toISOString(),projects:[{id:'P',title:'Fixture'}],orders:[['WO','P0','P','Test','X','Y','GREEN','NONE','next']]});
for(const [i,src] of js.slice(0,2).entries()){
 const context=vm.createContext({Date,JSON,Array,Map,Set,Number,String,Object,Error,Math,VERSION:'2.3.0',KEYS:['id','prio','project','title','creator','assignee','state','ack','next'],STATES:['RED','YELLOW','GREEN','GREY'],obj:x=>x!==null&&typeof x==='object'&&!Array.isArray(x),str:x=>typeof x==='string'?x:''});
 vm.runInContext(helper(src,'function freshness(d)','function normalize(raw)')+helper(src,'function normalize(raw)','function effective(r)')+helper(src,'function effective(r)','function counts(rows)')+helper(src,'function csvCell(x)','function csvText(e)'),context);
 const n=x=>context.normalize(x);
 test(`A/B ${i} exact contract`,()=>{let d=n(fixture());assert.equal(d.orders[0].id,'WO');assert.equal(d.ttlHours,2);assert.equal(context.freshness(d),'RECENT')});
 test(`A/B ${i} stale and clock skew`,()=>{let x=fixture();x.asOf=new Date(Date.now()-3*3600000).toISOString();assert.equal(context.freshness(n(x)),'STALE');x.asOf=new Date(Date.now()+3600000).toISOString();assert.equal(context.freshness(n(x)),'CLOCK_SKEW')});
 test(`A/B ${i} schema and identity denial`,()=>{const x=fixture();x.orders.push(x.orders[0]);assert.throws(()=>n(x));assert.throws(()=>n({...fixture(),schemaVersion:'0.0'}))});
 test(`A/B ${i} import cannot be effective green`,()=>{const d=n(fixture());context.state={data:d,kind:'IMPORT',failed:false,receipt:{integrity:'SIDECAR_BYTE_MATCH'}};assert.equal(context.effective(d.orders[0]),'GREY')});
 test(`A/B ${i} csv injection guard`,()=>{assert.equal(context.csvCell('=1+1'),'"\'=1+1"');assert.equal(context.csvCell('a;b'),'"a;b"')});
 test(`A/B ${i} prior export compatibility`,()=>{assert.equal(n({version:'2.1.0',source:{},raw:fixture()}).orders.length,1)});
}
test('SSE parser handles named event with data',()=>{const c=vm.createContext({JSON});vm.runInContext(helper(js[1],'function parseSseFrame(block)','async function startStream()'),c);assert.equal(c.parseSseFrame('event: change\ndata: {"sha256":"abc"}').event,'change');assert.equal(c.parseSseFrame(': comment'),null);assert.throws(()=>c.parseSseFrame('data: {bad}'))});
test('SSE cleanup and fallback hooks are present',()=>{assert(js[1].includes('stopStream();state.epoch++'));assert(js[1].includes('streamRetry=setTimeout(startStream,5000)'));assert(js[1].includes("item.event==='change'||item.event==='invalid'"));assert(js[1].includes("X-Nexus-Integrity"));});
test('MV3 no broad host/content/native permissions',()=>{const m=JSON.parse(get('chromium_extension_sidepanel/manifest.json'));assert.equal(m.manifest_version,3);assert.equal(m.version,'2.3.0');assert.deepEqual(m.permissions,['sidePanel','contextMenus','storage']);assert(!m.host_permissions&&!m.content_scripts);assert(!m.permissions.includes('nativeMessaging'));for(const p of ['background.js','sidepanel.html','sidepanel.js','sidepanel.css'])assert(get('chromium_extension_sidepanel/'+p).length>0);});
test('Extension capture explicit selection, no URL query/hash',()=>{const mockEvent={addListener:()=>{}};const c=vm.createContext({chrome:{runtime:{onInstalled:mockEvent},action:{onClicked:mockEvent},contextMenus:{onClicked:mockEvent}},URL,crypto,Date,Promise});vm.runInContext(get('chromium_extension_sidepanel/background.js'),c);assert.equal(c.capture({menuItemId:'other',selectionText:'secret'}),null);const x=c.capture({menuItemId:'nexus_capture_selection',selectionText:'a'.repeat(16001),pageUrl:'https://example.invalid/path?private=yes#secret'});assert.equal(x.content.length,16000);assert.equal(x.source,'https://example.invalid/path');assert(x.truncated);assert.equal(x.authority,'NOT_VERIFIED')});
for(const p of ['background.js','sidepanel.js'])test(`extension syntax ${p}`,()=>{assert.equal(spawnSync(process.execPath,['--check',join(root,'chromium_extension_sidepanel',p)]).status,0)});
