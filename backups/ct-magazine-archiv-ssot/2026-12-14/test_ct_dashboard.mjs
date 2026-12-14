/**
 * Dependency-free logic/viewmodel tests for the emitted single-file dashboard.
 * Minimal DOM stubs are NOT a browser, layout engine, or accessibility audit.
 */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';

const root=path.dirname(fileURLToPath(import.meta.url));
const html=fs.readFileSync(path.join(root,'dist','index.html'),'utf8');
const scriptTags=[...html.matchAll(/<script(?: [^>]*)?>([\s\S]*?)<\/script>/g)];
const data=JSON.parse(scriptTags[0][1]);
const appScript=scriptTags.at(-1)[1];
const checks=[];
const docIds=[...html.matchAll(/\bid="([^"]+)"/g)].map(match=>match[1]);
const recordMap=new Map(data.records.map(record=>[record.id,record]));
const testsDir=path.join(root,'.qa');
fs.mkdirSync(testsDir,{recursive:true});

class StubElement {
  constructor(tag,document){
    this.tagName=tag.toUpperCase();this.doc=document;this.children=[];this.parentNode=null;
    this.attrs=new Map();this.events=new Map();this.dataset={};this._text='';
    this.className='';this.value='';this.hidden=false;this.open=false;this.disabled=false;
    this.inert=false;this.isContentEditable=false;this.scrollTop=0;
    this.classList={
      contains:token=>this.className.split(/\s+/).includes(token),
      toggle:(token,force)=>{const set=new Set(this.className.split(/\s+/).filter(Boolean));const yes=force??!set.has(token);yes?set.add(token):set.delete(token);this.className=[...set].join(' ');return yes}
    };
  }
  set textContent(value){this.replaceChildren();this._text=String(value??'')}
  get textContent(){return this._text+this.children.map(child=>child.textContent).join('')}
  setAttribute(name,value){this.attrs.set(name,String(value))}
  getAttribute(name){return this.attrs.get(name)??null}
  removeAttribute(name){this.attrs.delete(name)}
  append(...nodes){for(const node of nodes){const child=typeof node==='string'?this.doc.createTextNode(node):node;child.parentNode=this;this.children.push(child)}}
  replaceChildren(...nodes){for(const child of this.children)child.parentNode=null;this.children=[];this._text='';this.append(...nodes)}
  addEventListener(type,handler){if(!this.events.has(type))this.events.set(type,[]);this.events.get(type).push(handler)}
  dispatch(type,extra={}){const event={type,target:this,defaultPrevented:false,preventDefault(){this.defaultPrevented=true},...extra};for(const handler of this.events.get(type)||[])handler(event);return event}
  click(){if(this.disabled)return;if(this.tagName==='A'&&this.download)this.doc.downloads.push({href:this.href,name:this.download});this.dispatch('click')}
  focus(){this.doc.activeElement=this}
  showModal(){this.open=true}
  close(){this.open=false;this.dispatch('close')}
  remove(){if(this.parentNode)this.parentNode.children=this.parentNode.children.filter(child=>child!==this);this.parentNode=null}
  getBoundingClientRect(){return{left:10,top:10,right:700,bottom:700}}
}

class StubDocument extends StubElement {
  constructor(payload){
    super('document',null);this.doc=this;this.elements=new Map();this.downloads=[];
    this.documentElement=new StubElement('html',this);this.body=new StubElement('body',this);
    this.append(this.documentElement);this.documentElement.append(this.body);this.activeElement=this.body;
    for(const match of html.matchAll(/<([a-z0-9-]+)\b[^>]*\bid="([^"]+)"[^>]*>/gi)){
      const node=new StubElement(match[1],this);node.id=match[2];node.hidden=/\bhidden\b/.test(match[0]);
      this.elements.set(node.id,node);this.body.append(node);
    }
    this.getElementById('catalog-data')._text=JSON.stringify(payload);
  }
  getElementById(id){return this.elements.get(id)||null}
  createElement(tag){return new StubElement(tag,this)}
  createElementNS(namespace,tag){const node=this.createElement(tag);node.namespaceURI=namespace;return node}
  createTextNode(value){const node=this.createElement('#text');node._text=String(value);return node}
  contains(node){for(let current=node;current;current=current.parentNode)if(current===this)return true;return false}
}

