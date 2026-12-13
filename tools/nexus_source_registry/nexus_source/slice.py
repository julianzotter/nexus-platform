"""Read-only evidence test. Only the new run directory receives results."""
import argparse
import csv
import re
import sqlite3
from collections import Counter
from contextlib import closing
from decimal import Decimal
from pathlib import Path
from .ssot import comparison, connect, drive_id, pack, records, sha, stable_read, verify


def chunks(data):
    starts=list(re.finditer(rb'(?m)^TEST (N[0-9]{2}):',data))
    if [m[1].decode() for m in starts]!=[f'N{i:02}' for i in range(1,17)]:
        raise ValueError('Missing or ambiguous reference cases')
    for idx,match in enumerate(starts):
        end=starts[idx+1].start() if idx+1<len(starts) else len(data)
        part=data[match.start():end]
        yield dict(case=match[1].decode(),start=match.start(),end_exclusive=end,
                   sha256=sha(part),source='Q029',relation='DERIVED_FROM',text=part.decode('utf-8'))


def solve(prompt):
    if not all(word in prompt for word in ('einfach gelagerten Einfeldträger','Mittige Einzellast','Eigengewicht vernachlässigt')):
        raise ValueError('Unsupported system')
    def read(pattern):
        values=re.findall(pattern,prompt)
        if len(values)!=1:
            raise ValueError('Ambiguous units')
        return Decimal(values[0].replace(',','.'))
    span=read(r'(?m)^L = (\d+(?:[,.]\d+)?) m\s*$')
    load=read(r'(?m)^Mittige Einzellast P = (\d+(?:[,.]\d+)?) kN\s*$')
    if (span,load)!=(4,10):
        raise ValueError('Reference problem changed')
    right=load*(span/2)/span
    left=load-right
    moment=left*span/2
    if (left,right,moment)!=(5,5,10) or (left+right)!=load or right*span!=load*span/2:
        raise ArithmeticError('Equilibrium or golden reference failed')
    return {'RA_kN':str(left),'RB_kN':str(right),'Mmax_kNm':str(moment)}


def run(dbpath, ledger, manual, file_id, expected, dest):
    raw=stable_read(ledger)
    data=stable_read(manual)
    if sha(data)!=expected:
        raise ValueError('Manual hash mismatch')
    with closing(connect(dbpath)) as db:
        db.execute('BEGIN')
        counts=verify(db)
        if db.execute('SELECT ledger_sha FROM runs ORDER BY id DESC LIMIT 1').fetchone()!=(sha(raw),):
            raise ValueError('Source checkpoint mismatch')
        if list(records(raw))!=db.execute('SELECT * FROM ledger ORDER BY line').fetchall():
            raise ValueError('Ledger field mismatch')
        uri=db.execute("SELECT uri FROM sources WHERE source_id='Q029'").fetchone()[0]
        if not file_id or drive_id(uri)!=file_id:
            raise ValueError('Manual ID mismatch')
        links=comparison(db)
        cases=list(chunks(data))
        registered=[x[0] for x in db.execute("SELECT ident FROM objects WHERE kind='benchmark' ORDER BY ident")]
        if registered!=[x['case'] for x in cases]:
            raise ValueError('Benchmark case mismatch')
        with closing(sqlite3.connect(':memory:')) as memory:
            memory.execute('CREATE VIRTUAL TABLE cases USING fts5(id,detail)')
            memory.executemany('INSERT INTO cases VALUES(?,?)',[(x['case'],x['text']) for x in cases])
            retrieved=memory.execute("SELECT detail FROM cases WHERE id='N04' AND cases MATCH 'Einfeldträger'").fetchone()
            if not retrieved:
                raise ValueError('No N04 evidence')
            result=solve(retrieved[0].split('Referenzergebnis:')[0])
        summary={'input_ledger':sha(raw),'input_manual':expected,'counts':counts,
                 'match_counts':dict(Counter(x['match'] for x in links)),
                 'ledger_fields':'PASS','case':'N04','python':result,
                 'case_hash':cases[3]['sha256'],'model_runs':0,'release':'NO_RELEASE_GO'}
    dest.mkdir(parents=True,exist_ok=False)
    report=dest/'reconciliation.csv'
    with report.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(links[0]),delimiter=';')
        writer.writeheader()
        writer.writerows(links)
    for name,payload in [('chunks.jsonl',''.join(pack(c)+'\n' for c in cases)),('evidence.json',pack(summary))]:
        target=dest/name
        target.write_bytes(payload.encode())
        if sha(stable_read(target))!=sha(payload.encode()):
            raise ValueError('Readback failed')
    if sha(stable_read(ledger))!=sha(raw) or sha(stable_read(manual))!=expected:
        raise ValueError('Input changed during test')
    return summary


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('db','ledger','manual','file_id','sha256','out'):
        p.add_argument(name,type=str if name in ('file_id','sha256') else Path)
    a=p.parse_args()
    print(pack(run(a.db,a.ledger,a.manual,a.file_id,a.sha256,a.out)))
