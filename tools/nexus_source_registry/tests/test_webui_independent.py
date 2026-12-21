"""Independent acceptance for the repaired existing-core WebUI adapter."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import closing

from nexus_source import ssot
from nexus_source.webui import build, resolve_identity

TARGET = 'fixture_a'


class IndependentIdentity(unittest.TestCase):
    def test_explicit_id_is_positive_control(self) -> None:
        result = resolve_identity([{'id': 'P3-A', 'provider_file_id': TARGET}], TARGET)
        self.assertEqual(result['state'], 'P3_EXACT_REFERENCE')
        self.assertIsNone(result['canonical_app_id'])

    def test_drive_url_is_positive_control(self) -> None:
        row = {'id': 'P3-A', 'canonical_uri': f'https://drive.google.com/file/d/{TARGET}/view'}
        self.assertEqual(resolve_identity([row], TARGET)['state'], 'P3_EXACT_REFERENCE')

    def test_untrusted_url_host_must_not_establish_identity(self) -> None:
        row = {'id': 'P3-A', 'canonical_uri': f'https://untrusted.invalid/file/d/{TARGET}/view'}
        self.assertEqual(resolve_identity([row], TARGET)['state'], 'UNRESOLVED')

    def test_canonical_gdrive_uri_is_supported(self) -> None:
        row = {'id': 'P3-A', 'canonical_uri': 'gdrive:' + TARGET}
        self.assertEqual(resolve_identity([row], TARGET)['state'], 'P3_EXACT_REFERENCE')

    def test_missing_app_id_cannot_be_verified(self) -> None:
        self.assertEqual(resolve_identity([{'provider_file_id': TARGET}], TARGET)['state'], 'CONFLICT')

    def test_contradictory_provider_fields_fail_closed(self) -> None:
        row = {'id': 'P3-A', 'provider_file_id': 'other', 'canonical_uri': 'gdrive:' + TARGET}
        self.assertEqual(resolve_identity([row], TARGET)['state'], 'CONFLICT')

    def test_internally_conflicting_uri_cannot_be_ignored(self) -> None:
        urls = [f'https://drive.google.com/file/d/{TARGET}/view?id=other',
                f'https://drive.google.com/open?id={TARGET}&id=other']
        for uri in urls:
            with self.subTest(uri=uri):
                row = {'id': 'P3-A', 'provider_file_id': TARGET, 'canonical_uri': uri}
                self.assertEqual(resolve_identity([row], TARGET)['state'], 'CONFLICT')


class IndependentIsolation(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'original.html'
        self.source.write_bytes(b'<!doctype html><title>Synthetic source fixture</title><script>NEVER_EXECUTE_ME</script>')
        self.p3 = self.root / 'p3.html'
        self.p3.write_bytes(b'const D=[{"id":"UNRELATED","provider_file_id":"other"}];')
        self.ledger = self.root / 'ledger.jsonl'
        self.ledger.write_bytes(b'{"artifact_id":"A","provider_file_id":"other"}\n{"artifact_id":"B","provider_file_id":"other2"}\n')
        self.manifest = self.root / 'manifest.json'
        def entry(path: Path) -> dict:
            raw = path.read_bytes()
            return {'path': path.name, 'sha256': hashlib.sha256(raw).hexdigest(), 'size_bytes': len(raw)}
        self.spec = {'schema_version': 1, 'scope': 'ISOLATED_WEBUI_SLICE', 'release': 'NO_RELEASE_GO',
                     'p3': entry(self.p3), 'ledger': entry(self.ledger), 'sources': [entry(self.source) | {
                         'provider': 'gdrive', 'provider_file_id': TARGET, 'title': 'BMWL fixture',
                         'source_url': f'https://drive.google.com/open?id={TARGET}', 'reported_keyvalues': 'DXF'}]}
        self.manifest.write_text(json.dumps(self.spec), encoding='utf-8')

    def test_core_preserves_entire_frozen_ledger_and_originals(self) -> None:
        before = {p.name: p.read_bytes() for p in (self.source, self.p3, self.ledger, self.manifest)}
        dest = self.root / 'first'
        evidence = build(self.manifest, dest)
        self.assertEqual(evidence['ledger_records'], 2)
        self.assertFalse(evidence['production_import'])
        self.assertEqual((dest / 'input/file-registry.jsonl').read_bytes(), self.ledger.read_bytes())
        self.assertEqual(before, {p.name: p.read_bytes() for p in (self.source, self.p3, self.ledger, self.manifest)})
        self.assertFalse(list(dest.rglob('*.html')))
        with closing(ssot.connect(dest / 'core.sqlite')) as db:
            self.assertEqual(ssot.verify(db)['counts'], {'source': 1})
            self.assertEqual(ssot.search(db, 'DXF')[0][1], 'gdrive:' + TARGET)
            self.assertEqual(ssot.comparison(db)[0]['match'], 'UNLINKED')

    def test_logical_rebuild_same_and_existing_target_immutable(self) -> None:
        first = self.root / 'first'
        second = self.root / 'second'
        a, b = build(self.manifest, first), build(self.manifest, second)
        self.assertEqual(a['logical_state_sha256'], b['logical_state_sha256'])
        self.assertEqual((first / 'projection.json').read_bytes(), (second / 'projection.json').read_bytes())
        before = {str(p.relative_to(first)): p.read_bytes() for p in first.rglob('*') if p.is_file()}
        with self.assertRaises(FileExistsError):
            build(self.manifest, first)
        self.assertEqual(before, {str(p.relative_to(first)): p.read_bytes() for p in first.rglob('*') if p.is_file()})

    def test_source_url_must_be_https_provider_location(self) -> None:
        self.spec['sources'][0]['source_url'] = 'gdrive:' + TARGET
        self.manifest.write_text(json.dumps(self.spec), encoding='utf-8')
        dest = self.root / 'invalid_uri'
        with self.assertRaises(ValueError):
            build(self.manifest, dest)
        self.assertFalse(dest.exists())

    def test_symlink_output_rejected(self) -> None:
        original = self.root / 'existing'
        original.mkdir()
        (original / 'marker').write_bytes(b'unchanged')
        link = self.root / 'symlink'
        link.symlink_to(original, target_is_directory=True)
        with self.assertRaises(FileExistsError):
            build(self.manifest, link)
        self.assertEqual([p.name for p in original.iterdir()], ['marker'])
        self.assertEqual((original / 'marker').read_bytes(), b'unchanged')


if __name__ == '__main__':
    unittest.main()
