from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/warroom/scripts/dsh_agent.py'
spec = importlib.util.spec_from_file_location('warroom_dsh', SCRIPT)
dsh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dsh)


class JointAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.export = self.root / 'export'
        self.export.mkdir()
        self.material = self.export / 'evidence.md'
        self.material.write_text('S1: Route A succeeded in 9 of 10 trials.\n')
        self.packet = self.export / 'packet.json'
        self.write_packet('evidence.md', self.material.read_bytes())
        self.args = argparse.Namespace(command='start', packet=self.packet,
                                       job=self.root/'review'/'job.json', provider='provider',
                                       model='model', effort='low')

    def write_packet(self, path, data):
        self.packet.write_text(json.dumps({'version': 'v1',
                                          'question': 'What can this evidence establish?',
                                          'files': [{'path': path, 'sha256': hashlib.sha256(data).hexdigest()}]}))

    def test_only_allowlisted_bytes_sent_and_original_unchanged(self):
        (self.export/'not-shared.txt').write_text('UNSHARED SECRET')
        before = self.material.read_bytes()
        text, digest = dsh.packet_text(self.packet)
        self.assertIn('S1: Route A', text)
        self.assertNotIn('UNSHARED SECRET', text)
        self.assertEqual(self.material.read_bytes(), before)
        self.assertEqual(len(digest), 64)

    def test_inline_background_without_dossier_or_files(self):
        packet = {'version': 'discussion-v1', 'question': 'Which route should we test?',
                  'background': 'S1: Current chat proposes route A; unverified.', 'files': []}
        self.packet.write_text(json.dumps(packet))
        text, digest = dsh.packet_text(self.packet)
        self.assertIn(packet['background'], text)
        self.assertNotIn('Dossier reference:', text)
        packet['background'] = 'S1: Current chat proposes route B; unverified.'
        self.packet.write_text(json.dumps(packet))
        self.assertNotEqual(digest, dsh.packet_text(self.packet)[1])
        packet.pop('background')
        self.packet.write_text(json.dumps(packet))
        self.assertIn(packet['question'], dsh.packet_text(self.packet)[0])

    def test_legacy_dossier_reference_is_optional_and_preserved(self):
        packet = json.loads(self.packet.read_text())
        packet['dossier_id'] = 'existing-dossier'
        self.packet.write_text(json.dumps(packet))
        text, _ = dsh.packet_text(self.packet)
        self.assertIn('Dossier reference: existing-dossier', text)
        self.assertIn('S1: Route A', text)

    def test_rejects_invalid_background_packet_metadata(self):
        valid = {'version': 'v1', 'question': 'Review route A', 'files': []}
        for packet in ([], {**valid, 'version': ''}, {**valid, 'question': None},
                       {**valid, 'files': None}, {**valid, 'background': []},
                       {**valid, 'dossier_id': ''}):
            with self.subTest(packet=packet):
                self.packet.write_text(json.dumps(packet))
                with self.assertRaises(dsh.AdapterError):
                    dsh.packet_text(self.packet)

    def test_rejects_hash_change_escape_and_symlink(self):
        self.material.write_text('changed')
        with self.assertRaises(dsh.AdapterError):
            dsh.packet_text(self.packet)
        outside = self.root/'outside.txt'
        outside.write_text('outside')
        self.write_packet('../outside.txt', outside.read_bytes())
        with self.assertRaises(dsh.AdapterError):
            dsh.packet_text(self.packet)
        (self.export/'link.txt').symlink_to(outside)
        self.write_packet('link.txt', outside.read_bytes())
        with self.assertRaises(dsh.AdapterError):
            dsh.packet_text(self.packet)

    def test_rejects_oversized_material_before_dispatch(self):
        data = b'x' * (dsh.MAX_PACKET + 1)
        self.material.write_bytes(data)
        self.write_packet('evidence.md', data)
        with self.assertRaises(dsh.AdapterError):
            dsh.packet_text(self.packet)

    def test_review_uses_shared_client_and_recovers_by_initial_request(self):
        calls = []

        def client(*args, prompt=''):
            calls.append((args, prompt))
            if args[0] == 'probe':
                return {'review_enabled': True, 'review_prompt_limit': dsh.MAX_PACKET}
            return {'task_id': 'task', 'status': 'completed', 'session_id': 'review'}

        dsh.execute(self.args, client)
        job = dsh.read_job(self.args.job)
        start, prompt = calls[-1]
        self.assertEqual(start, ('start', '--cwd', self.args.job.parent / 'workspace',
                                '--request', job['initialRequest'], '--review-model',
                                'provider', 'model', '--effort', 'low'))
        self.assertIn('S1: Route A', prompt)
        self.assertEqual(self.args.job.stat().st_mode & 0o777, 0o600)
        self.assertEqual(list((self.args.job.parent / 'workspace').iterdir()), [])
        with self.assertRaises(FileExistsError):
            dsh.execute(self.args, client)
        dsh.execute(argparse.Namespace(command='result', job=self.args.job), client)
        self.assertEqual(calls[-1][0], ('status', '--initial-request', job['initialRequest'],
                                       '--request', job['requestId']))
        follow = self.root / 'follow.txt'
        follow.write_text('What would invalidate this result?')
        dsh.execute(argparse.Namespace(command='follow-up', job=self.args.job, brief=follow), client)
        updated = dsh.read_job(self.args.job)
        self.assertEqual(updated['initialRequest'], job['initialRequest'])
        self.assertNotEqual(updated['requestId'], job['requestId'])
        self.assertEqual(calls[-1][0], ('send', '--task', 'task', '--request', updated['requestId']))

    def test_old_host_rejected_before_material_dispatch(self):
        calls = []

        def client(*args, **kwargs):
            calls.append(args)
            return {'connected': True}

        with self.assertRaisesRegex(dsh.AdapterError, 'does not support'):
            dsh.execute(self.args, client)
        self.assertEqual(calls, [('probe',)])
        self.assertFalse(self.args.job.exists())


if __name__ == '__main__':
    unittest.main()
