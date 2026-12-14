# NEXUS c’t Knowledge Orbit · Public review backup

Standalone HTML knowledge navigator: searchable article metadata, interactive
3D-orbit view, filters, source links and exports. The public edition deliberately
omits private source locations and account details. It is a review/backup
snapshot, not a hosted Site, live connector or authoritative knowledge registry.

## Snapshot scope

- 1,462 metadata records covering the supplied c’t 2026 issue index.
- 401 NEXUS-focused records: 81 previously curated plus 320 rule-selected.
- 13 editorial P0 entries; priority is a reading order, not reliability or release.
- 26 issue links. Twelve unmatched legacy candidates remain separate; two
  duplicate article identities retain their conflicting page references.
- No magazine full texts, scans, credentials or private original source files.
  Metadata, short prior paraphrases and source-content hashes remain traceable.

## Rebuild

Use Python 3.10 or later; no third-party packages or network access are required.
Keep this layout:

```text
build_public.py
knowledge-index.json.gz
src/index.template.html
src/styles.css
src/orbit.js
src/app.js
```

Run `python build_public.py`. Both the JSON and its lossless gzip version are
supported; gzip is used automatically if plain JSON is absent. It writes
`index.html` and prints its byte count and
SHA-256. Explicit paths can be supplied with `--data`, `--src` and `--output`.
The JSON must declare `PUBLIC_SAFE_REVIEW_COPY`; private provider references are
rejected. The build inlines CSS, JavaScript and JSON, requires each assembly marker
exactly once and escapes HTML-significant JSON characters. Opening `index.html`
does not require a web server. External links require connectivity and any
applicable publisher access rights.

## Technical checks and boundaries

The source build passed metadata identity, count, source-reference and graph-edge
consistency checks. All 81 curated identities matched the prior HTML and CSV in
six identifier/title/priority fields. Repeated data generation was byte-identical.
The standalone public rebuild is compared against the reviewed public HTML.

No new article-URL or shortlink-redirect verification is implied. Source-observed
links and schema candidates remain distinct. Topic relations and suggested
usecases are metadata-derived classifications, not evidence that an API, MCP
server, RAG database or multi-agent workflow is running. The two issue-26 P0
enrichments reflect partial PDF excerpts reviewed in the preceding work.

This publication does not certify browser layout, accessibility, live services or
structural engineering calculations. Direct AEC and several model/provider
queries have no match in this metadata projection; absence here is not absence
from the complete publisher archive. Any QA artifacts included alongside this
backup describe their own tested scope and revision.