function boot({payload=data,storage=new Map(),storageFailure=false,mobile=false}={}){
  const document=new StubDocument(payload);const blobs=new Map();const media=new Map();let sequence=0;
  class StubURL extends URL {}
  StubURL.createObjectURL=blob=>{const key='blob:logic-test/'+(++sequence);blobs.set(key,blob);return key};
  StubURL.revokeObjectURL=key=>blobs.delete(key);
  const localStorage={getItem(key){if(storageFailure)throw Error('disabled storage');return storage.get(key)??null},setItem(key,value){if(storageFailure)throw Error('disabled storage');storage.set(key,String(value))}};
  const matchMedia=query=>{if(!media.has(query))media.set(query,{matches:query.includes('900px')?mobile:false,callbacks:[],addEventListener(_,fn){this.callbacks.push(fn)}});return media.get(query)};
  const context=vm.createContext({document,localStorage,matchMedia,URL:StubURL,Blob,
    setTimeout:()=>++sequence,clearTimeout:()=>{},console});
  new vm.Script(appScript,{filename:'ct-dashboard-inline.js'}).runInContext(context,{timeout:5000});
  return{document,storage,blobs,media,context,$:id=>document.getElementById(id)};
}

function check(name,callback){
  try{callback();checks.push({name,status:'PASS'})}
  catch(error){checks.push({name,status:'FAIL',message:error.message});throw error}
}
async function checkAsync(name,callback){
  try{await callback();checks.push({name,status:'PASS'})}
  catch(error){checks.push({name,status:'FAIL',message:error.message});throw error}
}
const ids=app=>app.$('results').children.map(node=>node.dataset.id);
const input=(app,id,value)=>{app.$(id).value=value;app.$(id).dispatch(id==='search'?'input':'change')};
const clickReset=app=>app.$('reset-filters').click();
const facetByLabel=(app,group,label)=>app.$(group).children.find(node=>node.children[0]?.textContent===label);
const titleButton=(app,id)=>app.$('results').children.find(node=>node.dataset.id===id).children[0].children.find(node=>node.tagName==='H3').children[0];
const bookmarkButton=(app,id)=>app.$('results').children.find(node=>node.dataset.id===id).children[1].children.at(-1);
function descendants(node){return[node,...node.children.flatMap(descendants)]}
function parseCsv(text){
  const rows=[];let row=[],value='',quoted=false;
  for(let i=0;i<text.length;i++){
    const c=text[i];if(c==='"'){if(quoted&&text[i+1]==='"'){value+='"';i++}else quoted=!quoted}
    else if(c===','&&!quoted){row.push(value);value=''}
    else if(c==='\n'&&!quoted){row.push(value.replace(/\r$/,''));rows.push(row);row=[];value=''}
    else value+=c;
  }
  return rows;
}

