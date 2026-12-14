import {OrbitGraph} from "./orbit-graph.js";

const TEMPLATE = `
<link rel="stylesheet" href="/dashboard.css">
<div class="app">
  <header class="topbar">
    <a class="brand" href="/" aria-label="NEXUS Knowledge Hub Startseite"><span class="brand-mark" aria-hidden="true">N</span><span>NEXUS KNOWLEDGE HUB<small>AI · AEC · ENGINEERING</small></span></a>
    <span class="connection" id="connection"><span class="status-dot"></span><span id="connection-label">Verbindung prüfen</span></span>
  </header>
  <main>
    <section class="intro" aria-labelledby="page-title">
      <div><p class="eyebrow">C’T / AI · IT · AEC</p><h1 id="page-title">Wissen vernetzen.</h1><p class="intro-text">Dein Magazinarchiv als Wissensraum: Themen erkunden, Quellen prüfen, Anwendungen verbinden.</p></div>
      <span class="local-label">DEIN LOKALER BESTAND</span>
    </section>
    <section class="stats" aria-label="Archivbestand">
      <div class="stat"><span>Indexeinträge</span><strong id="stat-records">—</strong><small>Artikel und importierte Seiten</small></div>
      <div class="stat"><span>Hefte</span><strong id="stat-issues">—</strong><small>im vorhandenen Bestand</small></div>
      <div class="stat stat-accent"><span>Mit Volltext</span><strong id="stat-fulltext">—</strong><small>aus importierten Quellen</small></div>
      <div class="stat"><span>Nur Metadaten</span><strong id="stat-metadata">—</strong><small>Titel, Angaben und Links</small></div>
    </section>
    <p class="coverage" id="coverage" role="status">Bestand wird geladen.</p>
    <div class="bootstrap-error" id="bootstrap-error" hidden><span id="bootstrap-error-text"></span><button id="retry-bootstrap" class="text-button" type="button">Erneut versuchen</button></div>
    <form class="search-form" id="search-form" role="search">
      <label class="sr-only" for="query">Archiv durchsuchen</label><span class="search-icon" aria-hidden="true">⌕</span>
      <input id="query" type="search" placeholder="Titel, Thema oder Begriff suchen …" autocomplete="off" maxlength="400">
      <kbd aria-hidden="true">/</kbd><button class="primary" type="submit">Suchen <span aria-hidden="true">↗</span></button>
    </form>
    <div class="hub-toolbar">
      <div class="tabs" role="tablist" aria-label="Archivansichten"><button id="tab-graph" role="tab" aria-controls="graph-view" aria-selected="false" tabindex="-1" data-view="graph" type="button">◎ Wissensgraph</button><button id="tab-articles" role="tab" aria-controls="articles-view" aria-selected="true" data-view="articles" type="button">▤ Artikel & Quellen</button><button id="tab-mcp" role="tab" aria-controls="mcp-view" aria-selected="false" tabindex="-1" data-view="mcp" type="button">⌘ MCP & API</button></div>
      <label class="focus-control"><input id="nexus-focus" type="checkbox"><span class="switch" aria-hidden="true"></span><span>NEXUS-Fokus</span><span id="focus-count"></span></label>
    </div>
    <div class="active-domain" id="active-domain" hidden><span>THEMENFILTER</span><strong id="domain-label"></strong><button id="clear-domain" type="button" aria-label="Themenfilter entfernen">×</button></div>
    <section id="graph-view" class="graph-view" role="tabpanel" aria-labelledby="tab-graph" hidden>
      <div class="graph-heading"><div><p class="eyebrow">NEXUS-AI-AEC-ENGINEERING-KNOWLEDGEGRAPH</p><h2>Themen im Zusammenhang</h2></div><span id="graph-count">Bestand wird geladen</span></div>
      <div class="graph-stage"><canvas id="orbit" tabindex="0" role="img" aria-label="Dreidimensionale Themenkarte. Mit Maus ziehen oder Pfeiltasten drehen, mit Plus und Minus zoomen. Alle Themen sind auch in der Liste darunter auswählbar."></canvas><div class="graph-tooltip" id="graph-tooltip" hidden></div><div class="graph-controls" aria-label="Graphsteuerung"><button id="graph-in" type="button" aria-label="Graph vergrößern">+</button><button id="graph-out" type="button" aria-label="Graph verkleinern">−</button><button id="graph-reset" type="button" aria-label="Graphansicht zurücksetzen">↺</button></div><div class="graph-hud"><span class="graph-hud-title">KNOWLEDGE ORBIT</span><span>Ziehen: drehen · Scrollen: zoomen · Knoten: auswählen</span></div><div class="graph-state" id="graph-state" role="status">Graph wird geladen.</div></div>
      <p class="graph-note" id="graph-note">Kanten zeigen redaktionelle Themenzuordnungen. Sie sind keine geprüften fachlichen Aussagen.</p>
      <div class="graph-topic-heading"><h3>Themen erkunden</h3><button class="text-button" id="graph-refresh" type="button">Graph aktualisieren ↻</button></div><div id="graph-topics" class="graph-topics" aria-label="Themen mit verknüpften Artikeln"></div>
    </section>
    <div class="content-grid" id="articles-view" role="tabpanel" aria-labelledby="tab-articles">
      <aside class="filters" aria-label="Suchfilter">
        <div class="filter-heading"><h2>Eingrenzen</h2><button class="text-button" id="reset" type="button">Zurücksetzen</button></div>
        <label for="year">Jahrgang</label><select id="year"><option value="">Alle Jahrgänge</option></select>
        <label for="issue">Heft</label><select id="issue"><option value="">Alle Hefte</option></select>
        <label for="section">Rubrik</label><select id="section"><option value="">Alle Rubriken</option></select>
        <label for="text-coverage">Inhalt verfügbar</label><select id="text-coverage"><option value="all">Alle Einträge</option><option value="fulltext">Mit importiertem Volltext</option><option value="metadata">Nur Metadaten</option></select>
        <div class="filter-note"><span class="note-icon" aria-hidden="true">i</span><p>Ein Katalogeintrag ist noch kein importierter Volltext. Die Kennzeichnung am Treffer zeigt den verfügbaren Inhalt.</p></div>
        <div class="legend"><span class="badge fulltext">Volltext</span><span>Text lokal verfügbar</span><span class="badge metadata">Metadaten</span><span>Angaben und Quellenlinks</span></div>
      </aside>
      <section class="results" aria-labelledby="results-title" aria-busy="false">
        <div class="results-header"><div><p class="eyebrow">SUCHERGEBNIS</p><h2 id="results-title">Dein Archiv</h2></div><div class="results-actions"><span id="result-range"></span><button id="export" class="text-button" type="button" disabled>Seite als CSV ↓</button></div></div>
        <div class="state-panel" id="loading" role="status"><span class="spinner" aria-hidden="true"></span><h3>Archiv wird durchsucht</h3><p>Einen Moment bitte.</p></div>
        <div class="state-panel" id="error" role="alert" hidden><span class="state-symbol" aria-hidden="true">!</span><h3>Archiv nicht erreichbar</h3><p id="error-text"></p><button class="secondary" id="retry-search" type="button">Erneut versuchen</button></div>
        <div class="state-panel" id="empty" hidden><span class="state-symbol" aria-hidden="true">⌕</span><h3>Keine passenden Einträge</h3><p>Versuche einen anderen Suchbegriff oder lockere die Filter.</p><button class="secondary" id="empty-reset" type="button">Filter zurücksetzen</button></div>
        <div class="result-list" id="result-list"></div>
        <nav class="pagination" aria-label="Ergebnisseiten"><button class="secondary" id="previous" type="button" disabled>← Zurück</button><span id="pagination-label" aria-live="polite"></span><button class="secondary" id="next" type="button" disabled>Weiter →</button></nav>
        <p class="sr-only" id="result-announcement" aria-live="polite" aria-atomic="true"></p>
      </section>
    </div>
    <section id="mcp-view" class="mcp-view" role="tabpanel" aria-labelledby="tab-mcp" hidden>
      <div class="mcp-heading"><div><p class="eyebrow">LOKALE SCHNITTSTELLEN</p><h2>Wissen für deine Werkzeuge</h2><p>HTTP-Zugriff und MCP-Protokoll werden getrennt geprüft.</p></div><button class="secondary" id="mcp-refresh" type="button">Status prüfen ↻</button></div>
      <div class="mcp-status-grid"><div class="mcp-status-card"><span>Dashboard-API</span><strong id="api-status">Noch nicht geprüft</strong><small>Aktueller HTTP-Zugriff auf den Archivbestand</small></div><div class="mcp-status-card"><span>MCP-Verbindung</span><strong id="mcp-status">Noch nicht geprüft</strong><small id="mcp-status-note">Ein erreichbares Dashboard bestätigt keine MCP-Verbindung.</small></div></div>
      <div class="mcp-workspace"><section><h3>Verfügbare Lesewerkzeuge</h3><div id="mcp-tools" class="mcp-tools"></div></section><section class="mcp-console"><h3>Lesefunktion prüfen</h3><label for="tool-name">Werkzeug</label><select id="tool-name"><option value="">Werkzeug wählen</option></select><label for="tool-args">Argumente als JSON</label><textarea id="tool-args" rows="7" spellcheck="false" aria-describedby="mcp-run-note">{}</textarea><p id="mcp-run-note">Die Prüfung nutzt das lesende HTTP-Äquivalent. Sie bestätigt keinen MCP-Protokollhandshake.</p><button class="primary" id="tool-run" type="button" disabled>HTTP-Leseabfrage ausführen →</button><p class="tool-result-status" id="tool-result-status" role="status">Noch keine Leseabfrage ausgeführt.</p><pre id="tool-result" tabindex="0" aria-label="Ergebnis der HTTP-Leseabfrage"></pre></section></div>
    </section>
    <footer><span>NEXUS Knowledge Hub · c’t</span><span>Quellen, redaktionelle Themenzuordnung und verfügbare Volltexte bleiben unterscheidbar.</span></footer>
  </main>
</div>
<dialog id="detail" aria-labelledby="detail-title">
  <div class="detail-top"><span class="eyebrow">ARTIKEL & FUNDSTELLEN</span><button class="close" id="detail-close" type="button" aria-label="Detailansicht schließen">×</button></div>
  <div id="detail-body"><h2 id="detail-title">Artikel wird geladen</h2></div>
</dialog>`;

