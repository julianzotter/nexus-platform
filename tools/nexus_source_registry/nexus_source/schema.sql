BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS runs(
 id INTEGER PRIMARY KEY, at_utc TEXT NOT NULL, input_hashes TEXT NOT NULL CHECK(json_valid(input_hashes)),
 ledger_size INTEGER NOT NULL CHECK(ledger_size>0), ledger_sha TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS objects(
 kind TEXT NOT NULL, ident TEXT NOT NULL, title TEXT NOT NULL, priority TEXT,
 domain TEXT, uri TEXT, payload TEXT NOT NULL CHECK(json_valid(payload)), digest TEXT NOT NULL,
 run INTEGER NOT NULL REFERENCES runs(id), PRIMARY KEY(kind,ident)
);
CREATE TABLE IF NOT EXISTS history(
 kind TEXT, ident TEXT, run INTEGER REFERENCES runs(id), payload TEXT NOT NULL, digest TEXT NOT NULL,
 PRIMARY KEY(kind,ident,run)
);
CREATE TABLE IF NOT EXISTS ledger(
 line INTEGER PRIMARY KEY, artifact TEXT, provider_id TEXT, revision TEXT,
 declared_hash TEXT, scope TEXT, raw TEXT NOT NULL CHECK(json_valid(raw)), digest TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS by_provider ON ledger(provider_id);
CREATE INDEX IF NOT EXISTS by_hash ON ledger(declared_hash);
CREATE TABLE IF NOT EXISTS facets(
 kind TEXT, ident TEXT, relation TEXT NOT NULL, target TEXT NOT NULL,
 PRIMARY KEY(kind,ident,relation,target), FOREIGN KEY(kind,ident) REFERENCES objects(kind,ident)
);
CREATE INDEX IF NOT EXISTS by_target ON facets(relation,target);
CREATE VIEW IF NOT EXISTS knowledge_links AS
 SELECT a.kind,a.ident,a.relation,a.target,b.kind AS other_kind,b.ident AS other_id
 FROM facets a JOIN facets b USING(relation,target)
 WHERE (a.kind,a.ident)<>(b.kind,b.ident);
CREATE TABLE IF NOT EXISTS edges(
 kind TEXT, ident TEXT, line INTEGER REFERENCES ledger(line), reason TEXT NOT NULL,
 PRIMARY KEY(kind,ident,line,reason), FOREIGN KEY(kind,ident) REFERENCES objects(kind,ident)
);
CREATE VIEW IF NOT EXISTS sources AS SELECT ident AS source_id,priority,title,domain,uri,
 json_extract(payload,'$.filename') filename,json_extract(payload,'$.path') path,
 json_extract(payload,'$.reported_keyvalues') keyvalues,json_extract(payload,'$.observed_level') observed_level
 FROM objects WHERE kind='source';
CREATE VIEW IF NOT EXISTS related AS
 SELECT DISTINCT a.ident AS source_id,b.ident AS related_id,l.provider_id
 FROM edges a JOIN ledger l ON a.line=l.line
 JOIN ledger m ON m.provider_id=l.provider_id JOIN edges b ON m.line=b.line
 WHERE a.kind='source' AND b.kind='source' AND a.ident<>b.ident AND l.provider_id<>''
 AND a.reason='DRIVE_ID' AND b.reason='DRIVE_ID';
CREATE VIRTUAL TABLE IF NOT EXISTS search_index USING fts5(kind UNINDEXED, ident, title, payload, tokenize='unicode61');
PRAGMA user_version=1;
COMMIT;
