(function (root) {
  'use strict';
  const normalize = value => String(value ?? '').normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase();
  const cleanURL = value => {
    try { const u = new URL(String(value)); return ['https:', 'http:'].includes(u.protocol) && !u.username && !u.password && !/[\x00-\x20\x7f]/.test(String(value)) ? u.href : null; }
    catch (_) { return null; }
  };
  const queryTokens = query => {
    const tokens = []; const pattern = /(-?)(?:"([^"]+)"|(\S+))/g; let match;
    while ((match = pattern.exec(String(query)))) tokens.push({negative: match[1] === '-', value: normalize(match[2] || match[3])});
    return tokens.filter(t => t.value);
  };
  const strings = value => Array.isArray(value) ? value.map(String) : value ? [String(value)] : [];
  const searchText = record => normalize([record.id, record.title, record.subtitle, record.summary, record.article_id, record.html_id, record.legacy_article_id, record.focus_id, record.pages, record.article_url, ...(record.original_ids || []).flatMap(s => [s.namespace, s.value]), ...(record.authors || []), ...(record.tags || []), ...(record.brands || []), ...(record.topics || []), ...(record.usecases || []), ...(record.softlinks || []).flatMap(s => [s.code, s.url, s.landing_url]), ...(record.source_refs || []).map(s => s.locator)].join(' '));
  const rank = value => ({P0:0,P1:1,P2:2,P3:3,UNRANKED:4}[value] ?? 4);
  function filterRecords(records, filter, bookmarks = new Set()) {
    const tokens = queryTokens(filter.query);
    return records.filter(r => (filter.scope === 'all' || (filter.scope === 'curated' ? r.curated : r.focus))
      && (!filter.topic || (r.topics || []).includes(filter.topic))
      && (filter.priority === 'all' || r.priority === filter.priority)
      && (filter.issue === 'all' || String(r.issue) === String(filter.issue))
      && (filter.brand === 'all' || (r.brands || []).includes(filter.brand))
      && (filter.usecase === 'all' || (r.usecases || []).includes(filter.usecase))
      && (!filter.savedOnly || bookmarks.has(r.id))
      && tokens.every(t => t.negative ? !searchText(r).includes(t.value) : searchText(r).includes(t.value)));
  }
  function sortRecords(records, mode, query) {
    const positive = queryTokens(query).filter(t => !t.negative);
    const score = r => positive.reduce((n,t) => n + (normalize(r.title).includes(t.value) ? 5 : 0) + (normalize(r.subtitle).includes(t.value) ? 2 : 0), 0);
    return [...records].sort((a,b) => {
      if (mode === 'title') return a.title.localeCompare(b.title, 'de');
      const chronology = (Number(b.year || 0) - Number(a.year || 0)) * 100 + (Number(b.issue || 0) - Number(a.issue || 0));
      if (mode === 'newest' || mode === 'oldest') return chronology * (mode === 'newest' ? 1 : -1) || rank(a.priority) - rank(b.priority) || a.id.localeCompare(b.id);
      return score(b) - score(a) || rank(a.priority) - rank(b.priority) || Number(b.curated) - Number(a.curated) || chronology || a.title.localeCompare(b.title,'de');
    });
  }
  const csvCell = value => '"' + String(value ?? '').replace(/^[\s\x00-\x1f\x7f]*([=+@-])/, "'$1").replace(/"/g, '""') + '"';
  function csvExport(records) {
    const fields = ['id','title','subtitle','year','issue','pages','article_id','html_id','legacy_article_id','focus_id','priority','evidence_status','url_status','article_url','issue_url','archive_url','pdf_url','curated','focus'];
    const header = [...fields, 'original_ids', 'softlinks', 'topics', 'brands', 'usecases', 'source_locators'];
    return '\ufeff' + [header, ...records.map(r => [...fields.map(k => r[k] ?? ''), JSON.stringify(r.original_ids || []), (r.softlinks || []).map(s => s.url).join(' | '), (r.topics || []).join(' | '), (r.brands || []).join(' | '), (r.usecases || []).join(' | '), (r.source_refs || []).map(s => s.source_id + ': ' + s.locator).join(' | ')])].map(row => row.map(csvCell).join(';')).join('\r\n');
  }
  function graphFor(records, topics, selected, maximum = 100) {
    let slice = records.slice(0, maximum);
    const chosen = records.find(r => r.id === selected);
    if (chosen && !slice.some(r => r.id === selected)) slice = [...slice.slice(0, maximum - 1), chosen];
    const knownTopics = new Set(topics.map(t => t.id));
    const used = new Set(slice.flatMap(r => r.topics || []).filter(t => knownTopics.has(t)));
    const nodes = [{id:'root:nexus',label:'NEXUS',kind:'root',color:'#b8e9ff',weight:5}];
    const edges = [];
    topics.filter(t => used.has(t.id)).forEach(t => {
      nodes.push({id:'topic:' + t.id,label:t.short_label || t.label,kind:'topic',color:t.color,weight:1 + slice.filter(r => (r.topics || []).includes(t.id)).length / 6,groupId:t.id});
      edges.push({source:'root:nexus',target:'topic:' + t.id,kind:'navigation',basis:'DERIVED_TAXONOMY'});
    });
    slice.forEach(r => {
      const topic = topics.find(t => t.id === (r.topics || [])[0]);
      nodes.push({id:r.id,label:r.title,kind:'article',color:topic?.color || '#a4b9cc',weight:r.priority === 'P0' ? 1.4 : .7,groupId:topic ? 'topic:' + topic.id : 'root:nexus',priority:r.priority});
      const targets = (r.topics || []).filter(t => used.has(t));
      if (!targets.length) edges.push({source:'root:nexus',target:r.id,kind:'catalogued',basis:'INDEX_RECORD'});
      targets.forEach(t => edges.push({source:'topic:' + t,target:r.id,kind:'classified_as',basis:'DERIVED_KEYWORD_OR_EDITORIAL'}));
    });
    return {nodes,edges,shown:slice.length,total:records.length};
  }
  const api = {normalize,cleanURL,queryTokens,searchText,rank,filterRecords,sortRecords,csvCell,csvExport,graphFor};
  root.HubCore = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (typeof document === 'undefined' || !document.getElementById('hubData')) return;

  const DATA = JSON.parse(document.getElementById('hubData').textContent);
  const $ = id => document.getElementById(id);
  const make = (tag, cls, text) => {const e=document.createElement(tag); if(cls)e.className=cls; if(text!==undefined)e.textContent=String(text); return e;};
  const replace = (node, ...children) => node.replaceChildren(...children);
  const button = (text, cls, action) => {const e=make('button',cls,text); e.type='button'; if(action)e.addEventListener('click',action); return e;};
  const safeLink = (text,url,cls='button-link') => {const target=cleanURL(url);if(!target)return null;const a=make('a',cls,text);a.href=target;a.target='_blank';a.rel='noopener noreferrer';a.referrerPolicy='no-referrer';return a;};
  const pushLink = (container,text,url,cls) => {const a=safeLink(text,url,cls); if(a)container.append(a);return a;};
  const topicMap = new Map((DATA.topics||[]).map(t=>[t.id,t]));
  const brandMap = new Map((DATA.brands||[]).map(t=>[t.id,t]));
  const caseMap = new Map((DATA.usecases||[]).map(t=>[t.id,t]));
  const sourceMap = new Map((DATA.sources||[]).map(t=>[t.source_id||t.id,t]));
  const recordMap = new Map(DATA.records.map(r=>[r.id,r]));
  const key = 'nexus-ct-orbit-v2';
  let persistence = true; let prefs = {};
  try {prefs=JSON.parse(localStorage.getItem(key)||'{}'); if(!prefs || Array.isArray(prefs) || typeof prefs!=='object')prefs={};localStorage.setItem(key,JSON.stringify(prefs));}catch(_){persistence=false;prefs={};}
  const saved = new Set(Array.isArray(prefs.saved) ? prefs.saved.filter(id=>typeof id==='string' && recordMap.has(id)) : []);
  let state={query:'',scope:'focus',topic:'',priority:'all',issue:'all',brand:'all',usecase:'all',savedOnly:false,sort:'relevance',view:'explore',selected:null,limit:30,compact:false,orbitVisible:true};
  let matched=[]; let currentGraph={nodes:[],edges:[]};let orbit=null;let rotating=false;let toastTimer;let graphError=false;
  const fmt = n => Number(n).toLocaleString('de-AT');
  function savePrefs(){try{localStorage.setItem(key,JSON.stringify({saved:[...saved],theme:document.body.classList.contains('light')?'light':'dark'}));}catch(_){persistence=false;}updateSavedCount();}
  function updateSavedCount(){$('savedCount').textContent=saved.size;$('storageStatus').textContent=persistence?'Leseliste nur auf diesem Gerät':'Gerätespeicher gesperrt · Leseliste exportieren';}
  function toast(text){$('toast').textContent=text;$('toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').hidden=true,3200);}
  function download(name,content,type){const url=URL.createObjectURL(new Blob([content],{type}));const a=make('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);}
  function toggleSaved(id){if(saved.has(id))saved.delete(id);else saved.add(id);savePrefs();renderList();if(state.selected)renderDetail();if(state.savedOnly)render();}
  function badges(r){const div=make('div','card-meta');div.append(make('span', 'pill '+(r.priority==='P0'?'p0':''),r.priority==='UNRANKED'?'Ohne Rang':r.priority));if(r.curated)div.append(make('span','pill curated','KURATIERT'));div.append(make('span','',r.issue?`c’t ${r.issue}/${r.year||2026}`:'Heft offen'));if(r.pages)div.append(make('span','',`S. ${r.pages}`));return div;}
  function topicBadge(t){const e=make('span','legend-item');const dot=make('span','topic-dot');dot.style.setProperty('--topic-color',t.color);e.append(dot,document.createTextNode(t.label));return e;}
  function option(select,value,label){const o=make('option','',label);o.value=value;select.append(o);}
  function initFilters(){
    for(let i=1;i<=26;i++)option($('issueSelect'),i,`${i} / 2026`);
    DATA.brands.forEach(b=>option($('brandSelect'),b.id,b.label));
    DATA.usecases.forEach(u=>option($('usecaseSelect'),u.id,u.label));
    $('scopeSelect').options[0].textContent=`NEXUS-Fokus (${fmt(DATA.records.filter(r=>r.focus).length)})`;
    $('scopeSelect').options[1].textContent=`Kuratierte Leseliste (${fmt(DATA.records.filter(r=>r.curated).length)})`;
    $('scopeSelect').options[2].textContent=`Gesamter Katalog (${fmt(DATA.records.length)})`;
  }
  function renderMetrics(){
    const entries=[[DATA.records.length,'Indexeinträge'],[DATA.records.filter(r=>r.focus).length,'NEXUS-Fokus'],[DATA.records.filter(r=>r.priority==='P0').length,'P0 · redaktionell'],[DATA.sources.length,'Datenquellen']];
    replace($('metrics'),...entries.map(([value,label])=>{const box=make('div','metric');box.append(make('strong','',fmt(value)),make('span','',label));return box;}));
  }
  function renderTopicFilters(){
    const contextual=filterRecords(DATA.records,{...state,topic:''},saved);
    const all=button('Alle Wissensdomänen','topic-button'+(!state.topic?' active':''),()=>changeFilter('topic',''));
    all.prepend(make('span','topic-dot'));all.append(make('span','count',contextual.length));all.setAttribute('aria-pressed',String(!state.topic));
    const buttons=DATA.topics.map(t=>{const b=button(t.label,'topic-button'+(state.topic===t.id?' active':''),()=>changeFilter('topic',state.topic===t.id?'':t.id));const dot=make('span','topic-dot');dot.style.setProperty('--topic-color',t.color);b.prepend(dot);b.append(make('span','count',contextual.filter(r=>(r.topics||[]).includes(t.id)).length));b.setAttribute('aria-pressed',String(state.topic===t.id));return b;});
    replace($('topicFilters'),all,...buttons);
  }
  function syncInputs(){for(const [id,key]of[['searchInput','query'],['scopeSelect','scope'],['prioritySelect','priority'],['issueSelect','issue'],['brandSelect','brand'],['usecaseSelect','usecase'],['sortSelect','sort']])$(id).value=state[key];$('savedOnly').checked=state.savedOnly;}
  function changeFilter(key,value){state[key]=value;state.limit=30;syncInputs();render();}
  function resetFilters(all=false){Object.assign(state,{query:'',scope:all?'all':'focus',topic:'',priority:'all',issue:'all',brand:'all',usecase:'all',savedOnly:false,limit:30});syncInputs();render();}
  function activeChips(){const chips=[];const add=(text,key,value)=>chips.push(button(text+' ×','filter-chip',()=>changeFilter(key,value)));if(state.query)add(`Suche: ${state.query}`,'query','');if(state.topic)add(topicMap.get(state.topic)?.label||state.topic,'topic','');if(state.priority!=='all')add(state.priority,'priority','all');if(state.issue!=='all')add(`Heft ${state.issue}`,'issue','all');if(state.brand!=='all')add(brandMap.get(state.brand)?.label||state.brand,'brand','all');if(state.usecase!=='all')add(caseMap.get(state.usecase)?.label||state.usecase,'usecase','all');if(state.savedOnly)add('Leseliste','savedOnly',false);replace($('activeFilters'),...chips);}
  function selectRecord(id,allowOutside=false){if(!recordMap.has(id))return;if(allowOutside&&!matched.some(r=>r.id===id)){resetFilters(true);}state.selected=id;$('inspector').classList.add('open');renderDetail();renderList();renderGraph();}
  function renderList(){
    $('resultCount').textContent=fmt(matched.length);$('resultContext').textContent=state.topic?'in '+(topicMap.get(state.topic)?.label||state.topic):state.scope==='curated'?'· kuratiert':state.scope==='focus'?'· NEXUS-Fokus':'· Gesamtkatalog';
    const shown=matched.slice(0,state.limit);replace($('resultList'),...shown.map(r=>{const card=make('article','result-card'+(state.selected===r.id?' selected':''));card.dataset.recordId=r.id;const body=make('div');body.append(badges(r));const title=button(r.title,'article-title',()=>selectRecord(r.id));title.setAttribute('aria-label',`${r.title} – Quellendetails anzeigen`);body.append(title);if(r.subtitle)body.append(make('p','card-subtitle',r.subtitle));const tags=make('div','card-tags');(r.topics||[]).slice(0,3).forEach(id=>tags.append(make('span','tag',topicMap.get(id)?.label||id)));(r.brands||[]).slice(0,2).forEach(id=>tags.append(make('span','tag',brandMap.get(id)?.label||id)));body.append(tags);const save=button(saved.has(r.id)?'★':'☆','save-btn'+(saved.has(r.id)?' saved':''),()=>toggleSaved(r.id));save.setAttribute('aria-label',`${r.title}: ${saved.has(r.id)?'aus Leseliste entfernen':'zur Leseliste hinzufügen'}`);save.setAttribute('aria-pressed',String(saved.has(r.id)));card.append(body,save);return card;}));
    $('resultList').classList.toggle('compact',state.compact);$('emptyState').hidden=matched.length!==0;$('loadMore').hidden=shown.length>=matched.length;$('shownCount').textContent=`${fmt(shown.length)} von ${fmt(matched.length)} angezeigt`;activeChips();
  }
  function renderGraph(){
    currentGraph=graphFor(matched,DATA.topics,state.selected,100);
    if(orbit){orbit.setGraph(currentGraph);orbit.setSelected(state.selected);}
    $('graphLimit').textContent=`Graph: ${currentGraph.shown} von ${fmt(matched.length)} Treffern. Kanten = Themenzuordnung, keine technische Abhängigkeit. Die Liste enthält alle Treffer.`;
    $('orbitHeading').textContent=state.topic?(topicMap.get(state.topic)?.label||'Themenauswahl'):'Ein Orbit. Zehn Wissensdomänen.';
    $('graphStats').textContent=graphError?'Canvas nicht verfügbar · vollständige Liste nutzen':`${currentGraph.nodes.length} Knoten · ${currentGraph.edges.length} Kanten`;
    replace($('graphLegend'),...DATA.topics.filter(t=>currentGraph.nodes.some(n=>n.id==='topic:'+t.id)).map(topicBadge));
  }
  function addKV(container,pairs){const dl=make('dl','kv');pairs.filter(([,v])=>v!==undefined&&v!==null&&v!=='').forEach(([k,v])=>dl.append(make('dt','',k),make('dd','',Array.isArray(v)?v.join(' · '):typeof v==='object'?JSON.stringify(v):v)));container.append(dl);}
  function block(container,title){const div=make('section','detail-block');div.append(make('h3','',title));container.append(div);return div;}
  function renderDetail(){
    const r=recordMap.get(state.selected);const main=make('div','detail-main');
    if(!r){main.append(make('div','welcome-icon','◎'),make('div','eyebrow accent','QUELLEN VERKNÜPFEN'),make('h2','','Dein Suchindex. Als Wissensraum.'),make('p','detail-summary','Wähle ein Themencluster, einen Artikel oder einen Eintrag in der Trefferliste. Hier erscheinen Fundstelle, Direktlinks und Herkunft.'));const ol=make('ol');['Thema im Orbit oder links auswählen.','Treffer über Titel, Modellname, ID oder ct.de-Code eingrenzen.','Originalartikel, Softlink oder Drive-Quelle öffnen.'].forEach(s=>ol.append(make('li','',s)));main.append(ol);main.append(make('p','note','Das ist eine statische Such- und Graphprojektion. Keine automatische Cloud-Synchronisation, keine Chatbot-Antworten, kein gestarteter Agent.'));replace($('detailContent'),main);return;}
    main.append(badges(r),make('h2','',r.title));if(r.subtitle)main.append(make('p','detail-summary',r.subtitle));if(r.authors?.length)main.append(make('div','detail-meta',r.authors.join(' · ')));
    if(r.summary)main.append(make('p','detail-summary',r.summary));
    const actions=make('div','detail-actions');pushLink(actions,'Originalartikel öffnen',r.article_url,'button-link primary');pushLink(actions,'Heft öffnen',r.issue_url);pushLink(actions,'Archivseite öffnen',r.archive_url);pushLink(actions,'PDF / Archivquelle',r.pdf_url);
    (r.softlinks||[]).forEach(s=>{pushLink(actions,'ct.de/'+s.code,s.url);if(s.landing_url)pushLink(actions,'Softlink-Sammlung',s.landing_url);});
    actions.append(button(saved.has(r.id)?'★ In meiner Leseliste':'☆ Auf die Leseliste','quiet',()=>toggleSaved(r.id)),button('Zitierlink kopieren','quiet',()=>copyCitation(r)));main.append(actions);
    const evidence=block(main,'Nachweis & Grenzen');addKV(evidence,[['Quellenstatus',r.evidence_status||'Nicht angegeben'],['URL-Status',r.url_status||'Nicht live geprüft'],['Priorität',`${r.priority} · redaktionelle Lesereihenfolge`],['Begründung',r.priority_reason],['Fundstelle',r.pages?`c’t ${r.issue}/${r.year}, S. ${r.pages}`:null],['Artikel-ID',r.article_id],['HTML-ID',r.html_id],['Altindex-Artikel-ID',r.legacy_article_id],['Ursprüngliche IDs',(r.original_ids||[]).map(s=>`${s.namespace}: ${s.value}`)],['Index-ID',r.id]]);evidence.append(make('p','note',r.coverage_note||'Metadaten aus dem angegebenen Index. Kein Nachweis einer vollständigen Artikelprüfung oder aktueller Link-Erreichbarkeit.'));
    if(r.page_variants?.length)addKV(evidence,[['Seitenvarianten',r.page_variants]]);
    const original=r.priority_original;if(original&&Object.keys(original).length)addKV(evidence,[['Quellenpriorität',original]]);
    const use=block(main,'NEXUS-Bezug · abgeleitet');const topicP=make('p','detail-meta',(r.topics||[]).map(id=>topicMap.get(id)?.label||id).join(' · ')||'Kein zugeordnetes Themencluster');use.append(topicP);(r.usecases||[]).forEach(id=>{const c=caseMap.get(id);const b=button(c?.label||id,'related-btn',()=>{setView('explore');changeFilter('usecase',id);});use.append(b);});
    const source=block(main,'Originalquellen & Fundstellen');(r.source_refs||[]).forEach(ref=>{const s=sourceMap.get(ref.source_id);const url=ref.url||s?.url||s?.source_url||s?.source_locator;const a=safeLink(s?.name||s?.title||s?.file_name||ref.source_id,url,'source-link');const loc=make('small','',ref.locator||'Fundstelle nicht angegeben');if(a){a.append(loc);source.append(a);}else{const p=make('p','source-link',ref.source_id);p.append(loc);source.append(p);}});
    if((r.external_links||[]).length){const ext=block(main,`Weiterführende Links (${r.external_links.length})`);r.external_links.forEach(x=>pushLink(ext,x.title||x.url,x.url,'source-link'));ext.append(make('p','micro','Zieladressen aus der Quellliste; hier nicht live geprüft.'));}
    const related=matched.filter(x=>x.id!==r.id&&(x.topics||[]).some(t=>(r.topics||[]).includes(t))).slice(0,5);
    if(related.length){const rel=block(main,'Thematisch benachbart · Regelmatch');related.forEach(x=>rel.append(button(x.title,'related-btn',()=>selectRecord(x.id,true))));}
    replace($('detailContent'),main);
  }
  async function copyCitation(r){const s=`${r.title} | c’t ${r.issue||'?'} / ${r.year||'?'} | S. ${r.pages||'?'}\n${r.article_url||''}\n${(r.softlinks||[]).map(x=>x.url).join('\n')}\nIndex-ID: ${r.id} | Quellenstatus: ${r.evidence_status||'unbekannt'}`;try{if(!navigator.clipboard?.writeText)throw new Error('clipboard');await navigator.clipboard.writeText(s);toast('Fundstelle und Links kopiert.');}catch(_){download('NEXUS_CT_Zitierlink.txt',s,'text/plain;charset=utf-8');toast('Zwischenablage nicht verfügbar: Fundstelle als TXT exportiert.');}}
  function renderStack(){
    const rootNode=make('div');const grid=make('div','stack-grid');DATA.topics.forEach(t=>{const count=matched.filter(r=>(r.topics||[]).includes(t.id)).length;const card=make('article','stack-card');card.style.setProperty('--topic-color',t.color);const header=make('div','section-caption',t.id.toUpperCase());header.append(make('span','stack-count',fmt(count)));card.append(header,make('h3','',t.label),make('p','',t.description||''),button('Artikel in diesem Thema','quiet',()=>{setView('explore');changeFilter('topic',t.id);}));grid.append(card);});rootNode.append(grid,make('h2','subsection-title','Modelle & Werkzeuge im Bestand'));const brands=make('div','brand-grid');DATA.brands.forEach(b=>{const n=DATA.records.filter(r=>(r.brands||[]).includes(b.id)).length;const bt=button(b.label,'brand-filter',()=>{setView('explore');Object.assign(state,{scope:'all',topic:'',brand:b.id,query:'',priority:'all',issue:'all',usecase:'all',savedOnly:false,limit:30});syncInputs();render();});bt.append(make('span','count',n));brands.append(bt);});rootNode.append(brands,make('p','note','Ein Markenname im Index ist kein Nachweis einer Integration. Null Treffer heißt: kein regelbasierter Namensfund im geladenen Metadatenbestand. Die Stack-Karte startet weder Agenten noch API-Aufrufe.'),make('h2','subsection-title','Engineering-Anwendungen · kuratierte Suchpfade'));const cases=make('div','brand-grid');DATA.usecases.forEach(c=>cases.append(button(c.label,'quiet',()=>{setView('explore');Object.assign(state,{scope:'focus',topic:'',usecase:c.id,brand:'all',query:'',priority:'all',issue:'all',savedOnly:false,limit:30});syncInputs();render();})));rootNode.append(cases);replace($('stackContent'),rootNode);
  }
  function resourceCard(r){const card=make('article','source-card');card.append(make('div','source-type',r.category||r.source_kind||r.kind||'QUELLE'),make('h3','',r.title||r.name||r.file_name||r.source_id));if(r.description||r.note)card.append(make('p','',r.description||r.note));if(r.status)card.append(make('span','pill',r.status));pushLink(card,'Quelle öffnen',r.url||r.source_url||r.source_locator);if(r.local_name)card.append(make('p','micro',r.local_name));const hash=r.sha256||r.source_sha256;if(hash)card.append(make('p','hash','SHA-256 · '+hash));return card;}
  function renderSources(){const container=make('div');const query=queryTokens(state.query);const keeps=r=>query.every(t=>{const hit=normalize([r.title,r.name,r.description,r.note,r.category,r.source_id].join(' ')).includes(t.value);return t.negative?!hit:hit;});const dataSources=DATA.sources.filter(keeps);container.append(make('h2','subsection-title',`Geladene Datengrundlagen (${dataSources.length})`));const sg=make('div','source-grid');dataSources.forEach(r=>sg.append(resourceCard(r)));container.append(sg);const extras=(DATA.resources||[]).filter(keeps);container.append(make('h2','subsection-title',`Verknüpfte Artefakte & Wegweiser (${extras.length})`));const eg=make('div','source-grid');extras.forEach(r=>eg.append(resourceCard(r)));container.append(eg);container.append(make('p','note','Nur die als Datengrundlage gelisteten Dateien sind in den Suchkatalog eingelesen. Verknüpfte Werkzeuge, PDFs, Dossiers, historische Register und Orbit-Vorlagen sind Einstiegspunkte; deren gesamter Inhalt wird hier nicht durchsucht. Berechtigungen bleiben unverändert.'));replace($('sourceContent'),container);}
  function renderIssues(){replace($('issuesContent'),...Array.from({length:26},(_,j)=>{const issue=j+1;const list=DATA.records.filter(r=>Number(r.year)===2026&&Number(r.issue)===issue);const card=make('article','issue-card');card.append(make('span','','c’t / 2026'),make('strong','',String(issue).padStart(2,'0')),make('span','',`${fmt(list.length)} Indexeinträge`),make('span','micro',`${list.filter(r=>r.focus).length} NEXUS-Fokus · ${list.filter(r=>r.curated).length} kuratiert`));pushLink(card,'Heft online öffnen',`https://www.heise.de/select/ct/2026/${issue}`);card.append(button('Einträge anzeigen','quiet',()=>{setView('explore');Object.assign(state,{scope:'all',topic:'',issue:String(issue),query:'',priority:'all',brand:'all',usecase:'all',savedOnly:false,limit:30});syncInputs();render();}));return card;}));}
  function setView(view){state.view=view;document.querySelectorAll('[data-view]').forEach(b=>{const active=b.dataset.view===view;b.classList.toggle('active',active);if(active)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');});for(const v of ['explore','stack','sources','issues'])$(v+'View').hidden=v!==view;if(orbit)orbit.setPaused(!rotating||view!=='explore'||!state.orbitVisible);if(view==='stack')renderStack();if(view==='sources')renderSources();if(view==='issues')renderIssues();if(view==='explore')renderGraph();}
  function render(){matched=sortRecords(filterRecords(DATA.records,state,saved),state.sort,state.query);if(state.selected&&!matched.some(r=>r.id===state.selected)){state.selected=null;renderDetail();}renderTopicFilters();renderList();renderGraph();if(state.view==='stack')renderStack();if(state.view==='sources')renderSources();updateSavedCount();}
  function help(){const box=make('div');const steps=make('ol');['Suchbereich wählen: NEXUS-Fokus, kuratierte Leseliste oder vollständiger geladener Katalog.','Im Orbit oder links eine Domäne wählen. Filter werden als UND kombiniert. Mit / zur Suche springen.','Einen Artikel wählen: Der Inspector zeigt Heft, Seite, Original-IDs, Quelle, Kurzlinks und die Grenzen des Nachweises.','Stern setzt eine lokale Lesemarkierung. CSV/JSON-Export sichert Treffer und Quellen. Die Leseliste lässt sich als JSON separat sichern und einlesen.'].forEach(t=>steps.append(make('li','',t)));box.append(steps,make('h3','','Was dieser Hub belegt'),make('p','',`Dieser Snapshot enthält ${fmt(DATA.records.length)} konsolidierte Indexeinträge, davon ${fmt(DATA.records.filter(r=>r.focus).length)} regelbasierte oder kuratierte Fokustreffer. ${fmt(DATA.records.filter(r=>r.curated).length)} Einträge stammen aus der zuvor kuratierten Leseliste.`),make('h3','','Was er nicht belegt'),make('p','','Metadaten sind keine vollständig geprüften Artikel. P0/P1/P2 sind Lesereihenfolgen, keine Confidence-Werte. Themen- und Usecase-Kanten sind abgeleitete Beziehungen; keine technische Abhängigkeit und kein Engineering-Nachweis. Artikel- und Softlink-Erreichbarkeit wurde durch dieses Dashboard nicht neu geprüft.'),make('p','','Suche, Filter, Orbit und Exporte laufen lokal ohne externe Laufzeitbibliotheken. Online-Links öffnen separat. Kein Login-Proxy, kein Crawler, kein aktiver MCP-Server, keine Vektor-Datenbank und keine LLM-Ausführung.'),make('h3','','Datenstand & Einschränkungen'));strings(DATA.meta?.coverage_notes||DATA.meta?.notes).forEach(t=>box.append(make('p','note',t)));if(!persistence)box.append(make('p','note warning','Der Browser gestattet hier keinen dauerhaften Gerätespeicher. Sichere die Leseliste über Export.'));const graphNote=make('p','note', 'Der Orbit zeigt maximal 100 Artikel gleichzeitig plus Themenknoten; alle Treffer bleiben in der Liste erreichbar. Die Animation startet aus Gründen der Lesbarkeit pausiert.');box.append(graphNote);replace($('helpContent'),box);$('helpDialog').showModal();}
  function syncOrbitState(stats){if(typeof stats.paused==='boolean'){rotating=!stats.paused;$('rotateBtn').textContent=rotating?'Ⅱ':'▶';$('rotateBtn').setAttribute('aria-pressed',String(rotating));$('rotateBtn').setAttribute('aria-label',rotating?'Rotation pausieren':'Rotation starten');}}
  function bind(){
    let timer; $('searchInput').addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(()=>changeFilter('query',$('searchInput').value),110);});
    for(const [id,k]of[['scopeSelect','scope'],['prioritySelect','priority'],['issueSelect','issue'],['brandSelect','brand'],['usecaseSelect','usecase'],['sortSelect','sort']])$(id).addEventListener('change',()=>changeFilter(k,$(id).value));
    $('savedOnly').addEventListener('change',()=>changeFilter('savedOnly',$('savedOnly').checked));
    $('resetFilters').addEventListener('click',()=>resetFilters());$('emptyReset').addEventListener('click',()=>resetFilters(true));$('loadMore').addEventListener('click',()=>{state.limit+=30;renderList();});
    $('listStyleBtn').addEventListener('click',()=>{state.compact=!state.compact;$('listStyleBtn').setAttribute('aria-pressed',String(state.compact));$('listStyleBtn').textContent=state.compact?'Mit Untertitel':'Kompakt';renderList();});
    document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));
    $('themeBtn').addEventListener('click',()=>{document.body.classList.toggle('light');savePrefs();});
    $('helpBtn').addEventListener('click',help);$('footerHelp').addEventListener('click',help);
    document.querySelectorAll('[data-close]').forEach(b=>b.addEventListener('click',()=>$(b.dataset.close).close()));
    $('mobileFilters').addEventListener('click',()=>{const open=$('filters').classList.toggle('open');$('mobileFilters').setAttribute('aria-expanded',String(open));$('mobileFilters').textContent=open?'Suche & Filter ausblenden':'Suche & Filter einblenden';});
    $('closeInspector').addEventListener('click',()=>{state.selected=null;$('inspector').classList.remove('open');renderDetail();renderList();if(orbit)orbit.setSelected(null);});
    $('toggleOrbit').addEventListener('click',()=>{state.orbitVisible=!state.orbitVisible;$('orbitStage').hidden=!state.orbitVisible;$('graphLegend').hidden=!state.orbitVisible;$('graphLimit').hidden=!state.orbitVisible;$('toggleOrbit').setAttribute('aria-expanded',String(state.orbitVisible));$('toggleOrbit').textContent=state.orbitVisible?'Graph ausblenden':'Graph einblenden';if(orbit)orbit.setPaused(!state.orbitVisible||!rotating);});
    $('rotateBtn').addEventListener('click',()=>{rotating=!rotating;$('rotateBtn').textContent=rotating?'Ⅱ':'▶';$('rotateBtn').setAttribute('aria-pressed',String(rotating));$('rotateBtn').setAttribute('aria-label',rotating?'Rotation pausieren':'Rotation starten');if(orbit)orbit.setPaused(!rotating);});
    $('zoomIn').addEventListener('click',()=>orbit?.zoom(1.15));$('zoomOut').addEventListener('click',()=>orbit?.zoom(1/1.15));$('resetOrbit').addEventListener('click',()=>orbit?.reset());
    $('exportBtn').addEventListener('click',()=>{$('exportDescription').textContent=`${fmt(matched.length)} aktuelle Treffer. Quellenverweise und Evidenzstatus bleiben enthalten. Nicht öffentlich weitergeben, wenn private Drive-Verweise enthalten sind.`;$('exportDialog').showModal();});
    $('exportCsv').addEventListener('click',()=>download('NEXUS_CT_GEFILTERTER_INDEX.csv',csvExport(matched),'text/csv;charset=utf-8'));
    $('exportJson').addEventListener('click',()=>download('NEXUS_CT_GEFILTERTER_INDEX.json',JSON.stringify({schema_version:'nexus-ct-hub-2.0',meta:DATA.meta,filter:state,records:matched,sources:DATA.sources},null,2),'application/json'));
    $('exportGraph').addEventListener('click',()=>download('NEXUS_CT_GEFILTERTER_GRAPH.json',JSON.stringify({schema_version:'nexus-ct-graph-1.0',note:'Vollständiger gefilterter Graph; UI-Anzeige ist auf 100 Artikel begrenzt.',filter:state,...graphFor(matched,DATA.topics,state.selected,Math.max(1,matched.length))},null,2),'application/json'));
    $('exportBookmarks').addEventListener('click',()=>download('NEXUS_CT_LESELISTE.json',JSON.stringify({schema:'nexus-ct-bookmarks-1',record_ids:[...saved]},null,2),'application/json'));
    $('importBookmarks').addEventListener('change',async event=>{const file=event.target.files?.[0];if(!file)return;try{if(file.size>500000)throw new Error('Die Datei ist größer als 500 kB.');const parsed=JSON.parse(await file.text());if(parsed.schema!=='nexus-ct-bookmarks-1'||!Array.isArray(parsed.record_ids))throw new Error('Kein gültiges Leselistenformat.');let n=0;parsed.record_ids.forEach(id=>{if(typeof id==='string'&&recordMap.has(id)&&!saved.has(id)){saved.add(id);n++;}});savePrefs();render();renderDetail();toast(`${n} neue Lesemarkierungen übernommen.`);}catch(error){toast(error.message||'Die Leseliste konnte nicht gelesen werden.');}finally{event.target.value='';}});
    document.addEventListener('keydown',e=>{if(e.key==='/'&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement?.tagName)&&!$('helpDialog').open&&!$('exportDialog').open){e.preventDefault();$('filters').classList.add('open');$('mobileFilters').setAttribute('aria-expanded','true');$('searchInput').focus();}if(e.key==='Escape')$('inspector').classList.remove('open');});
  }
  initFilters();bind();if(prefs.theme==='light')document.body.classList.add('light');renderMetrics();renderDetail();
  try{if(root.NexusOrbit){orbit=new root.NexusOrbit($('orbitCanvas'),{onStats:syncOrbitState,onSelect:id=>{if(id.startsWith('topic:'))changeFilter('topic',state.topic===id.slice(6)?'':id.slice(6));else if(id==='root:nexus')resetFilters();else selectRecord(id);},onHover:(node,pos)=>{const tip=$('orbitTooltip');tip.hidden=!node;if(node&&pos){tip.textContent=node.label;const x=Array.isArray(pos)?pos[0]:pos.x;const y=Array.isArray(pos)?pos[1]:pos.y;tip.style.left=Math.max(8,Math.min(x+15,$('orbitStage').clientWidth-270))+'px';tip.style.top=Math.max(8,Math.min(y+15,$('orbitStage').clientHeight-85))+'px';}}});orbit.setPaused(true);}else{graphError=true;}}
  catch(error){graphError=true;$('graphStats').textContent='Canvas nicht verfügbar · vollständige Liste nutzen';toast('Orbit nicht verfügbar. Suche und Artikelliste funktionieren unabhängig.');}
  render();if(matched[0]){state.selected=matched[0].id;renderDetail();renderList();renderGraph();}
  root.HubApp={data:DATA,getState:()=>({...state}),getMatches:()=>[...matched],setFilter:changeFilter,setView,selectRecord,getGraph:()=>currentGraph};
})(typeof window !== 'undefined' ? window : globalThis);
