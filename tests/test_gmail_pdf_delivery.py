import base64
import io
import json
from contextlib import redirect_stdout
from datetime import datetime
from email import policy
from email.parser import BytesParser
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import gmail_pdf_delivery as delivery
from gmail_pdf_delivery import TZ, deliver


class FakeGmail:
    def __init__(self, now, lose_receipt=False):
        self.now = now
        self.lose_receipt = lose_receipt
        self.uploads = []

    def request(self, path, data=None):
        if path.endswith('/profile'):
            return {'emailAddress':'myself@example.com'}
        assert path == '/upload/gmail/v1/users/me/messages/send?uploadType=media'
        assert len(data) > 131072
        self.uploads.append(data)
        if self.lose_receipt:
            raise TimeoutError
        return {'id':'message1'}

    def sent_ids(self, marker, recipient):
        assert recipient == 'myself@example.com'
        return ['message1'] if self.uploads else []

    def raw(self, mid):
        assert mid == 'message1'
        return {'raw':base64.urlsafe_b64encode(self.uploads[0]).decode(), 'labelIds':['SENT'],
                'internalDate':int(self.now.timestamp()*1000)}


class PdfDelivery(unittest.TestCase):
    def run_delivery(self, lose=False):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'一篇文章.pdf'
            path.write_bytes(b'%PDF-1.7\n'+bytes(range(256))*1536)
            now=datetime(2026,11,30,17,tzinfo=TZ)
            gmail=FakeGmail(now,lose)
            args=(gmail,path,'一篇文章','https://example.com/article','batch-1',path.parent/'mail-delivery',now)
            if lose:
                with self.assertRaisesRegex(RuntimeError,'unconfirmed'):
                    deliver(*args)
                self.assertEqual(deliver(*args),{'status':'sent','id':'message1'})
            else:
                first=deliver(*args)
                self.assertEqual(first['status'],'sent')
                self.assertTrue(all(first['checks'].values()),first)
            self.assertEqual(deliver(*args),{'status':'already_sent','id':'message1'})
            self.assertEqual(len(gmail.uploads),1)

    def test_large_attachment_is_sent_once(self):
        self.run_delivery()

    def test_lost_receipt_recovers_without_resend(self):
        self.run_delivery(lose=True)


class BatchDelivery(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.now = datetime(2026, 12, 17, 10, tzinfo=TZ)
        self.gmail = FakeGmail(self.now)
        self.paths = []
        for i, name in enumerate(('第一篇', '第二篇', '第三篇')):
            path = self.root / str(i) / f'{name}（双语阅读版）.pdf'
            path.parent.mkdir()
            path.write_bytes(b'%PDF-1.7\n' + bytes([i]) * 50_000)
            self.paths.append(path)
        self.directory = self.root / 'mail-delivery'

    def send(self):
        return deliver(self.gmail, self.paths, '三篇文章', '', 'batch-3', self.directory, self.now)

    def test_one_message_separate_pdfs_and_stable_retry(self):
        result = self.send()
        self.assertEqual(result['status'], 'sent')
        self.assertTrue(all(result['checks'].values()), result)
        msg = BytesParser(policy=policy.default).parsebytes(self.gmail.uploads[0])
        self.assertIn('3 份 PDF', msg.get_body(('html',)).get_content())
        self.assertEqual([(p.get_filename(), p.get_content_type(), p.get_content_disposition(),
                           p.get_payload(decode=True)) for p in msg.iter_attachments()],
                         [(p.name, 'application/pdf', 'attachment', p.read_bytes()) for p in self.paths])
        self.paths.reverse()
        self.assertEqual(self.send()['status'], 'already_sent')
        self.assertEqual(len(self.gmail.uploads), 1)

    def test_recovery_requires_every_attachment(self):
        self.gmail.lose_receipt = True
        with self.assertRaisesRegex(RuntimeError, 'unconfirmed'):
            self.send()
        original = self.gmail.uploads[0]
        msg = BytesParser(policy=policy.SMTP).parsebytes(original)
        last = list(msg.iter_attachments())[-1]
        last.set_payload(base64.b64encode(b'%PDF-tampered').decode())
        self.gmail.uploads[0] = msg.as_bytes()
        self.assertEqual(self.send()['status'], 'maybe_sent')
        msg.get_payload().pop()
        self.gmail.uploads[0] = msg.as_bytes()
        self.assertEqual(self.send()['status'], 'maybe_sent')
        self.gmail.uploads[0] = original
        self.assertEqual(self.send(), {'status': 'sent', 'id': 'message1'})
        self.assertEqual(len(self.gmail.uploads), 1)

    def test_size_limits_block_entire_batch(self):
        for name, limit in [('ATTACHMENT_LIMIT', 120_000), ('MESSAGE_LIMIT', 180_000)]:
            with self.subTest(name=name), patch.object(delivery, name, limit):
                with self.assertRaisesRegex(ValueError, 'exceed'):
                    self.send()
        self.assertFalse(self.gmail.uploads)
        self.assertFalse(self.directory.exists())

    def test_invalid_or_duplicate_attachment_never_sends_subset(self):
        self.paths.append(self.paths[0])
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            self.send()
        self.paths.pop()
        self.paths[-1].write_bytes(b'invalid')
        with self.assertRaisesRegex(ValueError, 'Expected a PDF'):
            self.send()
        self.assertFalse(self.gmail.uploads)
        self.assertFalse(self.directory.exists())

    def test_cli_multiple_paths_share_one_ledger(self):
        with patch.dict(delivery.os.environ, DSH_SESSION_ID='offline'), \
             patch.object(delivery, 'Gmail', return_value=self.gmail), \
             patch.object(delivery.os, 'umask'), patch.object(delivery, 'datetime', wraps=datetime) as clock:
            clock.now.return_value = self.now
            for status in ['sent', 'already_sent']:
                argv = ['gmail_pdf_delivery.py', *map(str, self.paths), '--title', '三篇文章', '--task-id', 'batch-3']
                with patch.object(sys, 'argv', argv), redirect_stdout(io.StringIO()) as output:
                    delivery.main()
                self.assertEqual(json.loads(output.getvalue())['status'], status)
                self.paths.reverse()
        self.assertEqual(len(list(self.root.rglob('reliability-state.json'))), 1)
        self.assertEqual(len(self.gmail.uploads), 1)
