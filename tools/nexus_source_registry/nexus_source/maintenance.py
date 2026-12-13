"""Pull append-only registry events, verify and send immutable SQLite snapshots to Drive Desktop."""
import argparse
import json
import os
import sqlite3
import tempfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from .ssot import connect, ingest, verify, pack, sha, stable_read


def atomic(path, content):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(content)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name,path)


def put_once(path, data):
    if path.exists():
        if sha(stable_read(path))!=sha(data):
            raise ValueError('Different existing bytes')
        return
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False,suffix='.part') as f:
        tmp=Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except Exception:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        if os.name=='nt':
            os.rename(tmp,path)
        else:
            os.link(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)
    if sha(stable_read(path))!=sha(data):
        raise ValueError('Local readback mismatch')


def snapshot(db, folder):
    row=db.execute('SELECT id,at_utc,input_hashes FROM runs ORDER BY id DESC LIMIT 1').fetchone()
    fingerprint=sha(pack(row).encode())
    location=folder/f'registry-{row[0]:06d}-{fingerprint}.sqlite'
    if not location.exists():
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            path=Path(temp)/'snapshot.sqlite'
            with closing(sqlite3.connect(path)) as copy:
                db.backup(copy)
            with closing(connect(path)) as copy:
                verify(copy)
                if copy.execute('SELECT id,at_utc,input_hashes FROM runs ORDER BY id DESC LIMIT 1').fetchone()!=row:
                    raise ValueError('Concurrent update during snapshot')
            data=stable_read(path)
            put_once(location.with_suffix('.sha256'),sha(data).encode())
            put_once(location,data)
    if sha(stable_read(location))!=location.with_suffix('.sha256').read_text(encoding='ascii'):
        raise ValueError('Snapshot hash mismatch')
    return location


def maintain(home, ledger, dest, marker):
    report={'at':datetime.now(timezone.utc).isoformat(),'status':'ERROR'}
    try:
        if not ledger.is_file() or not dest.is_dir() or not marker:
            raise OSError('Drive unavailable')
        if (dest/'registry-target.txt').read_text(encoding='ascii').strip()!=marker:
            raise ValueError('Unexpected destination')
        folder=home/'snapshots'
        folder.mkdir(exist_ok=True)
        if not (home/'ssot.sqlite').is_file():
            raise ValueError('Missing seed database')
        with closing(connect(home/'ssot.sqlite',True)) as db:
            if not db.execute('SELECT 1 FROM runs LIMIT 1').fetchone():
                raise ValueError('Seed database manually before scheduling')
            verify(db)
            report['pull']=ingest(db,home/'input',ledger)
            report.update(verify(db))
            path=snapshot(db,folder)
            data=stable_read(path)
            digest=sha(data)
            # Retry a missing transfer even when the previous database import succeeded.
            name=f'nexus-{digest}.sqlite'
            put_once(dest/name,data)
            report.update(status='MOUNT_VERIFIED',sha256=digest,file=name,
                          cloud='PENDING_INDEPENDENT_READBACK')
        return report
    except Exception as exc:
        report['error']=type(exc).__name__
        raise
    finally:
        atomic(home/'heartbeat.json',pack(report).encode())


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('config',type=Path)
    args=parser.parse_args()
    conf=json.loads(args.config.read_text(encoding='utf-8-sig'))
    home=args.config.resolve().parent
    with open(home/'sync.lock','a+b') as lock:
        if os.name=='nt':
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        print(pack(maintain(home,Path(conf['ledger']),Path(conf['dest']),conf['marker'])))


if __name__=='__main__':
    main()
