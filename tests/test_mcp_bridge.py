import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'mcp_bridge'))
from nexus_mcp_server import BridgeError, NexusBridge


class BridgeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.work = root / 'SSOT' / 'WORK'; (self.work / 'REPORTS').mkdir(parents=True)
        (self.work / 'order.md').write_text('# WO-1', encoding='utf-8')
        (self.work / '.env').write_text('X=1')
        (root / 'SSOT' / 'outside.txt').write_text('no')
        for name in ('_AGBS.md', 'Folder.md'):
            (self.work / name).write_text('fixture policy')
        for name in ('00_NEXUS_MANIFEST__CURRENT__2026-09-28.md', '00_NEXUS_BASELINE_INSTRUCTIONS__CURRENT__2026-09-28.md'):
            (root / 'SSOT' / name).write_text('fixture policy')
        self.repo = root / 'repo'; self.repo.mkdir()
        g = lambda *a: subprocess.run(['git', '-C', str(self.repo), *a], check=True, capture_output=True)
        g('init', '-q'); (self.repo / 'AGENTS.md').write_text('rules')
        g('add', '.'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'init')

    def tearDown(self):
        self.tmp.cleanup()

    def test_read_and_provenance(self):
        b = NexusBridge(self.work, self.repo)
        r = b.read_work_file('order.md')
        self.assertEqual(r['text'], '# WO-1'); self.assertEqual(len(r['sha256']), 64)
        self.assertEqual(b.read_repo_file('AGENTS.md')['text'], 'rules')
        self.assertTrue(any(e['path'] == 'order.md' for e in b.list_work()))

    def test_path_guards(self):
        b = NexusBridge(self.work, self.repo)
        for bad in ('../outside.txt', '/etc/passwd', '.env', ''):
            with self.assertRaises(BridgeError):
                b.read_work_file(bad)
        with self.assertRaises(BridgeError):
            b.read_repo_file('AGENTS.md', ref='--output=/tmp/x')

    def test_write_gate_and_no_overwrite(self):
        with self.assertRaises(BridgeError):
            NexusBridge(self.work, self.repo).submit_result('WO-1', 'r.md', 'x', 'ID-02')
        b = NexusBridge(self.work, self.repo, write_enabled=True)
        meta = b.submit_result('WO-1', 'r.md', 'ergebnis', 'ID-02', artifact_id='0123')
        self.assertEqual((meta['status'], meta['approval']), ('REVIEW', 'PENDING'))
        out = self.work / 'REPORTS' / meta['file']
        self.assertEqual(out.read_text(encoding='utf-8'), 'ergebnis')
        self.assertEqual(json.loads(out.with_name(out.name + '.meta.json').read_text())['sha256'], meta['sha256'])
        with self.assertRaises(BridgeError):
            b.submit_result('WO-1', '../x.md', 'x', 'ID-02')


    def test_git_does_not_inherit_stdin(self):
        # Under the stdio transport stdin carries JSON-RPC; git must never read it (ND-20261216-1834 fault B).
        b = NexusBridge(self.work, self.repo)
        real_run = subprocess.run
        with mock.patch('nexus_mcp_server.subprocess.run', side_effect=real_run) as run:
            self.assertEqual(len(b.status()['repo_head']), 40)
        self.assertIs(run.call_args.kwargs.get('stdin'), subprocess.DEVNULL)

    @unittest.skipUnless(importlib.util.find_spec('mcp'), 'mcp SDK not installed')
    def test_stdio_handshake_and_bridge_status(self):
        # End-to-end over stdio, as an MCP client starts it (fault A: mcp 1.x and 2.x; fault B: no hang).
        server = Path(__file__).resolve().parents[1] / 'mcp_bridge' / 'nexus_mcp_server.py'
        env = dict(os.environ, NEXUS_WORK_ROOT=str(self.work), NEXUS_REPO_ROOT=str(self.repo), NEXUS_MCP_WRITE='0')
        msgs = [
            {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {
                'protocolVersion': '2025-06-18', 'capabilities': {},
                'clientInfo': {'name': 'nexus-test', 'version': '0'}}},
            {'jsonrpc': '2.0', 'method': 'notifications/initialized'},
            {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'},
            {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call', 'params': {'name': 'bridge_status', 'arguments': {}}},
        ]
        proc = subprocess.Popen([sys.executable, str(server)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, env=env, cwd=str(server.parent))
        replies = {}
        try:
            for m in msgs:
                proc.stdin.write(json.dumps(m) + '\n'); proc.stdin.flush()
                if 'id' not in m:
                    continue
                while m['id'] not in replies:  # skip server notifications/log lines
                    line = proc.stdout.readline()
                    self.assertTrue(line, proc.stderr.read() if proc.poll() is not None else 'EOF')
                    msg = json.loads(line)
                    if 'id' in msg:
                        replies[msg['id']] = msg
        finally:
            proc.stdin.close()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
        names = {t['name'] for t in replies[2]['result']['tools']}
        self.assertTrue({'bridge_status', 'read_repo_file', 'get_governance', 'submit_result'} <= names)
        result = replies[3]['result']
        self.assertFalse(result.get('isError'), result)
        text = json.dumps(result)
        self.assertIn('repo_head', text)
        self.assertIn('"write_enabled\\": false', text)


if __name__ == '__main__':
    unittest.main()
