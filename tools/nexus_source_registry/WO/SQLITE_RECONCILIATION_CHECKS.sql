-- NEXUS SQLite v1. Read-only diagnostics. Run each statement in order.
PRAGMA query_only=ON;
-- C01
PRAGMA integrity_check;
-- C02
PRAGMA foreign_key_check;
-- C03
SELECT name,type,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%' ORDER BY name;
-- C04
SELECT kind,COUNT(*) AS total FROM objects GROUP BY kind ORDER BY kind;
-- C05
SELECT priority,COUNT(*) AS total FROM sources GROUP BY priority ORDER BY priority;
-- C06
SELECT COUNT(*) AS events,COUNT(DISTINCT NULLIF(artifact,'')) AS artifacts,
       COUNT(DISTINCT NULLIF(provider_id,'')) AS providers FROM ledger;
-- C07
SELECT line,artifact,provider_id,json_extract(raw,'$.filename') AS legacy_name FROM ledger
WHERE COALESCE(TRIM(artifact),'')='' OR COALESCE(TRIM(provider_id),'')='' ORDER BY line;
-- C08
SELECT provider_id,COUNT(DISTINCT artifact) AS identifiers FROM ledger
WHERE provider_id<>'' GROUP BY provider_id HAVING COUNT(DISTINCT artifact)>1;
-- C09
SELECT artifact,COUNT(DISTINCT provider_id) AS providers FROM ledger
WHERE artifact<>'' GROUP BY artifact HAVING COUNT(DISTINCT provider_id)>1;
-- C10
SELECT provider_id,COUNT(*) AS events,COUNT(DISTINCT revision) AS revisions FROM ledger
WHERE provider_id<>'' GROUP BY provider_id HAVING COUNT(*)>1 ORDER BY events DESC,provider_id;
-- C11
SELECT declared_hash,COUNT(DISTINCT provider_id) AS candidates FROM ledger
WHERE length(declared_hash)=64 AND declared_hash NOT GLOB '*[^0-9a-f]*'
AND scope IN ('raw_bytes_local_g','complete_raw_file_bytes','raw_bytes_drive_readback','raw_file_bytes','complete_raw_file')
GROUP BY declared_hash HAVING COUNT(DISTINCT provider_id)>1 ORDER BY declared_hash;
-- C12
SELECT kind,ident,COUNT(*) AS n FROM objects GROUP BY kind,ident HAVING COUNT(*)>1;
-- C13
SELECT s.source_id,s.priority,s.filename FROM sources s LEFT JOIN edges e
ON e.kind='source' AND e.ident=s.source_id WHERE e.line IS NULL ORDER BY s.priority,s.source_id;
-- C14
SELECT e.kind,e.ident,e.line FROM edges e LEFT JOIN objects o USING(kind,ident)
LEFT JOIN ledger l ON l.line=e.line WHERE o.ident IS NULL OR l.line IS NULL;
-- C15
SELECT kind,ident FROM objects EXCEPT SELECT kind,ident FROM search_index;
-- C16
SELECT kind,ident FROM search_index EXCEPT SELECT kind,ident FROM objects;
-- C17
SELECT kind,ident,COUNT(*) AS hits FROM search_index GROUP BY kind,ident HAVING COUNT(*)<>1;
-- C18
SELECT f.kind,f.ident FROM search_index f JOIN objects o USING(kind,ident)
WHERE f.title<>o.title OR f.payload<>o.payload;
-- C19
SELECT relation,COUNT(*) AS directed_edges FROM knowledge_links GROUP BY relation ORDER BY relation;
-- C20
SELECT source_id,COUNT(*) AS versions FROM sources JOIN edges ON ident=source_id
WHERE kind='source' AND reason='DRIVE_ID' GROUP BY source_id ORDER BY source_id;
-- C21
SELECT kind,ident,title FROM search_index WHERE search_index MATCH '"FEM"' ORDER BY kind,ident;
-- C22
SELECT id,at_utc,ledger_sha,ledger_size,input_hashes FROM runs ORDER BY id DESC LIMIT 1;
-- C23
SELECT o.ident AS source_id, json_extract(o.payload,'$.hash_reported') AS reported,
       group_concat(DISTINCT l.declared_hash) AS ledger_candidates
FROM objects o JOIN edges e USING(kind,ident) JOIN ledger l ON e.line=l.line
WHERE o.kind='source' AND e.reason='DRIVE_ID'
AND l.scope IN ('raw_bytes_local_g','complete_raw_file_bytes','raw_bytes_drive_readback','raw_file_bytes','complete_raw_file')
AND length(l.declared_hash)=64 AND l.declared_hash NOT GLOB '*[^0-9a-f]*'
AND json_extract(o.payload,'$.hash_scope') LIKE '%Dateibytes%'
AND length(json_extract(o.payload,'$.hash_reported'))=64
GROUP BY o.ident HAVING MAX(l.declared_hash=lower(json_extract(o.payload,'$.hash_reported')))=0;
-- C24
SELECT kind,ident FROM facets f WHERE NOT EXISTS
(SELECT 1 FROM objects o WHERE o.kind=f.kind AND o.ident=f.ident);
-- C25
SELECT s.source_id,s.filename FROM sources s WHERE s.priority='P0' AND
(trim(s.source_id)='' OR (COALESCE(trim(s.uri),'')='' AND COALESCE(trim(s.path),'')=''));
