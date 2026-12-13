"""Atomic inventory imports, evidence edges and full-text lookups."""
import argparse
import csv
import hashlib
import io
import json
import re
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse, parse_qs

FILES = ('sources.csv', 'directories.csv', 'gpts.csv', 'modules.json', 'benchmark.csv')
RAW = {'raw_bytes_local_g','complete_raw_file_bytes','raw_bytes_drive_readback',
       'raw_file_bytes','complete_raw_file'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pack(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False)


def connect(path, write=False):
    mode = 'rwc' if write else 'ro'
    db = sqlite3.connect(Path(path).resolve().as_uri()+'?mode='+mode, uri=True, timeout=10)
    db.execute('PRAGMA foreign_keys=ON')
    version = db.execute('PRAGMA user_version').fetchone()[0]
    if version != 1 and (version or not write or db.execute('SELECT count(*) FROM sqlite_master').fetchone()[0]):
        raise ValueError('Unexpected schema')
    if write and not version:
        db.executescript(Path(__file__).with_name('schema.sql').read_text(encoding='utf-8'))
    return db


def drive_id(url):
    u = urlparse(url)
    if u.hostname not in ('drive.google.com', 'docs.google.com'):
        return None
    val = parse_qs(u.query).get('id',[None])[0]
    match = re.search(r'/(?:d|folders)/([A-Za-z0-9_-]+)', u.path)
    return val or (match.group(1) if match else None)


def csv_rows(data, sep=','):
    reader = csv.DictReader(io.StringIO(data.decode('utf-8-sig'), newline=''), delimiter=sep, strict=True)
    if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
        raise ValueError('Missing or duplicate headers')
    for row in reader:
        if None in row or None in row.values():
            raise ValueError('Malformed row')
        yield row


def objects(data):
    for r in csv_rows(data['sources.csv']):
        if r['priority'] not in ('P0','P1','P2','P3'):
            raise ValueError('Invalid priority')
        yield 'source',r['source_id'],r['title'],r['priority'],r.get('domain'),r['url'],r
    for r in csv_rows(data['directories.csv']):
        yield 'directory',r['record_id'],r['name'],None,None,r['path'],r
    for r in csv_rows(data['gpts.csv'],';'):
        if r['Bereich'] not in ('ID02','ID03'):
            raise ValueError('Invalid domain')
        yield 'gpt',r['Bereich']+'/'+r['GPT-ID'],r['GPT-Name'],'P0',r['Bereich'],'',r
    catalog = json.loads(data['modules.json'])
    for kind in ('modules','cards'):
        for r in catalog[kind]:
            yield kind,r['id'],r['title'],None,r.get('group'),'',r
    for r in csv_rows(data['benchmark.csv']):
        yield 'benchmark',r['case_id'],r['case_title'],None,None,'',r


def stable_read(path):
    before = path.stat()
    data = path.read_bytes()
    after = path.stat()
    if (before.st_mtime_ns,before.st_size) != (after.st_mtime_ns,len(data)) or len(data)!=after.st_size:
        raise ValueError('Input changed during read')
    return data


def records(raw):
    for i, line in enumerate(raw.decode('utf-8-sig').split('\n'),1):
        if not line.strip():
            continue
        r = json.loads(line)
        if not isinstance(r,dict) or not (r.get('artifact_id') or r.get('filename')):
            raise ValueError(f'Unrecognized ledger row {i}')
        digest = str(r.get('content_sha256') or r.get('sha256') or r.get('content_hash_sha256') or '').lower()
        yield (i,r.get('artifact_id'),r.get('provider_file_id'),str(r.get('version','')),
               digest,r.get('sha256_scope') or r.get('hash_scope'),line,sha(line.encode()))


def relink(db):
    db.execute('DELETE FROM edges')
    db.execute('DELETE FROM facets')
    for kind,ident,payload in db.execute('SELECT kind,ident,payload FROM objects'):
        r = json.loads(payload)
        urls = [r.get('url','')] + [l['url'] for l in r.get('links',[])]
        def link(relation, target):
            db.execute('INSERT OR IGNORE INTO facets VALUES(?,?,?,?)',(kind,ident,relation,target))
        if kind=='directory':
            link('PATH_CANDIDATE',r['path'].replace(chr(92),'/'))
        if kind=='source' and r.get('path') and r.get('filename'):
            link('PATH_CANDIDATE',(r['path'].rstrip('/'+chr(92))+'/'+r['filename']).replace(chr(92),'/'))
        if kind in ('modules','cards','source','benchmark'):
            words = ' '.join(r.get(k,'') or '' for k in ('title','scope','reported_keyvalues','case_title','group'))
            for term in ('MCP','FEM','HBV','FTS5','RAG','RFEM','SQLite','Eurocode','IFC','Holzbau','Monitoring'):
                if re.search(r'(?<![a-zA-Z])'+term+r'(?![a-zA-Z])',words,re.I):
                    link('TOPIC',term)
        for url in urls:
            if url.startswith('https://'):
                link('URL',url)
            provider = drive_id(url)
            if provider:
                link('DRIVE_ID',provider)
                db.execute("INSERT OR IGNORE INTO edges SELECT ?,?,line,'DRIVE_ID' FROM ledger WHERE provider_id=?",
                           (kind,ident,provider))
        digest = r.get('hash_reported','').lower()
        if 'Dateibytes' in r.get('hash_scope','') and re.fullmatch('[a-f0-9]{64}',digest):
            for scope in RAW:
                db.execute("INSERT INTO edges SELECT ?,?,line,'BYTE_HASH_CANDIDATE' FROM ledger WHERE declared_hash=? AND scope=?",
                           (kind,ident,digest,scope))
    db.execute('DELETE FROM search_index')
    db.execute('INSERT INTO search_index SELECT kind,ident,title,payload FROM objects')


def ingest(db, folder, ledger):
    data = {n:stable_read(folder/n) for n in FILES}
    raw = stable_read(ledger)
    hashes = pack({**{n:sha(b) for n,b in data.items()},'ledger':sha(raw)})
    with db:
        db.execute('BEGIN IMMEDIATE')
        old = db.execute('SELECT input_hashes,ledger_size,ledger_sha FROM runs ORDER BY id DESC LIMIT 1').fetchone()
        if old and hashes==old[0]:
            return 'UNCHANGED'
        if old and sha(raw[:old[1]])!=old[2]:
            raise ValueError('Ledger changed before last checkpoint. Manual reconciliation required')
        rows = list(records(raw))
        if not rows:
            raise ValueError('Empty ledger')
        previous = db.execute('SELECT line,digest FROM ledger ORDER BY line').fetchall()
        if [(r[0],r[-1]) for r in rows[:len(previous)]]!=previous:
            raise ValueError('Ledger row changed')
        db.executemany('INSERT INTO ledger VALUES(?,?,?,?,?,?,?,?)',rows[len(previous):])
        run = db.execute('INSERT INTO runs(at_utc,input_hashes,ledger_size,ledger_sha) VALUES(?,?,?,?)',
                         (datetime.now(timezone.utc).isoformat(),hashes,len(raw),sha(raw))).lastrowid
        seen = set()
        for kind,key,title,priority,domain,uri,r in objects(data):
            if not key.strip() or not title.strip() or (kind,key) in seen:
                raise ValueError('Invalid or duplicate identity')
            seen.add((kind,key))
            payload = pack(r)
            digest = sha(payload.encode())
            if db.execute('SELECT digest FROM objects WHERE kind=? AND ident=?',(kind,key)).fetchone()==(digest,):
                continue
            db.execute('INSERT INTO history VALUES(?,?,?,?,?)',(kind,key,run,payload,digest))
            db.execute('''INSERT INTO objects VALUES(?,?,?,?,?,?,?,?,?)
                          ON CONFLICT(kind,ident) DO UPDATE SET title=excluded.title,
                          priority=excluded.priority,domain=excluded.domain,uri=excluded.uri,
                          payload=excluded.payload,digest=excluded.digest,run=excluded.run''',
                       (kind,key,title,priority,domain,uri,payload,digest,run))
        if not seen or set(db.execute('SELECT kind,ident FROM objects'))-seen:
            raise ValueError('Missing objects. No implicit deletions')
        relink(db)
        verify(db)
        return 'IMPORTED'


def comparison(db):
    result = []
    for key,payload in db.execute("SELECT ident,payload FROM objects WHERE kind='source' ORDER BY ident"):
        r = json.loads(payload)
        links = db.execute("""SELECT l.line,l.declared_hash,l.scope,e.reason FROM edges e
                              JOIN ledger l ON e.line=l.line WHERE e.kind='source' AND e.ident=?
                              ORDER BY l.line""",(key,)).fetchall()
        byid = [x for x in links if x[3]=='DRIVE_ID']
        comparable = {x[1] for x in byid if x[2] in RAW and re.fullmatch('[a-f0-9]{64}',x[1])}
        h = r.get('hash_reported','').lower()
        status = 'UNLINKED'
        if byid:
            status = 'ID_ONLY'
            if comparable and 'Dateibytes' in r.get('hash_scope','') and re.fullmatch('[0-9a-f]{64}',h):
                status = 'ID_HASH_SEEN' if h in comparable else 'CHECK_REVISION'
        elif links:
            status = 'HASH_ONLY'
        result.append(dict(source_id=key,match=status,versions=len(byid),
                           evidence_lines=sorted({x[0] for x in links}),title=r['title']))
    return result


def verify(db):
    if db.execute('PRAGMA integrity_check').fetchall()!=[('ok',)] or db.execute('PRAGMA foreign_key_check').fetchall():
        raise ValueError('Database integrity failed')
    for tbl,col in [('objects','payload'),('history','payload'),('ledger','raw')]:
        for raw,d in db.execute(f'SELECT {col},digest FROM {tbl}'):
            if sha(raw.encode())!=d:
                raise ValueError('Payload integrity failed')
    counts = dict(db.execute('SELECT kind,count(*) FROM objects GROUP BY kind'))
    if not counts or sum(counts.values())!=db.execute('SELECT count(*) FROM search_index').fetchone()[0]:
        raise ValueError('FTS cardinality mismatch')
    if db.execute('SELECT kind,ident,title,payload FROM objects EXCEPT SELECT * FROM search_index LIMIT 1').fetchone():
        raise ValueError('FTS content mismatch')
    return dict(counts=counts,ledger=db.execute('SELECT count(*) FROM ledger').fetchone()[0],
                runs=db.execute('SELECT count(*) FROM runs').fetchone()[0],
                edges=db.execute('SELECT count(*) FROM edges').fetchone()[0])


def search(db,term,domain=None):
    if not term.strip():
        raise ValueError('Empty search')
    phrase = '"'+term.replace('"','""')+'"'
    return db.execute('''SELECT f.kind,f.ident,f.title FROM search_index f
        JOIN objects o USING(kind,ident) WHERE search_index MATCH ? AND (? IS NULL OR o.domain=?)
        ORDER BY rank,f.ident LIMIT 50''',(phrase,domain,domain)).fetchall()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--db',type=Path,required=True)
    sub = p.add_subparsers(dest='command',required=True)
    init = sub.add_parser('ingest')
    init.add_argument('folder',type=Path)
    init.add_argument('ledger',type=Path)
    sub.add_parser('verify')
    sub.add_parser('compare')
    query = sub.add_parser('search')
    query.add_argument('term')
    query.add_argument('--domain')
    a = p.parse_args()
    with closing(connect(a.db,a.command=='ingest')) as db:
        if a.command=='ingest':
            print(ingest(db,a.folder,a.ledger))
        elif a.command=='search':
            print(pack(search(db,a.term,a.domain)))
        elif a.command=='compare':
            print(pack(comparison(db)))
        else:
            print(pack(verify(db)))


if __name__=='__main__':
    main()
