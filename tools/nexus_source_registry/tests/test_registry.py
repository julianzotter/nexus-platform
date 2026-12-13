import base64
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from nexus_source import publish
from nexus_source.slice import solve
from nexus_source.ssot import connect, ingest, search, comparison, verify, sha
from nexus_source.maintenance import maintain, put_once


class RegistryTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home=Path(tmp.name)
        self.folder=self.home/'input'
        self.folder.mkdir()
        self.dest=self.home/'mount'
        self.dest.mkdir()
        (self.dest/'registry-target.txt').write_text('test')
        self.ledger=self.home/'ledger'
        self.ledger.write_text('{"artifact_id":"A","provider_file_id":"X","content_sha256":"'+
                               'a'*64+'","sha256_scope":"complete_raw_file_bytes"}\n')
        self.seed='source_id,title,priority,url,hash_reported,hash_scope\nQ1,FEM,P0,https://drive.google.com/open?id=X,'+'a'*64+',Dateibytes\n'
        for name,value in [('sources.csv',self.seed),('directories.csv','record_id,name,path\n'),
                           ('modules.json','{"modules":[],"cards":[]}'),
                           ('gpts.csv','Bereich;GPT-ID;GPT-Name\nID02;g-1;Test\nID03;g-1;Test\n'),
                           ('benchmark.csv','case_id,case_title\nN1,FEM\n')]:
            (self.folder/name).write_text(value,encoding='utf-8')
        self.db=connect(self.home/'ssot.sqlite',True)
        self.addCleanup(self.db.close)
        self.load()

    def load(self):
        return ingest(self.db,self.folder,self.ledger)

    def sync(self):
        return maintain(self.home,self.ledger,self.dest,'test')

    def test_repeat_and_search(self):
        self.assertEqual(self.load(),'UNCHANGED')
        self.assertEqual(verify(self.db)['runs'],1)
        self.assertEqual(comparison(self.db)[0]['match'],'ID_HASH_SEEN')
        self.assertEqual(len(search(self.db,'Test','ID03')),1)
        self.assertEqual(len(search(self.db,'FEM')),2)
        self.assertGreater(self.db.execute('SELECT count(*) FROM knowledge_links').fetchone()[0],0)

    def test_reference_units(self):
        prompt='einfach gelagerten Einfeldträger\nL = 4,0 m\nMittige Einzellast P = 10 kN\nEigengewicht vernachlässigt'
        self.assertEqual(float(solve(prompt)['Mmax_kNm']),10)
        with self.assertRaises(ValueError):
            solve(prompt.replace(' kN',' N'))

    def test_change_and_history(self):
        (self.folder/'sources.csv').write_text(self.seed.replace('FEM','IFC'),encoding='utf-8')
        self.load()
        self.assertEqual(len(search(self.db,'IFC')),1)
        self.assertEqual(len(search(self.db,'FEM')),1)
        self.assertEqual(self.db.execute("SELECT count(*) FROM history WHERE kind='source'").fetchone()[0],2)
        (self.folder/'sources.csv').write_text(self.seed,encoding='utf-8')
        self.assertEqual(self.load(),'IMPORTED')
        self.assertEqual(verify(self.db)['runs'],3)

    def test_rewrite_rejected(self):
        self.ledger.write_text('{"artifact_id":"Z"}\n')
        with self.assertRaises(ValueError):
            self.sync()
        self.assertEqual(verify(self.db)['ledger'],1)
        self.assertEqual(json.loads((self.home/'heartbeat.json').read_text())['status'],'ERROR')

    def test_rollback(self):
        with self.ledger.open('a') as f:
            f.write('{"artifact_id":"B"}\n')
        (self.folder/'sources.csv').write_text(self.seed+'Q1,B,P1,,,\n')
        with self.assertRaises(ValueError):
            self.load()
        self.assertEqual(verify(self.db)['ledger'],1)
        self.assertEqual(verify(self.db)['runs'],1)

    def test_append_and_retry(self):
        a=self.sync()
        self.assertEqual(a,self.sync() | {'at':a['at']})
        with self.ledger.open('a') as f:
            f.write('{"artifact_id":"B","provider_file_id":"X"}\n')
        with patch('nexus_source.maintenance.put_once',side_effect=OSError):
            with self.assertRaises(OSError):
                self.sync()
        b=self.sync()
        self.assertEqual(b['ledger'],2)
        self.assertNotEqual(a['sha256'],b['sha256'])
        self.assertEqual(comparison(self.db)[0]['versions'],2)
        self.assertEqual(len(list(self.dest.glob('*.sqlite'))),2)

    def test_offline(self):
        self.ledger.rename(self.home/'offline')
        with self.assertRaises(OSError):
            self.sync()
        self.assertEqual(verify(self.db)['runs'],1)

    def test_reseed_same_ledger(self):
        first=self.sync()
        self.db.close()
        (self.home/'ssot.sqlite').rename(self.home/'previous.sqlite')
        (self.folder/'sources.csv').write_text(self.seed.replace('FEM','IFC'),encoding='utf-8')
        self.db=connect(self.home/'ssot.sqlite',True)
        self.addCleanup(self.db.close)
        self.load()
        second=self.sync()
        self.assertNotEqual(first['sha256'],second['sha256'])
        self.assertEqual(first['runs'],second['runs'])

    def test_target_identity(self):
        with self.assertRaises(ValueError):
            maintain(self.home,self.ledger,self.dest,'wrong')
        with self.assertRaises(ValueError):
            put_once(self.dest/'registry-target.txt',b'other')

    def test_script_guard(self):
        for name in ['main','feature/x','nexus-registry-bad..ref']:
            with self.assertRaises(ValueError):
                publish.github('org/repo',name)
        with patch.object(publish,'gh') as call:
            files=publish.github('org/repo','nexus-registry-check')
            self.assertFalse(any('private/' in k or k.endswith('.sqlite') for k in files))
            call.assert_not_called()

    def test_draft_after_readback(self):
        payload=b'example'
        fake=[{'sha':'base','commit':{'tree':{'sha':'tree'}}},{'sha':'newtree'},
              {'sha':'new'}, {}, {'object':{'sha':'new'}},
              {'content':base64.b64encode(payload).decode()},{'html_url':'draft'}]
        with patch.object(publish,'code',return_value={'sample.py':payload}),patch.object(publish,'gh',side_effect=fake) as api:
            result=publish.github('org/repo','nexus-registry-test',True,True)
            self.assertEqual(result['draft'],'draft')
            self.assertTrue(api.call_args.args[1]['draft'])
        fake[-2]={'content':'eA=='}
        with patch.object(publish,'code',return_value={'sample.py':payload}),patch.object(publish,'gh',side_effect=fake) as api:
            with self.assertRaises(ValueError):
                publish.github('org/repo','nexus-registry-test',True,True)
            self.assertFalse(any(c.args[0].endswith('/pulls') for c in api.call_args_list))

    def test_private_upload(self):
        folder={'ownedByMe':True,'shared':False,'mimeType':'application/vnd.google-apps.folder'}
        with patch.object(publish,'drive_request',return_value=dict(folder,shared=True)):
            with self.assertRaises(ValueError):
                publish.drive('folder',self.ledger,True)
        with patch.object(publish,'drive_request',side_effect=[folder,{'files':[]},{'id':'id'},b'wrong']):
            with self.assertRaises(ValueError):
                publish.drive('folder',self.folder/'sources.csv',True)
        data=(self.folder/'sources.csv').read_bytes()
        with patch.object(publish,'drive_request',side_effect=[folder,{'files':[{'id':'id'}]},data]):
            self.assertEqual(publish.drive('folder',self.folder/'sources.csv',True)['sha256'],sha(data))