async function run(){
  check('node --check: inline application syntax',()=>{
    const scriptPath=path.join(testsDir,'app.js');fs.writeFileSync(scriptPath,appScript);
    const result=spawnSync(process.execPath,['--check',scriptPath],{encoding:'utf8'});
    assert.equal(result.status,0,result.stderr);
  });
  check('all DOM IDs unique; literal bindings resolve',()=>{
    assert.equal(docIds.length,new Set(docIds).size);
    for(const [,id] of appScript.matchAll(/\$\('([^']+)'\)/g))assert(docIds.includes(id),id);
  });
  check('79 base identities preserved; additive identities unique',()=>{
    assert.equal(data.base_count,79);assert.equal(new Set(data.records.map(r=>r.id)).size,data.records.length);
    for(let i=1;i<=79;i++)assert(recordMap.has('N'+String(i).padStart(3,'0')));
    assert.equal(data.records.length,79+data.extra_count);
  });
  check('all 26 supplied issue links and year link present',()=>{
    assert.equal(data.issue_urls.length,26);
    data.issue_urls.forEach((url,index)=>assert.equal(url,'https://www.heise.de/select/ct/2026/'+(index+1)));
    assert.equal(data.year_url,'https://www.heise.de/select/ct/2026');
  });
  check('offline/CSP/privacy guardrails declared',()=>{
    assert(html.includes("connect-src 'none'"));assert(html.includes("object-src 'none'"));
    assert(!/<script[^>]+src\s*=|<link[^>]+href\s*=/i.test(html));
    assert(!/\b(fetch|XMLHttpRequest|WebSocket)\s*\(/.test(appScript));
    assert(!/drive\.google\.com|gdrive:|[GH]:[\\/]|library_file_id/.test(html));
    assert(!/\.innerHTML\s*=|eval\s*\(/.test(appScript));
    assert.deepEqual(JSON.parse(fs.readFileSync(path.join(root,'.openai','hosting.json'),'utf8')),{static:{directory:'dist'}});
  });
  check('all article/shortlink/landing URLs use allowed HTTPS hosts',()=>{
    const hosts=new Set(['heise.de','www.heise.de','ct.de','www.ct.de','ftp.heise.de']);
    for(const r of data.records)for(const url of [r.article_url,r.issue_url,...r.shortlinks,...r.landing_urls].filter(Boolean)){
      const parsed=new URL(url);assert.equal(parsed.protocol,'https:');assert(hosts.has(parsed.hostname));assert(!parsed.username&&!parsed.password);
    }
  });
  check('Python builder whitelist, privacy sanitizer and rank zero',()=>{
    const code=`import importlib.util\nfrom pathlib import Path\np=Path(${JSON.stringify(path.join(root,'build_ct_dashboard.py'))})\ns=importlib.util.spec_from_file_location('builder',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)\nfor url in ['javascript:alert(1)','https://heise.de.evil.test/x','https://user:pass@heise.de/x','http://ct.de/ycpx','data:text/html,test']:\n try:m.safe_url(url);raise AssertionError(url)\n except ValueError:pass\nassert m.safe_url('https://ct.de/ycpx')=='https://ct.de/ycpx'\nassert 'google.com' not in m.public_text('https://drive.google.com/file/d/private/view')\nassert m.public_text('https://www.heise.de/a')=='https://www.heise.de/a'\nassert m.normalize_record({'dossier_id':'TEST','title':'Test','issue_no':26,'rank':0},True)['rank']==0\nprint('PASS')\n`;
    const result=spawnSync(process.env.CODEX_PRIMARY_RUNTIME_PYTHON||'python3',['-c',code],{encoding:'utf8'});
    assert.equal(result.status,0,result.stderr);assert(result.stdout.includes('PASS'));
  });
  const app=boot();
  check('application initializes all rows and sources',()=>{
    assert.equal(ids(app).length,data.records.length);assert.equal(ids(app)[0],'N001');
    assert.equal(app.$('source-list').children.length,data.sources.length);
    assert.equal(app.$('total-count').textContent,String(data.records.length));
  });
  check('search: title, diacritics, exact shortlink, AND semantics',()=>{
    input(app,'search','paperless');assert(ids(app).includes('N004'));
    input(app,'search','SCHADLINGE');assert.deepEqual(ids(app),['N002']);
    input(app,'search','ct.de/ycpx');assert.deepEqual(ids(app),['N004']);
    input(app,'search','paperless RAG');assert.deepEqual(ids(app),['N004']);
    input(app,'search','paperless unique_absent_word_3291');assert.equal(ids(app).length,0);
    assert.equal(app.$('empty-state').hidden,false);assert.equal(app.$('export-csv').disabled,true);
    clickReset(app);assert.equal(ids(app).length,data.records.length);
  });
  check('topic and priority facets combine correctly',()=>{
    facetByLabel(app,'topic-facets','Wissen & RAG').click();
    assert(ids(app).every(id=>recordMap.get(id).topic==='Wissen & RAG'));
    facetByLabel(app,'priority-facets','P0').click();
    assert(ids(app).every(id=>recordMap.get(id).priority==='P0'&&recordMap.get(id).topic==='Wissen & RAG'));
    assert(ids(app).includes('N004'));assert.equal(app.$('active-filters').children.length,2);
    app.$('active-filters').children[0].click();assert(ids(app).every(id=>recordMap.get(id).priority==='P0'));
    clickReset(app);
  });
  check('P0 metric resets filters and keeps editorial order',()=>{
    input(app,'search','missing query');app.$('stat-priority').click();
    const expected=data.records.filter(r=>r.priority==='P0').sort((a,b)=>a.rank-b.rank||a.id.localeCompare(b.id)).map(r=>r.id);
    assert.deepEqual(ids(app),expected);assert.equal(app.$('search').value,'');
    assert.equal(expected[0],'N001');clickReset(app);
  });
  check('issue filtering: missing focus is not a missing issue',()=>{
    input(app,'issue-filter','15');assert.equal(ids(app).length,0);
    assert(app.$('empty-title').textContent.includes('kein Fokusdatensatz'));
    assert(app.$('empty-text').textContent.includes('keine Aussage'));
    input(app,'issue-filter','26');assert.equal(ids(app).length,data.records.filter(r=>r.issue_no===26).length);
    clickReset(app);
  });
  check('heft view contains 26 functional issue selections',()=>{
    app.$('view-issues').click();assert.equal(app.$('issue-view').hidden,false);assert.equal(app.$('article-view').hidden,true);
    assert.equal(app.$('issue-grid').children.length,26);
    const issue=app.$('issue-grid').children[25];assert.equal(issue.children.find(n=>n.tagName==='A').href,data.issue_urls[25]);
    issue.children.find(n=>n.tagName==='BUTTON').click();assert.equal(app.$('issue-filter').value,'26');
    assert.equal(app.$('article-view').hidden,false);clickReset(app);
  });
  check('sort: issue ascending/descending and title',()=>{
    input(app,'sort','issue-asc');const ascending=ids(app).map(id=>recordMap.get(id).issue_no);
    assert.deepEqual(ascending,[...ascending].sort((a,b)=>a-b));
    input(app,'sort','issue-desc');const descending=ids(app).map(id=>recordMap.get(id).issue_no);
    assert.deepEqual(descending,[...descending].sort((a,b)=>b-a));
    input(app,'sort','title');const titles=ids(app).map(id=>recordMap.get(id).title);
    assert.deepEqual(titles,[...titles].sort(new Intl.Collator('de',{numeric:true,sensitivity:'base'}).compare));
    input(app,'sort','priority');assert.equal(ids(app)[0],'N001');
  });
  check('bookmarks: add, filter, persist, remove',()=>{
    bookmarkButton(app,'N004').click();assert.deepEqual(JSON.parse(app.storage.get('nexus-ct-navigator.bookmarks.v1')),['N004']);
    assert.equal(app.$('bookmark-count').textContent,'1');app.$('bookmark-filter').click();assert.deepEqual(ids(app),['N004']);
    const restored=boot({storage:app.storage});restored.$('bookmark-filter').click();assert.deepEqual(ids(restored),['N004']);
    bookmarkButton(app,'N004').click();assert.equal(ids(app).length,0);assert(app.$('empty-title').textContent.includes('Merker'));
    clickReset(app);
  });
  check('storage denial uses session memory without crashing',()=>{
    const session=boot({storageFailure:true});bookmarkButton(session,'N003').click();session.$('bookmark-filter').click();
    assert.deepEqual(ids(session),['N003']);assert(session.$('storage-notice').textContent.includes('nur in dieser Sitzung'));
  });
  check('theme switching persists locally',()=>{
    app.$('theme-button').click();assert.equal(app.document.documentElement.dataset.theme,'dark');
    assert.equal(app.storage.get('nexus-ct-navigator.theme.v1'),'dark');
    app.$('theme-button').click();assert.equal(app.document.documentElement.dataset.theme,'light');
  });
  check('detail view has correct source fields and functional navigation',()=>{
    titleButton(app,'N004').click();assert.equal(app.$('detail-dialog').open,true);assert.equal(app.$('detail-title').textContent,recordMap.get('N004').title);
    const hrefs=descendants(app.$('detail-links')).filter(n=>n.tagName==='A').map(n=>n.href);
    assert(hrefs.includes('https://ct.de/ycpx'));assert(hrefs.includes(recordMap.get('N004').article_url));
    assert(app.$('detail-facts').textContent.includes('X:FOCUS_NEXUS!18'));
    app.$('detail-next').click();assert.equal(app.$('detail-title').textContent,recordMap.get('N005').title);
    app.$('detail-prev').click();assert.equal(app.$('detail-title').textContent,recordMap.get('N004').title);
    app.$('detail-close').click();assert.equal(app.$('detail-dialog').open,false);
  });
  check('detail keyword initiates search and closes dialog',()=>{
    titleButton(app,'N004').click();const tag=app.$('detail-tags').children[0];const word=tag.textContent;tag.click();
    assert.equal(app.$('detail-dialog').open,false);assert.equal(app.$('search').value,word);assert(ids(app).includes('N004'));clickReset(app);
  });
  check('detail close restores focus after a bookmark rerenders the list',()=>{
    titleButton(app,'N003').click();app.$('detail-bookmark').click();
    app.$('detail-close').click();assert.equal(app.document.activeElement,app.$('search'));
    bookmarkButton(app,'N003').click();
  });
  check('additive coverage note and SSOT URL evidence are shown',()=>{
    for(const record of data.records.filter(r=>r.extra)){
      assert(record.coverage_note,'Additive entry needs explicit coverage');titleButton(app,record.id).click();
      assert.equal(app.$('detail-coverage').hidden,false);assert(app.$('detail-coverage').textContent.includes(record.coverage_note));
      if(record.url_status_code==='EXISTING_SSOT_OBSERVATION')assert(app.$('detail-links').textContent.includes('hier nicht live geprüft'));
      assert.equal(record.html_id,'');assert.equal(record.priority_xlsx,'');assert.equal(record.priority_catalog,'P1');
      assert(app.$('detail-facts').textContent.includes('Priorität im SSOT-Katalog'));
      assert(!app.$('detail-facts').children.some(node=>node.tagName==='DT'&&node.textContent==='Priorität XLSX'));
      app.$('detail-close').click();
      input(app,'search',record.coverage_note);assert(ids(app).includes(record.id));clickReset(app);
    }
  });
  check('mobile sidebar inert state and keyboard search shortcut',()=>{
    const mobile=boot({mobile:true});assert.equal(mobile.$('sidebar').inert,true);mobile.$('menu-button').click();assert.equal(mobile.$('sidebar').inert,false);
    mobile.document.dispatch('keydown',{key:'Escape',target:mobile.document.body});assert.equal(mobile.$('sidebar').inert,true);assert.equal(mobile.document.activeElement,mobile.$('menu-button'));
    const shortcut=mobile.document.dispatch('keydown',{key:'/',target:mobile.document.body});assert.equal(shortcut.defaultPrevented,true);assert.equal(mobile.document.activeElement,mobile.$('search'));
    assert.equal(mobile.document.dispatch('keydown',{key:'/',target:mobile.$('search')}).defaultPrevented,false);
  });
  await checkAsync('CSV export: exactly filtered rows, complete source fields',async()=>{
    app.$('stat-priority').click();const wanted=ids(app);app.$('export-csv').click();const download=app.document.downloads.at(-1);
    const text=await app.blobs.get(download.href).text();const csv=parseCsv(text.replace(/^\ufeff/,''));
    assert.equal(csv.length,wanted.length+1);assert.deepEqual(csv.slice(1).map(row=>row[0]),wanted);
    for(const field of ['article_url_status','coverage_note','html_id','source_locator','priority_catalog'])assert(csv[0].includes(field));
    for(const row of csv)assert.equal(row.length,csv[0].length);
    assert(download.name.endsWith('.csv'));clickReset(app);
  });
  await checkAsync('CSV export quotes newlines and neutralizes formula prefixes',async()=>{
    const fixture=structuredClone(data);fixture.records[0].technical_fundstelle='=1+1, "quoted"\nsecond line';
    const synthetic=boot({payload:fixture});input(synthetic,'search','N001');synthetic.$('export-csv').click();
    const receipt=synthetic.document.downloads.at(-1);const text=await synthetic.blobs.get(receipt.href).text();
    const csv=parseCsv(text.replace(/^\ufeff/,''));assert.equal(csv.length,2);
    assert.equal(csv[1][csv[0].indexOf('summary')],"'=1+1, \"quoted\"\nsecond line");
  });
}

let failure=null;
try{await run()}catch(error){failure=error;console.error(error.stack)}
const report={schema:'ct-dashboard-logic-qa/1.0',test_environment:'Node.js, dependency-free minimal DOM stubs',
  browser_visual_qa:'NOT_RUN_ENVIRONMENT',browser_qa_note:'Preview relay unavailable. No browser, rendering, CSS-layout or real-device validation claimed.',
  node_version:process.version,record_count:data.records.length,base_count:data.base_count,extra_count:data.extra_count,
  issue_link_count:data.issue_urls.length,checks_passed:checks.filter(c=>c.status==='PASS').length,
  checks_failed:checks.filter(c=>c.status==='FAIL').length,checks,status:failure?'FAIL':'PASS'};
fs.writeFileSync(path.join(root,'qa_node.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({status:report.status,checks:checks.length,passed:report.checks_passed,
  failed:report.checks_failed,records:report.record_count,qa_file:path.join(root,'qa_node.json'),
  browser_visual_qa:report.browser_visual_qa},null,2));
if(failure)process.exitCode=1;