const number = new Intl.NumberFormat("de-AT");
const idOf = (item) => String(item.article_id ?? item.id ?? "");
const text = (value) => value === null || value === undefined ? "" : String(value);
const make = (tag, className = "", value = "") => {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (value !== "") node.textContent = text(value);
  return node;
};
function safeUrl(value) {
  if (!value) return null;
  try { const url = new URL(String(value), window.location.href); return ["http:", "https:"].includes(url.protocol) ? url.href : null; }
  catch { return null; }
}
function pageLabel(start, end) {
  if (start === null || start === undefined || start === "") return "nicht zugeordnet";
  return end !== null && end !== undefined && String(end) !== String(start) ? text(start) + "–" + text(end) : text(start);
}
function metadataLine(item) {
  const pieces = [];
  if (item.issue_title) pieces.push(item.issue_title);
  else if (item.issue || item.year) pieces.push("c’t " + text(item.issue) + "/" + text(item.year));
  if (item.pages_printed) pieces.push("Druckseite " + text(item.pages_printed));
  if (Array.isArray(item.authors) && item.authors.length) pieces.push(item.authors.join(", "));
  return pieces.join(" · ");
}
function statusBadge(item) {
  if (item.has_fulltext) return make("span", "badge fulltext", "Volltext");
  if (/ocr/i.test(text(item.extraction_status))) return make("span", "badge pending", "OCR offen");
  return make("span", "badge metadata", "Metadaten");
}
function sourceLink(label, value, className = "source-link") {
  const href = safeUrl(value);
  if (!href) return null;
  const a = make("a", className, label + " ↗");
  a.href = href; a.target = "_blank"; a.rel = "noopener noreferrer";
  return a;
}

