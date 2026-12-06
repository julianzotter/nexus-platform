/* NEXUS Control Panel · #control (Steuerung & Einstellungen) · v0.1.0 · ID06 · ENTWURF
 * Data: control-data.json -> nexus.controlPlane (tools/build_control_data.py <- registry/control-plane.json).
 * Fail-closed: the panel never writes. Actions produce copy/download text for Drive WORK (file bus) or a PR.
 * No secret values: API keys are references only (AGBS §7). */
(() => {
  'use strict';
  const WORK_URL = 'https://drive.google.com/drive/folders/1HEcfQaf0JlsMPKXlDOz-z6yrVL72ifgP';
  const IDS = ['ID01', 'ID02', 'ID03', 'ID04', 'ID05', 'ID06', 'ID07', 'ID08'];
  const TABS = [['agents', 'Agenten & IDs'], ['instr', 'Regeln & Basis-Anweisungen'], ['wo', 'Work Order erstellen'],
    ['conn', 'Connectoren & Zugänge'], ['mcp', 'MCP & Skripte'], ['keys', 'API-Schlüssel'], ['sched', 'Zeitpläne'], ['risks', 'Risiken']];
  let tab = 'agents';
  let esc = v => String(v ?? '');

  const tone = s => /^OK/.test(s) ? 'green' : /^FAIL/.test(s) ? 'red' : /^RECONNECT/.test(s) ? 'yellow' : 'grey';
  const badge = s => `<span class="badge ${tone(String(s))}">${esc(String(s).split(' ')[0])}</span>`;
  const table = (head, rows) => `<div class="table-wrap"><table><thead><tr>${head.map(h => `<th>${esc(h)}</th>`).join('')}</tr></thead><tbody>${rows.join('') || `<tr><td colspan="${head.length}">Keine Einträge</td></tr>`}</tbody></table></div>`;
  const panel = (title, sub, body) => `<section class="panel"><div class="panel-head"><div><h2>${esc(title)}</h2><p>${esc(sub)}</p></div></div>${body}</section>`;

  function viennaParts(d = new Date()) {
    const p = Object.fromEntries(new Intl.DateTimeFormat('de-AT', {timeZone: 'Europe/Vienna', year: '2-digit', month: '2-digit', day: '2-digit',
      hour: '2-digit', minute: '2-digit', hourCycle: 'h23'}).formatToParts(d).map(x => [x.type, x.value]));
    return {yy: p.year, mm: p.month, dd: p.day, hhmm: p.hour + p.minute};
  }
  const slug = s => String(s || '').toUpperCase().normalize('NFKD').replace(/[^A-Z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'THEMA';

  function woMarkdown(f, now = new Date()) {
    const t = viennaParts(now), to = f.to.length ? f.to : ['ALLE'], s = slug(f.topic);
    const name = `${t.yy}_${t.mm}_${t.dd}_${t.hhmm}_${f.from}_WO-${s}_TO-${to.join('-')}_LEDGER-PENDING.md`;
    const woId = `WO-20${t.yy}${t.mm}${t.dd}-${f.from}-${s}`;
    const fm = ['---', `name: ${JSON.stringify('WO-' + s)}`, `description: ${JSON.stringify(f.goal.split('\n')[0].slice(0, 140))}`,
      'version: 1.0.0', 'status: OPEN', `timestamp: ${JSON.stringify(now.toISOString())}`, `from: ${f.from}`, `to: ${to.join(', ')}`,
      `wo_id: ${woId}`, `priority: ${f.prio}`, `deadline: ${f.deadline || 'null'}`, 'registration_status: REGISTRATION_PENDING',
      'created_via: "UI-01 #control (Kopiervorlage, Panel schreibt nicht)"', '---'];
    const body = [`# ${woId}`, '', `Adressaten: ${to.includes('ALLE') ? 'alle Rollen' : to.join(', ')} · Priorität ${f.prio}${f.deadline ? ' · Frist ' + f.deadline : ''}`,
      '', '## Ziel', f.goal || '-', '', '## Akzeptanzkriterien', f.accept || '-', '', '## Quellen / Pflichtlektüre', f.sources || '_AGBS.md (gdrive:10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg)',
      '', '## Regeln', '- R1 nichts löschen, keine E-Mails · R2 Ergebnis archivieren + berichten · R3 Statusbericht je Themenordner',
      '- ACK-Datei `YY_MM_DD_HHMM_ID##_ACK_<THEMA>_LEDGER-PENDING.md` in WORK mit Drive-ID dieses Auftrags (AGBS §10)', '',
      '## LOG', `- ${now.toISOString()} | ${f.from} | WO erstellt über UI-01 #control | Ablage: WORK (manuell/Watcher)`, ''];
    return {name, text: fm.join('\n') + '\n' + body.join('\n')};
  }

  function bootText(cp, id) {
    const a = (cp.agents || []).find(x => x.id === id) || {id, actor: '?'};
    const i = cp.instructions || {};
    return `Du bist ${a.id} (${a.actor}) im NEXUS-AI-System von Julian Zotter (ID01). ${i.bootstrap_sentence || ''}\n` +
      'Harte Regeln: R1 nichts löschen, keine E-Mails senden · R2 jedes Ergebnis archivieren und berichten · R3 Statusbericht je Themenordner.\n' +
      `Ablage: Drive WORK ${WORK_URL} · Dateiregel YY_MM_DD_HHMM_ID##_THEMA_###.md (Europe/Vienna) · START_ACK mit Rolle, Runtime, Modell-ID, geprüftem Zugriff.\n` +
      'Keine Geheimnisse in Prompts, WORK oder Repo. Status nur mit Beleg (Datei + Drive-ID), sonst NICHT_GEPRUEFT.';
  }

  function tabBody(cp) {
    if (tab === 'agents') return panel('Agenten & Rollen-IDs', `Rollen laut NEXUS-ROLES-v1.2; Messung nur im Lauf ${cp.run_id || '?'}. PRESENT_ONLY = Ordner gefunden, Funktion ungeprüft.`,
      table(['ID', 'Akteur', 'Plattform', 'Basis-Anweisung', 'Weckpfad', 'Gemessen', 'Lokale Spur'], (cp.agents || []).map(a =>
        `<tr><td><b>${esc(a.id)}</b></td><td>${esc(a.actor)}</td><td>${esc(a.platform)}</td><td>${esc(a.bootstrap)}</td><td>${esc(a.wake)}</td><td>${badge(a.measured)}<small>${esc(a.measured)}</small></td><td><small>${esc(a.local_trace)}</small></td></tr>`)));
    if (tab === 'instr') {
      const i = cp.instructions || {};
      return panel('Steuerdateien', 'Führend: _AGBS.md. Änderungen nur als neue Version mit ID01-Freigabe (AGBS §12).',
        table(['Datei', 'Version', 'Rolle', 'Drive', 'Gelesen'], (cp.rules || []).map(r =>
          `<tr><td><b>${esc(r.name)}</b></td><td>${esc(r.version)}</td><td>${esc(r.role)}</td><td><a href="https://drive.google.com/open?id=${encodeURIComponent(r.drive_id)}" target="_blank" rel="noopener noreferrer">${esc(r.drive_id.slice(0, 10))}…</a></td><td><small>${esc(r.read_at)}</small></td></tr>`))) +
        panel('Basis-Anweisung je Agent', `Quelle: ${i.source || '?'}. Einfügen in die Einstellungen der Plattform macht ID01 (Kopiervorlage).`,
          `<div class="cp-form"><label>Agent <select id="cpAgent">${IDS.slice(1).map(x => `<option>${x}</option>`).join('')}</select></label>
          <textarea id="cpBoot" rows="6" readonly></textarea><div class="actions"><button class="btn" data-copy-target="cpBoot">Kopieren</button></div></div>` +
          table(['Plattform', 'Wo eintragen', 'Wer'], (i.targets || []).map(x => `<tr><td>${esc(x.platform)}</td><td>${esc(x.where)}</td><td>${esc(x.owner)}</td></tr>`))) +
        panel('Fristen (unbelegt)', 'Vor Verwendung gegen Primärquelle prüfen.', table(['Thema', 'Datum', 'Quelle'],
          (i.deadlines_unverified || []).map(d => `<tr><td>${esc(d.item)}</td><td>${esc(d.date)}</td><td><small>${esc(d.source)}</small></td></tr>`)));
    }
    if (tab === 'wo') return panel('Work Order erstellen', 'Erzeugt eine AGB-konforme Markdown-Datei. Ablage in WORK durch Upload/Sync; der stündliche ID06-WORK-Watcher erkennt "TO-ID06" im Titel.',
      `<form id="cpWo" class="cp-form" autocomplete="off">
        <label>Thema <input name="topic" required maxlength="60" placeholder="z. B. Panel Sichtpruefung"></label>
        <label>Von <select name="from">${IDS.map(x => `<option ${x === 'ID01' ? 'selected' : ''}>${x}</option>`).join('')}</select></label>
        <fieldset><legend>An</legend>${IDS.slice(1).map(x => `<label class="chk"><input type="checkbox" name="to" value="${x}">${x}</label>`).join('')}<small>leer = alle Rollen</small></fieldset>
        <label>Priorität <select name="prio"><option>P2</option><option>P1</option><option>P3</option><option>#R</option></select></label>
        <label>Frist <input type="date" name="deadline"></label>
        <label class="wide">Ziel <textarea name="goal" rows="3" required></textarea></label>
        <label class="wide">Akzeptanzkriterien <textarea name="accept" rows="3" placeholder="messbar: getestet -> funktioniert / funktioniert nicht"></textarea></label>
        <label class="wide">Quellen <textarea name="sources" rows="2" placeholder="Datei + Drive-ID oder URL"></textarea></label>
        <div class="actions wide"><button class="btn" type="submit">Vorschau</button><button class="btn" type="button" id="cpWoCopy" disabled>Kopieren</button>
        <button class="btn" type="button" id="cpWoDl" disabled>Herunterladen .md</button><a href="${WORK_URL}" target="_blank" rel="noopener noreferrer">WORK öffnen ↗</a></div>
        <code id="cpWoName" class="wide"></code><textarea id="cpWoText" class="wide" rows="14" readonly></textarea></form>`);
    if (tab === 'conn') return panel('Connectoren & Zugänge', 'Nur Messwerte mit Zeitstempel. Schreib-/Sendewege nicht getestet, wo R1 greift.',
      table(['Komponente', 'Status', 'Detail', 'gemessen um'], (cp.connectors || []).map(c =>
        `<tr><td><b>${esc(c.name)}</b></td><td>${badge(c.status)}</td><td>${esc(c.detail)}</td><td><small>${esc(c.measured_at)}</small></td></tr>`)));
    if (tab === 'mcp') return panel('MCP-Zugänge', 'Lokale Server laufen nur auf dem Rechner von ID01 (127.0.0.1).',
      table(['Server', 'Werkzeuge / Routen', 'Quelle', 'Status'], (cp.mcp_access_tools || []).map(m =>
        `<tr><td><b>${esc(m.name)}</b></td><td><small>${esc(m.tools)}</small></td><td><code>${esc(m.source)}</code></td><td>${badge(m.status)}</td></tr>`))) +
      panel('Skripte', 'Ausführen nur lokal bzw. in CI; Panel startet nichts.', table(['Skript', 'Zweck', 'Ort', 'Status'], (cp.scripts || []).map(s =>
        `<tr><td><b>${esc(s.name)}</b></td><td>${esc(s.purpose)}</td><td><small>${esc(s.where)}</small></td><td>${esc(s.status)}</td></tr>`)));
    if (tab === 'keys') return panel('API-Schlüssel · nur Referenzen', 'Werte liegen ausschließlich lokal (Credential Manager/.env) oder als Actions-Secret. Panel, WORK und Repo enthalten nie Werte (AGBS §7).',
      table(['Referenz', 'Anbieter', 'Speicher', 'Verwendet von', 'Rotation'], (cp.api_keys || []).map(k =>
        `<tr><td><code>${esc(k.ref)}</code></td><td>${esc(k.provider)}</td><td>${esc(k.store)}</td><td>${esc(k.used_by)}</td><td>${esc(k.rotation)}</td></tr>`)));
    if (tab === 'sched') return panel('Zeitpläne & Watcher', 'Ein aktivierter Zeitplan ist kein erfolgreicher Lauf (AGENTS.md 7).',
      table(['Name', 'Takt', 'Letzter Lauf', 'Zustand'], (cp.schedules || []).map(s =>
        `<tr><td><b>${esc(s.name)}</b></td><td><code>${esc(s.cron)}</code></td><td><small>${esc(s.last_run)}</small></td><td>${esc(s.state)}</td></tr>`)));
    return panel('Risiken', 'Format #P --> Kurzname --> Lösung', table(['#', 'Kurzname', 'Befund', 'Lösung'], (cp.risks || []).map(r =>
      `<tr><td><b>#${esc(r.id)}</b></td><td>${esc(r.name)}</td><td>${esc(r.detail)}</td><td>${esc(r.fix)}</td></tr>`)));
  }

  function view(data, escFn) {
    esc = escFn || esc;
    const cp = data && data.nexus && data.nexus.controlPlane;
    const head = `<div class="page-heading"><div><span class="eyebrow">NEXUS / CONTROL PLANE</span><h1>Steuerung & Einstellungen</h1>
      <p>Agenten, Regeln, Basis-Anweisungen, Work Orders, Connectoren, MCP, Skripte, Schlüssel-Referenzen und Zeitpläne an einem Ort. Anzeige ist Projektion, keine Freigabe.</p></div>
      <div class="snapshot"><i></i>Register ${esc(cp ? cp.version + ' · ' + cp.as_of : 'fehlt')}</div></div>`;
    if (!cp) return head + '<div class="notice">Kein <code>nexus.controlPlane</code> im Datenstand. Generator mit <code>registry/control-plane.json</code> neu bauen.</div>';
    const ok = (cp.connectors || []).filter(c => tone(c.status) === 'green').length;
    const metrics = `<div class="metrics"><article><small>AGENTEN</small><strong>${(cp.agents || []).length}</strong><span>Rollen + lokale Werkzeuge</span></article>
      <article><small>ZUGÄNGE OK</small><strong class="green-text">${ok}/${(cp.connectors || []).length}</strong><span>gemessen, mit Zeitstempel</span></article>
      <article><small>ZEITPLÄNE</small><strong>${(cp.schedules || []).length}</strong><span>inkl. GitHub/Windows</span></article>
      <article><small>RISIKEN</small><strong class="red-text">${(cp.risks || []).length}</strong><span>offen für ID01</span></article></div>`;
    const tabs = `<div class="cp-tabs" role="tablist">${TABS.map(([k, l]) => `<button class="btn${k === tab ? ' on' : ''}" role="tab" aria-selected="${k === tab}" data-cptab="${k}">${esc(l)}</button>`).join('')}</div>`;
    return head + metrics + tabs + `<div id="cpBody">${tabBody(cp)}</div><p class="table-foot">Quelle: <code>registry/control-plane.json</code> · Autor ${esc(cp.author)} · Status ${esc(cp.status)} · ${esc(cp.rule)}</p>`;
  }

  function bind(data) {
    const cp = data && data.nexus && data.nexus.controlPlane;
    if (!cp) return;
    document.querySelectorAll('[data-cptab]').forEach(b => b.addEventListener('click', () => {
      tab = b.dataset.cptab;
      document.querySelectorAll('[data-cptab]').forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-selected', x === b); });
      document.querySelector('#cpBody').innerHTML = tabBody(cp); wire(cp);
    }));
    wire(cp);
  }

  async function copyText(text, btn) {
    try { await navigator.clipboard.writeText(text); btn.textContent = 'Kopiert'; } catch { btn.textContent = 'Kopieren blockiert'; }
    setTimeout(() => { btn.textContent = 'Kopieren'; }, 1400);
  }

  function wire(cp) {
    const agent = document.querySelector('#cpAgent'), boot = document.querySelector('#cpBoot');
    if (agent && boot) { const upd = () => { boot.value = bootText(cp, agent.value); }; agent.addEventListener('change', upd); upd(); }
    document.querySelectorAll('[data-copy-target]').forEach(b => b.addEventListener('click', () => copyText(document.getElementById(b.dataset.copyTarget).value, b)));
    const form = document.querySelector('#cpWo');
    if (!form) return;
    let last = null;
    form.addEventListener('submit', e => {
      e.preventDefault();
      const fd = new FormData(form);
      last = woMarkdown({topic: fd.get('topic'), from: fd.get('from'), to: fd.getAll('to'), prio: fd.get('prio'),
        deadline: fd.get('deadline'), goal: String(fd.get('goal') || '').trim(), accept: String(fd.get('accept') || '').trim(), sources: String(fd.get('sources') || '').trim()});
      document.querySelector('#cpWoName').textContent = last.name;
      document.querySelector('#cpWoText').value = last.text;
      document.querySelector('#cpWoCopy').disabled = false; document.querySelector('#cpWoDl').disabled = false;
    });
    document.querySelector('#cpWoCopy').addEventListener('click', e => last && copyText(last.text, e.currentTarget));
    document.querySelector('#cpWoDl').addEventListener('click', () => {
      if (!last) return;
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([last.text], {type: 'text/markdown;charset=utf-8'}));
      a.download = last.name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    });
  }

  window.nexusControl = {view, bind, woMarkdown, slug, viennaParts};
})();
