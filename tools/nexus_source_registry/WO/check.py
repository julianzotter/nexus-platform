"""Replay read-only SQL and check a physical JSONL against the actual SQLite mirror."""
import argparse
import hashlib
import json
import re
import sqlite3
from pathlib import Path


def check(db,ledger):
    raw=ledger.read_bytes()
    h=hashlib.sha256(raw).hexdigest()
    con=sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True)
    con.row_factory=sqlite3.Row
    try:
        con.execute('PRAGMA query_only=ON')
        con.execute('BEGIN')
        sql=Path(__file__).with_name('SQLITE_RECONCILIATION_CHECKS.sql').read_text(encoding='utf-8-sig')
        parts=re.split(r'^-- (C\d+)\s*\n',sql,flags=re.M)
        out={k:[dict(r) for r in con.execute(q)] for k,q in zip(parts[1::2],parts[2::2])}
        if len(out)!=25:
            raise ValueError('Query set changed')
        original=[(i,line) for i,line in enumerate(raw.decode('utf-8-sig').split('\n'),1) if line.strip()]
        actual=[(r[0],r[1]) for r in con.execute('SELECT line,raw FROM ledger ORDER BY line')]
        if actual!=original or h!=out['C22'][0]['ledger_sha'] or len(raw)!=out['C22'][0]['ledger_size']:
            raise ValueError('Ledger bytes or lines changed')
        if out['C01']!=[{'integrity_check':'ok'}] or any(out['C%02d'%i] for i in [2,8,9,12,14,15,16,17,18,24]):
            raise ValueError('Integrity or identity check failed')
        if hashlib.sha256(ledger.read_bytes()).hexdigest()!=h:
            raise ValueError('Input changed during read')
        return dict(ledger_sha256=h,exact_rows=len(actual),queries=out)
    finally:
        con.close()


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('db',type=Path)
    p.add_argument('ledger',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    result=check(args.db,args.ledger)
    with args.output.open('x',encoding='utf-8') as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
    if json.loads(args.output.read_text(encoding='utf-8'))!=result:
        raise ValueError('Readback failed')
    print(result['exact_rows'],{k:len(v) for k,v in result['queries'].items()})