export class CtDashboard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode: "open"});
    this.shadowRoot.innerHTML = TEMPLATE;
    if (typeof window.NEXUS_DASHBOARD_CSS === "string") { const style = make("style"); style.textContent = window.NEXUS_DASHBOARD_CSS; this.shadowRoot.querySelector("link[rel=stylesheet]").replaceWith(style); }
    this.snapshot = null;
    const snapshotNode = document.getElementById("nexus-snapshot");
    if (snapshotNode) { try { this.snapshot = JSON.parse(snapshotNode.textContent); } catch { this.snapshotError = "Der eingebettete Katalog-Snapshot ist nicht lesbar."; } }
    this.state = {query: "", year: "", issue: "", section: "", domain: "", coverage: "all", offset: 0, limit: 20, nexusOnly: false};
    this.items = []; this.issues = []; this.total = 0;
    this.searchSequence = 0; this.detailSequence = 0; this.graphSequence = 0; this.mcpTools = []; this.view = "graph";
    this.bookmarks = new Set(); this.initialized = false;
    this.keyHandler = (event) => {
      const target = event.composedPath()[0];
      if (event.key === "/" && !this.$("detail").open && !/^(INPUT|TEXTAREA|SELECT)$/.test(target?.tagName || "") && !target?.isContentEditable) {
        event.preventDefault(); this.$("query").focus();
      }
    };
  }
  $(id) { return this.shadowRoot.getElementById(id); }
  connectedCallback() {
    if (!this.initialized) {
      this.initialized = true;
      const params = new URLSearchParams(location.search);
      this.state.query = params.get("q") || "";
      this.state.year = params.get("year") || "2026";
      this.state.issue = params.get("issue") || "";
      this.state.section = params.get("section") || "";
      this.state.domain = params.get("domain") || "";
      this.state.coverage = ["all","metadata","fulltext"].includes(params.get("coverage")) ? params.get("coverage") : "all";
      this.$("text-coverage").value = this.state.coverage;
      this.state.nexusOnly = params.get("nexus_only") === "1";
      this.$("nexus-focus").checked = this.state.nexusOnly;
      this.$("query").value = this.state.query;
      try { const saved = JSON.parse(localStorage.getItem("ct-archive-bookmarks-v1") || "[]"); if (Array.isArray(saved)) this.bookmarks = new Set(saved.filter(x => typeof x === "string")); } catch {}
      this.bindEvents();
    }
    this.graph = new OrbitGraph(this.$("orbit"), this.$("graph-tooltip"), node => this.selectGraphNode(node));
    document.addEventListener("keydown", this.keyHandler);
    this.setView(this.view, false);
    this.loadBootstrap().finally(() => { if (this.isConnected) this.search(); });
  }
  disconnectedCallback() {
    document.removeEventListener("keydown", this.keyHandler);
    clearTimeout(this.searchTimer);
    this.searchController?.abort(); this.detailController?.abort(); this.bootstrapController?.abort(); this.graphController?.abort(); this.mcpController?.abort(); this.graph?.destroy();
  }
  bindEvents() {
    const tabs = [...this.shadowRoot.querySelectorAll("[data-view]")];
    for (const tab of tabs) {
      tab.addEventListener("click", () => this.setView(tab.dataset.view));
      tab.addEventListener("keydown", event => {
        if (!["ArrowLeft","ArrowRight","Home","End"].includes(event.key)) return;
        event.preventDefault(); const index = tabs.indexOf(tab); const target = event.key === "Home" ? tabs[0] : event.key === "End" ? tabs[tabs.length-1] : tabs[(index+(event.key === "ArrowLeft" ? -1 : 1)+tabs.length)%tabs.length]; this.setView(target.dataset.view); target.focus();
      });
    }
    this.$("nexus-focus").addEventListener("change", () => { this.state.nexusOnly = this.$("nexus-focus").checked; this.state.offset = 0; this.search(); });
    this.$("text-coverage").addEventListener("change", () => { this.state.coverage = this.$("text-coverage").value; this.state.offset = 0; this.search(); });
    this.$("clear-domain").addEventListener("click", () => { this.state.domain = ""; this.$("active-domain").hidden = true; this.state.offset = 0; this.search(); });
    this.$("graph-in").addEventListener("click", () => this.graph?.scale(1.2)); this.$("graph-out").addEventListener("click", () => this.graph?.scale(1/1.2)); this.$("graph-reset").addEventListener("click", () => this.graph?.reset());
    this.$("graph-refresh").addEventListener("click", () => this.loadGraph()); this.$("mcp-refresh").addEventListener("click", () => this.loadMcp());
    this.$("tool-name").addEventListener("change", () => this.selectTool()); this.$("tool-run").addEventListener("click", () => this.runTool());
    this.$("search-form").addEventListener("submit", event => { event.preventDefault(); clearTimeout(this.searchTimer); this.state.query = this.$("query").value.trim(); this.state.offset = 0; this.search(); });
    this.$("query").addEventListener("input", () => {
      clearTimeout(this.searchTimer); this.searchController?.abort(); this.searchSequence += 1;
      this.searchTimer = setTimeout(() => { this.state.query = this.$("query").value.trim(); this.state.offset = 0; this.search(); }, 260);
    });
    for (const key of ["year", "issue", "section"]) this.$(key).addEventListener("change", () => {
      clearTimeout(this.searchTimer); this.state.query = this.$("query").value.trim(); this.state[key] = this.$(key).value; this.state.offset = 0;
      if (key === "year") { this.state.issue = ""; this.renderIssueOptions(); }
      this.search();
    });
    for (const key of ["reset", "empty-reset"]) this.$(key).addEventListener("click", () => this.reset());
    this.$("retry-search").addEventListener("click", () => this.search());
    this.$("retry-bootstrap").addEventListener("click", () => this.loadBootstrap().finally(() => this.search()));
    this.$("previous").addEventListener("click", () => this.paginate(-1));
    this.$("next").addEventListener("click", () => this.paginate(1));
    this.$("export").addEventListener("click", () => this.exportPage());
    this.$("detail-close").addEventListener("click", () => this.$("detail").close());
    this.$("detail").addEventListener("close", () => { this.detailController?.abort(); this.detailSequence += 1; this.detailOpener?.focus(); });
    this.$("detail").addEventListener("click", event => {
      if (event.target !== this.$("detail")) return;
      const r = event.target.getBoundingClientRect();
      if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) event.target.close();
    });
  }
  async request(path, signal, options = {}) {
    if (this.snapshotError) throw new Error(this.snapshotError);
    if (this.snapshot) { if (signal?.aborted) throw new DOMException("Aborted", "AbortError"); return this.snapshotRequest(path, options); }
    const response = await fetch(path, {signal, credentials: "same-origin", ...options, headers: {Accept: "application/json", ...options.headers}});
    if (!response.ok) {
      let detail = "";
      try { const data = await response.json(); detail = typeof data.detail === "string" ? data.detail : typeof data.error === "string" ? data.error : ""; } catch {}
      const error = new Error(detail || "Der lokale Dienst antwortet mit HTTP " + response.status + "."); error.status = response.status; throw error;
    }
    return response.json();
  }
  connection(ok) {
    if (this.snapshot) { this.$("connection").classList.remove("connected"); this.$("connection-label").textContent = "Katalog-Snapshot"; this.$("api-status").textContent = "Offline-Snapshot"; return; }
    this.$("connection").classList.toggle("connected", ok);
    this.$("connection-label").textContent = ok ? "Lokal verbunden" : "Verbindung unterbrochen";
    this.$("api-status").textContent = ok ? "HTTP erreichbar" : "HTTP nicht erreichbar";
  }
  async loadBootstrap() {
    this.bootstrapController?.abort(); const controller = new AbortController(); this.bootstrapController = controller;
    const results = await Promise.allSettled([this.request("/api/stats", controller.signal), this.request("/api/issues", controller.signal)]);
    if (controller.signal.aborted || !this.isConnected) return;
    let failed = false;
    if (results[0].status === "fulfilled") {
      const stats = results[0].value;
      this.$("focus-count").textContent = Number.isFinite(stats.nexus_selected_records) ? number.format(stats.nexus_selected_records) : "";
      for (const [id, key] of [["stat-records", "records"], ["stat-issues", "issues"], ["stat-fulltext", "fulltext_records"], ["stat-metadata", "metadata_only_records"]]) this.$(id).textContent = Number.isFinite(stats[key]) ? number.format(stats[key]) : "—";
      let note = text(stats.coverage_note);
      if (stats.fulltext_records === 0) note = "Der aktuelle Index enthält Metadaten. Für die Volltextsuche zuerst eine lokale PDF-Quelle importieren.";
      if (this.snapshot) note = "Katalog-Snapshot" + (this.snapshot.as_of ? " · Stand " + text(this.snapshot.as_of) : "") + ". Die Suche läuft in den eingebetteten Metadaten. Volltexte und MCP benötigen den lokalen Archivdienst.";
      this.$("coverage").textContent = note || "Der Suchumfang entspricht den tatsächlich importierten Quellen.";
      this.fillSelect("section", Array.isArray(stats.sections) ? stats.sections.map(v => ({value: text(v), label: text(v)})) : [], "Alle Rubriken", this.state.section);
      this.state.section = this.$("section").value;
    } else failed = true;
    if (results[1].status === "fulfilled") {
      const data = results[1].value; this.issues = Array.isArray(data) ? data : Array.isArray(data.items) ? data.items : [];
      const years = [...new Set(this.issues.map(x => text(x.year)).filter(Boolean))].sort((a,b) => Number(b) - Number(a));
      this.fillSelect("year", years.map(v => ({value: v, label: v})), "Alle Jahrgänge", this.state.year);
      this.state.year = this.$("year").value; this.renderIssueOptions();
    } else failed = true;
    this.$("bootstrap-error").hidden = !failed;
    if (failed) this.$("bootstrap-error-text").textContent = "Bestandsübersicht oder Filter konnten nicht geladen werden. Die Suche kann trotzdem verfügbar sein.";
  }
  fillSelect(id, options, label, selected) {
    const select = this.$(id); select.replaceChildren();
    const first = make("option", "", label); first.value = ""; select.append(first);
    for (const entry of options) { const opt = make("option", "", entry.label); opt.value = entry.value; select.append(opt); }
    select.value = options.some(o => o.value === selected) ? selected : "";
  }
  renderIssueOptions() {
    const rows = this.issues.filter(x => !this.state.year || text(x.year) === this.state.year);
    const values = [...new Set(rows.map(x => text(x.issue)).filter(Boolean))].sort((a,b) => Number(a) - Number(b));
    this.fillSelect("issue", values.map(value => {
      const count = rows.filter(x => text(x.issue) === value).reduce((n,x) => n + (Number(x.records) || 0), 0);
      return {value, label: "Heft " + value.padStart(2, "0") + (count ? " · " + number.format(count) + " Einträge" : "")};
    }), "Alle Hefte", this.state.issue); this.state.issue = this.$("issue").value;
  }
  reset() {
    clearTimeout(this.searchTimer); this.state = {...this.state, query: "", year: "", issue: "", section: "", domain: "", coverage: "all", offset: 0, nexusOnly: false}; this.$("nexus-focus").checked = false; this.$("active-domain").hidden = true; this.$("text-coverage").value = "all";
    this.$("query").value = ""; this.$("year").value = ""; this.$("section").value = ""; this.renderIssueOptions(); this.search(); this.$("query").focus();
  }
  setSearchState(name) {
    for (const id of ["loading", "error", "empty"]) this.$(id).hidden = id !== name;
    this.$("result-list").hidden = name !== "ready";
    this.shadowRoot.querySelector(".results").setAttribute("aria-busy", String(name === "loading"));
    this.$("export").disabled = name !== "ready" || !this.items.length;
    if (name !== "ready") { this.$("previous").disabled = true; this.$("next").disabled = true; this.$("result-range").textContent = ""; this.$("pagination-label").textContent = ""; }
  }
  async search() {
    if (this.view === "graph") this.loadGraph();
    this.searchController?.abort(); const controller = new AbortController(); this.searchController = controller;
    const sequence = ++this.searchSequence; this.setSearchState("loading");
    const params = new URLSearchParams({q: this.state.query, limit: String(this.state.limit), offset: String(this.state.offset)});
    params.set("coverage", this.state.coverage);
    for (const key of ["year", "issue", "section", "domain"]) if (this.state[key]) params.set(key, this.state[key]);
    if (this.state.nexusOnly) params.set("nexus_only", "1");
    try {
      const result = await this.request("/api/search?" + params, controller.signal);
      if (sequence !== this.searchSequence || !this.isConnected) return;
      if (!Array.isArray(result.items) || !Number.isFinite(result.total)) throw new Error("Der Dienst hat keine gültige Trefferliste geliefert.");
      this.items = result.items; this.total = result.total; this.connection(true);
      this.$("results-title").textContent = number.format(this.total) + (this.total === 1 ? " Eintrag" : " Einträge");
      this.$("result-announcement").textContent = this.$("results-title").textContent + " gefunden.";
      this.renderResults(); this.setSearchState(this.items.length ? "ready" : "empty");
      this.$("previous").disabled = this.state.offset === 0;
      this.$("next").disabled = this.state.offset + this.items.length >= this.total;
      if (this.total) {
        const range = number.format(this.state.offset + 1) + "–" + number.format(this.state.offset + this.items.length) + " von " + number.format(this.total);
        this.$("result-range").textContent = range;
        this.$("pagination-label").textContent = "Seite " + number.format(Math.floor(this.state.offset / this.state.limit) + 1) + " / " + number.format(Math.ceil(this.total / this.state.limit));
      }
    } catch (error) {
      if (error.name === "AbortError" || sequence !== this.searchSequence || !this.isConnected) return;
      this.connection(false); this.setSearchState("error");
      this.$("results-title").textContent = "Suche unterbrochen";
      this.$("error-text").textContent = error.message || "Bitte prüfen, ob der lokale Archivdienst läuft.";
    }
  }
  renderResults() {
    const list = this.$("result-list"); list.replaceChildren();
    for (const item of this.items) {
      const card = make("article", "result-card"), top = make("div", "card-top"), tags = make("div", "tag-list");
      top.append(make("span", "issue-label", item.issue_title || "c’t " + text(item.issue) + "/" + text(item.year)), statusBadge(item));
      const heading = make("h3"), open = make("button", "result-title", item.title || "Eintrag ohne Quelltitel"); open.type = "button";
      open.addEventListener("click", () => this.openDetail(item, open)); heading.append(open);
      card.append(top, heading, make("p", "byline", metadataLine(item)));
      if (item.snippet) card.append(make("p", "snippet", item.snippet));
      else if (item.subtitle) card.append(make("p", "snippet", item.subtitle));
      for (const tag of (Array.isArray(item.tags) ? item.tags : []).slice(0,4)) tags.append(make("span", "tag", tag));
      if (tags.childElementCount) card.append(tags);
      const bottom = make("div", "card-bottom"), detail = make("button", "text-button", "Details & Fundstellen →"); detail.type = "button"; detail.addEventListener("click", () => this.openDetail(item, detail));
      bottom.append(detail);
      if (this.bookmarks.has(idOf(item))) bottom.append(make("span", "saved-label", "★ Gemerkt"));
      card.append(bottom); list.append(card);
    }
  }
  snapshotRequest(path, options) {
    const url = new URL(path, "http://snapshot.invalid"), p = url.searchParams, rows = Array.isArray(this.snapshot.records) ? this.snapshot.records : [];
    const snapshotItem = row => ({...row,has_fulltext:false,text:"",text_length:0,text_truncated:false,extraction_status:"metadata_only",snapshot:true});
    if (options.method && options.method !== "GET") throw new Error("Der Offline-Snapshot kann keine MCP-Werkzeuge ausführen. Bitte den lokalen Archivdienst öffnen.");
    if (url.pathname === "/api/stats") return {...(this.snapshot.stats || {}),records:rows.length,metadata_only_records:rows.length,fulltext_records:0};
    if (url.pathname === "/api/issues") return this.snapshot.issues || [];
    if (url.pathname === "/api/mcp/status") return {configured:false,runtime_status:"not_connected",transport:"offline",tools:[],message:"Im Katalog-Snapshot besteht keine MCP-Verbindung. Werkzeugaufrufe sind im gestarteten lokalen Archivdienst verfügbar."};
    const folded = value => text(value).normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLocaleLowerCase("de");
    const query = p.get("q") || "", terms = folded(query).match(/"[^"]+"|\S+/g) || [];
    const domainsOf = row => Array.isArray(row.domain_ids) ? row.domain_ids : (row.classifications || []).map(x=>x.domain_id || x.id);
    const filtered = rows.filter(row => {
      if (p.get("coverage") === "fulltext") return false;
      if (p.get("year") && text(row.year) !== p.get("year")) return false;
      if (p.get("issue") && text(row.issue) !== p.get("issue")) return false;
      if (p.get("section") && text(row.section) !== p.get("section")) return false;
      if (p.get("domain") && !domainsOf(row).includes(p.get("domain"))) return false;
      if (["1","true"].includes(p.get("nexus_only")) && ![true,1,"1","true","True"].includes(row.nexus_selected)) return false;
      const haystack = folded([row.title,row.subtitle,(row.authors||[]).join(" "),(row.tags||[]).join(" "),row.section,row.issue_title].join(" "));
      return terms.every(term => haystack.includes(term.replace(/^"|"$/g,"")));
    });
    if (url.pathname === "/api/search") { const limit = Math.max(1,Math.min(100,Number(p.get("limit"))||20)),offset = Math.max(0,Number(p.get("offset"))||0); return {query,total:filtered.length,limit,offset,items:filtered.slice(offset,offset+limit).map(snapshotItem)}; }
    if (url.pathname === "/api/graph") {
      const graph = this.snapshot.graph || {nodes:[],edges:[],domains:[]}, ids = new Set(filtered.map(idOf));
      const nodes = (graph.nodes || []).filter(n => n.kind === "root" || n.type === "root" || n.kind === "topic" || n.type === "domain" || ids.has(text(n.article_id)));
      const visible = new Set(nodes.map(n => text(n.id))); const counts = new Map();
      for (const row of filtered) for (const id of domainsOf(row)) counts.set(id,(counts.get(id)||0)+1);
      return {...graph,nodes,edges:(graph.edges||[]).filter(e=>visible.has(text(e.source))&&visible.has(text(e.target))),domains:(graph.domains||[]).map(d=>({...d,count:counts.has(d.id)?counts.get(d.id):0})),counts:{...(graph.counts||{}),total_records:filtered.length,visible_articles:nodes.filter(n=>n.kind==="article"||n.type==="article").length},scope_note:"Offline-Metadaten; die Graphdarstellung zeigt eine begrenzte Auswahl verknüpfter Artikel."};
    }
    if (url.pathname.startsWith("/api/article/")) {
      const tail = url.pathname.slice("/api/article/".length), isRefs = tail.endsWith("/references"), id = decodeURIComponent(isRefs ? tail.slice(0,-"/references".length) : tail);
      const row = rows.find(x=>idOf(x)===id); if (!row) throw new Error("Der Eintrag ist in diesem Snapshot nicht enthalten.");
      if (isRefs) return {article_id:id,pages_printed:row.pages_printed,pdf_start:row.pdf_start,pdf_end:row.pdf_end,source_file:row.source_file,local_available:false,sha256:row.provenance?.source_sha256,read_url:row.read_url,pdf_url:row.pdf_url};
      return snapshotItem(row);
    }
    throw new Error("Diese Funktion benötigt den lokalen Archivdienst.");
  }
  setView(view, load = true) {
    if (!["graph","articles","mcp"].includes(view)) return;
    this.view = view;
    for (const name of ["graph","articles","mcp"]) { this.$(name+"-view").hidden = name !== view; const tab = this.$("tab-"+name); tab.setAttribute("aria-selected",String(name===view)); tab.tabIndex = name===view?0:-1; }
    if (view === "graph") { requestAnimationFrame(()=>this.graph?.resize()); if (load) this.loadGraph(); }
    if (view === "mcp" && load) this.loadMcp();
  }
  async loadGraph() {
    this.graphController?.abort(); const controller = new AbortController(); this.graphController = controller; const sequence = ++this.graphSequence;
    this.$("graph-state").hidden = false; this.$("graph-state").textContent = "Graph wird geladen.";
    const params = new URLSearchParams({q:this.state.query});
    for (const key of ["year","issue"]) if(this.state[key]) params.set(key,this.state[key]);
    if(this.state.nexusOnly) params.set("nexus_only","1");
    try {
      const data = await this.request("/api/graph?"+params,controller.signal);
      if(controller.signal.aborted||sequence!==this.graphSequence||!this.isConnected)return;
      const domains = new Map((data.domains||[]).map(d=>[text(d.id),d]));
      const nodes = (data.nodes||[]).map(n=>{
        const domain = domains.get(text(n.domain_id||n.id).replace(/^domain:/,""));
        return {...n,id:text(n.id),kind:(n.kind||n.type)==="domain"?"topic":n.kind||n.type,label:text(n.label),count:domain?.count??n.count,color:domain?.color??n.color};
      });
      this.graphData = {...data,nodes,edges:data.edges||[]}; this.graph?.setData(this.graphData); this.graph?.resize();
      this.$("graph-state").hidden = nodes.length > 0;
      if(!nodes.length)this.$("graph-state").textContent="Für diese Auswahl sind keine Graphdaten vorhanden.";
      const visible = data.counts?.visible_articles ?? nodes.filter(n=>n.kind==="article").length;
      const classified = data.counts?.classified_records ?? data.total_articles;
      this.$("graph-count").textContent = number.format(visible)+" sichtbare Artikel"+(Number.isFinite(classified)?" / "+number.format(classified)+" zugeordnet":"");
      this.$("graph-note").textContent = "Kanten = redaktionelle, regelbasierte Themenzuordnung; keine fachlich bestätigten Wirkungsbeziehungen."+(data.rules_version?" Regelstand "+text(data.rules_version)+".":"")+(data.truncated?" Die Darstellung begrenzt die Artikelknoten; Themenfilter durchsuchen den gesamten zugeordneten Bestand.":"")+(this.snapshot?" Offline-Metadaten aus dem eingebetteten Snapshot.":"");
      const topics = this.$("graph-topics"); topics.replaceChildren();
      for(const node of nodes.filter(n=>n.kind==="topic")){
        const button=make("button","topic-button");button.type="button";
        const dot=make("span","topic-dot");if(node.color)dot.style.backgroundColor=node.color;
        button.append(dot,make("span","",node.label),make("strong","",Number.isFinite(node.count)?number.format(node.count):""));
        button.addEventListener("click",()=>this.selectGraphNode(node));topics.append(button);
      }
    }catch(error){if(error.name==="AbortError"||sequence!==this.graphSequence)return;this.graph?.setData({nodes:[],edges:[]});this.$("graph-topics").replaceChildren();this.$("graph-state").hidden=false;this.$("graph-state").textContent="Graph konnte nicht geladen werden: "+error.message;this.$("graph-count").textContent="Nicht verfügbar";}
  }
  selectGraphNode(node) {
    if(node.kind==="root"||node.type==="root"){this.graph?.reset();return;}
    if(node.kind==="topic"||node.type==="domain"){
      this.state.domain=text(node.domain_id||node.id).replace(/^domain:/,"");this.state.offset=0;
      this.$("domain-label").textContent=node.label;this.$("active-domain").hidden=false;this.setView("articles",false);this.search();this.$("tab-articles").focus();return;
    }
    if(node.article_id)this.openDetail({article_id:node.article_id,title:node.label},this.$("orbit"));
  }
  async loadMcp() {
    this.mcpController?.abort();const controller=new AbortController();this.mcpController=controller;
    this.$("mcp-status").textContent="Status wird geprüft";
    try{
      const result=await this.request("/api/mcp/status",controller.signal);if(controller.signal.aborted)return;
      const status=text(result.runtime_status||result.status);
      const labels={connected:"MCP-Verbindung geprüft",not_tested:"Noch kein MCP-Test",not_connected:"Nicht verbunden",offline:"Nicht verbunden",error:"MCP-Prüfung fehlgeschlagen",configured:"Konfiguriert · ungeprüft"};
      this.$("mcp-status").textContent=labels[status]||(result.configured?"Konfiguriert · ungeprüft":"Nicht verbunden");
      this.$("mcp-status-note").textContent=result.message||("Transport: "+text(result.transport||"unbekannt")+". HTTP-Erreichbarkeit ist kein MCP-Nachweis.");
      this.mcpTools=Array.isArray(result.tools)?result.tools:[];const list=this.$("mcp-tools");list.replaceChildren();
      this.fillSelect("tool-name",this.mcpTools.map(t=>({value:t.name,label:t.name})),"Werkzeug wählen",this.$("tool-name").value);
      for(const tool of this.mcpTools){const card=make("button","tool-card");card.type="button";card.append(make("strong","",tool.name),make("span","",tool.description||"Lesender Zugriff auf den lokalen Archivbestand."));card.addEventListener("click",()=>{this.$("tool-name").value=tool.name;this.selectTool();this.$("tool-args").focus();});list.append(card);}
      if(!this.mcpTools.length)list.append(make("p","text-unavailable",this.snapshot?"Der Snapshot enthält keine aktive Werkzeugverbindung. Im lokalen Archivdienst können die tatsächlichen MCP-Lesewerkzeuge abgerufen und geprüft werden.":"Der Dienst hat keine Werkzeugliste geliefert. Prüfe die lokale MCP-Konfiguration und den Serverstatus."));
      this.selectTool();
    }catch(error){if(error.name==="AbortError")return;this.$("mcp-status").textContent="Nicht erreichbar";this.$("mcp-status-note").textContent=error.message;this.$("tool-run").disabled=true;}
  }
  selectTool() {
    const tool=this.mcpTools.find(t=>t.name===this.$("tool-name").value);this.$("tool-run").disabled=!tool||!!this.snapshot;if(!tool)return;
    const schema=tool.inputSchema||tool.input_schema||{},args={};
    for(const key of schema.required||[]){const def=schema.properties?.[key]||{};if(["q","query"].includes(key))args[key]=this.state.query;else if(["id","article_id"].includes(key))args[key]=this.items[0]?idOf(this.items[0]):"";else if(key==="year")args[key]=Number(this.state.year)||2026;else if(def.default!==undefined)args[key]=def.default;else if(def.type==="integer"||def.type==="number")args[key]=key==="limit"?5:0;else if(def.type==="boolean")args[key]=false;else if(def.type==="array")args[key]=[];else args[key]="";}
    this.$("tool-args").value=JSON.stringify(args,null,2);
  }
  async runTool() {
    const name=this.$("tool-name").value;if(!name||this.snapshot)return;let args;
    try{args=JSON.parse(this.$("tool-args").value);if(!args||Array.isArray(args)||typeof args!=="object")throw new Error("Bitte ein JSON-Objekt mit Argumenten eingeben.");}catch(error){this.$("tool-result-status").textContent="Ungültige Argumente: "+error.message;return;}
    this.$("tool-run").disabled=true;this.$("tool-result-status").textContent="HTTP-Lesefunktion wird geprüft …";this.$("tool-result").textContent="";
    try{
      let path;const params=new URLSearchParams();
      if(name==="search_articles"){params.set("q",text(args.query??args.q??""));for(const key of ["year","issue","section","limit","offset","coverage","nexus_only"])if(args[key]!==undefined&&args[key]!==null)params.set(key,text(args[key]));path="/api/search?"+params;}
      else if(name==="get_article"){if(!args.article_id&&!args.id)throw new Error("article_id fehlt.");path="/api/article/"+encodeURIComponent(text(args.article_id??args.id));}
      else if(name==="list_issues"){if(args.year)params.set("year",text(args.year));path="/api/issues?"+params;}
      else if(name==="get_topic_statistics"){params.set("topic",text(args.topic??""));path="/api/topics?"+params;}
      else if(name==="get_graph_context"){if(!args.article_id&&!args.id)throw new Error("article_id fehlt.");path="/api/graph/"+encodeURIComponent(text(args.article_id??args.id));}
      else if(["get_statistics","index_stats","get_stats"].includes(name))path="/api/stats";
      else if(["get_page_reference","get_article_references"].includes(name)){if(!args.article_id&&!args.id)throw new Error("article_id fehlt.");path="/api/article/"+encodeURIComponent(text(args.article_id??args.id))+"/references";}
      else throw new Error("Für dieses Werkzeug ist hier kein HTTP-Äquivalent hinterlegt. Bitte über den MCP-Client aufrufen.");
      const result=await this.request(path);this.$("tool-result").textContent=JSON.stringify(result,null,2);this.$("tool-result-status").textContent="HTTP-Leseabfrage erfolgreich · kein MCP-Protokolltest.";
    }
    catch(error){this.$("tool-result-status").textContent="Prüfung fehlgeschlagen: "+error.message;}
    finally{this.$("tool-run").disabled=false;}
  }
  paginate(direction) {
    this.state.offset = Math.max(0, this.state.offset + direction * this.state.limit); this.search();
    this.$("results-title").scrollIntoView({behavior: "smooth", block: "start"});
  }
  async openDetail(item, opener) {
    this.detailController?.abort(); const controller = new AbortController(); this.detailController = controller; const sequence = ++this.detailSequence;
    this.detailOpener = opener; const body = this.$("detail-body"); body.replaceChildren();
    const heading = make("h2", "", item.title || "Artikel"); heading.id = "detail-title"; body.append(heading, make("p", "muted", "Details werden geladen …"));
    if (!this.$("detail").open) this.$("detail").showModal();
    this.$("detail").scrollTop = 0; this.$("detail-close").focus();
    const path = "/api/article/" + encodeURIComponent(idOf(item));
    const values = await Promise.allSettled([this.request(path, controller.signal), this.request(path + "/references", controller.signal)]);
    if (controller.signal.aborted || sequence !== this.detailSequence || !this.$("detail").open) return;
    if (values[0].status === "rejected") { body.replaceChildren(heading, make("p", "inline-error", values[0].reason.message || "Dieser Eintrag konnte nicht geladen werden.")); return; }
    this.renderDetail(values[0].value, values[1].status === "fulfilled" ? values[1].value : null);
  }
  renderDetail(item, refs) {
    const body = this.$("detail-body"); body.replaceChildren();
    const heading = make("h2", "", item.title || "Eintrag ohne Quelltitel"); heading.id = "detail-title";
    const status = make("div", "detail-status"); status.append(statusBadge(item));
    const bookmark = make("button", "secondary bookmark"); bookmark.type = "button";
    const updateBookmark = () => { const has = this.bookmarks.has(idOf(item)); bookmark.textContent = has ? "★ Gemerkt" : "☆ Merken"; bookmark.setAttribute("aria-pressed", String(has)); }; updateBookmark();
    bookmark.addEventListener("click", () => {
      const id = idOf(item); this.bookmarks.has(id) ? this.bookmarks.delete(id) : this.bookmarks.add(id);
      try { localStorage.setItem("ct-archive-bookmarks-v1", JSON.stringify([...this.bookmarks])); }
      catch { bookmark.title = "Merkliste ist nur für diese Sitzung verfügbar."; }
      updateBookmark(); this.renderResults();
    });
    status.append(bookmark); body.append(status, heading, make("p", "detail-byline", metadataLine(item)));
    if (item.subtitle) body.append(make("p", "detail-subtitle", item.subtitle));
    const facts = make("dl", "facts");
    const fact = (label, value) => { facts.append(make("dt", "", label), make("dd", "", value || "nicht belegt")); };
    fact("Gedruckte Seite", text(refs?.pages_printed ?? item.pages_printed));
    fact("PDF-Seite", pageLabel(refs?.pdf_start ?? item.pdf_start, refs?.pdf_end ?? item.pdf_end));
    if (item.section) fact("Rubrik", item.section);
    const file = refs?.source_file ?? item.source_file;
    if (file) fact("Quelldatei", text(file).split(/[\\/]/).pop());
    body.append(facts);
    const links = make("div", "source-links");
    if (refs?.local_available) {
      const path = "/api/article/" + encodeURIComponent(idOf(item)) + "/file";
      const start = refs.pdf_start ?? item.pdf_start;
      const local = sourceLink("Lokale PDF öffnen", path + (Number.isInteger(start) && start > 0 ? "#page=" + start : ""), "primary source-link"); if (local) links.append(local);
    }
    for (const [label, url] of [["Artikel bei Heise", refs?.read_url || item.read_url], ["PDF bei Heise", refs?.pdf_url || item.pdf_url]]) { const a = sourceLink(label, url); if (a) links.append(a); }
    if (links.childElementCount) body.append(links);
    if (!refs) body.append(make("p", "inline-error", "Die Quellenreferenzen konnten nicht separat geladen werden."));
    const section = make("section", "fulltext-section"); section.append(make("h3", "", "Verfügbarer Text"));
    if (item.text) {
      section.append(make("p", "fulltext", item.text));
      if (item.text_truncated) section.append(make("p", "coverage", "Der angezeigte Text ist begrenzt. Den vollständigen Inhalt findest du in der Quelldatei."));
    } else section.append(make("p", "text-unavailable", item.snapshot ? "Dieser Katalog-Snapshot enthält keine Artikelvolltexte. Die Angaben und Quellenlinks sind offline durchsuchbar. Importierte Texte und lokale PDF-Dateien stehen im gestarteten Archivdienst zur Verfügung." : "Zu diesem Eintrag ist noch kein Artikelvolltext importiert. Die Angaben und Links stammen aus dem Katalog. Für die Volltextsuche eine verfügbare lokale PDF importieren."));
    body.append(section);
    if (Array.isArray(item.pages) && item.pages.length) {
      const details = make("details", "provenance"), summary = make("summary", "", "Seitenzuordnung · " + number.format(item.pages.length) + " PDF-Seiten"); details.append(summary);
      const ul = make("ul");
      for (const page of item.pages) ul.append(make("li", "", "PDF " + text(page.pdf_page) + " · Druckseite " + (text(page.printed_page) || "nicht zugeordnet") + " · " + number.format(page.char_count || 0) + " Zeichen"));
      details.append(ul); body.append(details);
    }
    const provenance = item.provenance && typeof item.provenance === "object" ? item.provenance : {};
    const sha = refs?.sha256 || provenance.source_sha256 || provenance.sha256;
    if (sha || provenance.source_url || provenance.fetched_at) {
      const details = make("details", "provenance"); details.append(make("summary", "", "Quellennachweis"));
      if (provenance.source_url) { const a = sourceLink("Katalogquelle", provenance.source_url); if (a) details.append(a); }
      if (provenance.fetched_at) details.append(make("p", "", "Erfasst: " + text(provenance.fetched_at)));
      if (sha) details.append(make("code", "hash", "SHA-256 " + text(sha)));
      body.append(details);
    }
  }
  exportPage() {
    const columns = [["Interne ID", i => idOf(i)], ["Titel", i => i.title], ["Jahr", i => i.year], ["Heft", i => i.issue], ["Autoren", i => (i.authors || []).join("; ")], ["Druckseiten", i => i.pages_printed], ["PDF-Seite von", i => i.pdf_start], ["PDF-Seite bis", i => i.pdf_end], ["Volltext verfügbar", i => i.has_fulltext ? "ja" : "nein"], ["Quelle", i => i.read_url]];
    const quote = value => { let s = text(value); if (/^[=+@\-\t\r]/.test(s)) s = "'" + s; return '"' + s.replace(/"/g, '""') + '"'; };
    const csv = [columns.map(c => quote(c[0])).join(";"), ...this.items.map(i => columns.map(c => quote(c[1](i))).join(";"))].join("\r\n");
    const url = URL.createObjectURL(new Blob(["\ufeff", csv], {type: "text/csv;charset=utf-8"}));
    const a = make("a"); a.href = url; a.download = "ct-archiv-treffer-seite-" + (Math.floor(this.state.offset / this.state.limit) + 1) + ".csv"; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
}
if (!customElements.get("ct-dashboard")) customElements.define("ct-dashboard", CtDashboard);
