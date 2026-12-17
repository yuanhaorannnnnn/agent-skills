#!/usr/bin/env python3
"""Deliver verified PDFs as separate attachments in one DSH Gmail message."""
import argparse
import base64
from datetime import datetime, timedelta, timezone
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from email.utils import format_datetime
import hashlib
from html import escape
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

from automation_state import atomic, body_hash, transition

GMAIL = 'https://gmail.googleapis.com'
TZ = ZoneInfo('Asia/Shanghai')
ATTACHMENT_LIMIT = 25_000_000
MESSAGE_LIMIT = 35_000_000


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def build_message(recipient, subject, body, attachments, now):
    msg = EmailMessage(policy=policy.SMTP)
    for k, v in [('From', recipient), ('To', recipient), ('Subject', subject), ('Date', format_datetime(now))]:
        msg[k] = v
    msg.set_content(body, subtype='html', cte='base64')
    for filename, pdf in attachments:
        msg.add_attachment(pdf, maintype='application', subtype='pdf', filename=filename)
    return msg.as_bytes()


def verify_raw(raw, issue):
    encoded = raw['raw']
    msg = BytesParser(policy=policy.default).parsebytes(base64.urlsafe_b64decode(encoded + '=' * (-len(encoded) % 4)))
    body = msg.get_body(('html',))
    parts = list(msg.iter_attachments())
    attachments = [{'filename': p.get_filename(), 'sha256': digest(p.get_payload(decode=True))}
                   for p in parts if p.get_content_type() == 'application/pdf' and p.get_content_disposition() == 'attachment']
    expected = [{'filename': x['filename'], 'sha256': x['sha256']} for x in issue['manifest']['attachments']]
    date = datetime.fromtimestamp(int(raw['internalDate']) / 1000, TZ).date().isoformat()
    def mailbox(header):
        addresses = getattr(msg[header], 'addresses', ())
        return addresses[0].addr_spec.casefold() if len(addresses) == 1 else ''
    exact = ('SENT' in raw.get('labelIds', []) and mailbox('To') == issue['recipient'].casefold()
             and mailbox('From') == mailbox('To') and not (msg['Cc'] or msg['Bcc'])
             and str(msg['Subject']) == issue['subject'] and date == issue['date'])
    return {'headers_match': exact, 'body_match': bool(body and body_hash(body.get_content()) == issue['body_sha256']),
            'attachment_match': len(parts) == len(expected) and attachments == expected}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Gmail:
    opener = build_opener(NoRedirect())

    def __init__(self):
        cache = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'gwscli/token.json'
        def cached():
            return json.loads(cache.read_text())['token']
        token = cached()
        if datetime.fromisoformat(token['expiry']) <= datetime.now(timezone.utc) + timedelta(minutes=2):
            subprocess.run([Path.home()/'.local/bin/gwscli', 'auth', 'refresh'], stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=25)
            token = cached()
        self._token = token['access_token']

    def request(self, path, data=None):
        headers = {'Authorization': 'Bearer ' + self._token}
        if data is not None:
            headers['Content-Type'] = 'message/rfc822'
        with self.opener.open(Request(GMAIL + path, data=data, headers=headers), timeout=35 if data else 12) as r:
            return json.load(r)

    def sent_ids(self, marker, recipient):
        query = urlencode({'q': f'in:sent to:{recipient} subject:{marker}', 'maxResults': 5})
        result = self.request('/gmail/v1/users/me/messages?' + query)
        if result.get('nextPageToken'):
            raise RuntimeError('Too many Sent matches; stop for manual review')
        return [m['id'] for m in result.get('messages', [])]

    def raw(self, message_id):
        if not re.fullmatch(r'[A-Za-z0-9_-]+', message_id):
            raise RuntimeError('Invalid Gmail message ID')
        return self.request(f'/gmail/v1/users/me/messages/{message_id}?format=raw')


def load_pdfs(paths):
    attachments = []
    records = []
    names = set()
    remaining = ATTACHMENT_LIMIT
    for path in paths:
        if path.name.casefold() in names:
            raise ValueError('Duplicate PDF filename: ' + path.name)
        names.add(path.name.casefold())
        with path.open('rb') as stream:
            pdf = stream.read(remaining + 1)
        if len(pdf) > remaining:
            raise ValueError('PDF attachments exceed 25 MB in total')
        if not pdf.startswith(b'%PDF-'):
            raise ValueError('Expected a PDF: ' + path.name)
        remaining -= len(pdf)
        attachments.append((path.name, pdf))
        records.append({'filename': path.name, 'bytes': len(pdf), 'sha256': digest(pdf)})
    if not records:
        raise ValueError('Expected at least one PDF')
    return attachments, {'attachments': records}


def deliver(gmail, pdf_path, title, source, task_id, directory, now):
    paths = [pdf_path] if isinstance(pdf_path, Path) else pdf_path
    attachments, manifest = load_pdfs(paths)
    if source:
        if len(attachments) > 1:
            raise ValueError('Omit --source for multiple PDFs')
        parsed = urlsplit(source)
        if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError('Expected a public HTTPS source URL, or omit --source')
    recipient = gmail.request('/gmail/v1/users/me/profile')['emailAddress']
    if not re.fullmatch(r'[^@<>\s]+@[^@<>\s]+', recipient):
        raise ValueError('Gmail did not return a valid account address')
    # Preserve single-PDF ledger keys. Reordering a batch must not trigger a resend.
    hashes = sorted(item['sha256'] for item in manifest['attachments'])
    version = hashes[0] if len(hashes) == 1 else digest(''.join(hashes).encode())
    key = f'bilingual:{task_id}:{version}:{recipient.casefold()}'
    marker = 'DSH' + digest(key.encode())[:15]
    subject = f'{title}（双语阅读版） · {marker}'
    count = '' if len(attachments) == 1 else f'{len(attachments)} 份 '
    body = f'<p>《{escape(title)}》｜打开下方 {count}PDF 附件阅读。</p>'
    if source:
        body += f'<p><a href="{escape(source, quote=True)}">查看原文</a></p>'
    body += '\n'
    date = now.date().isoformat()
    payload = build_message(recipient, subject, body, attachments, now)
    if len(payload) > MESSAGE_LIMIT:
        raise ValueError('Encoded message exceeds Gmail upload size limit')
    state = directory/'reliability-state.json'
    previous = json.loads(state.read_text())['issues'].get(key) if state.is_file() else None
    if previous and previous['status'] == 'sent':
        return {'status': 'already_sent', 'id': previous['message_id']}
    prior_ids = gmail.sent_ids(marker, recipient)
    if previous and previous['status'] in ('posting', 'maybe_sent'):
        evidence = []
        for mid in prior_ids:
            if all(verify_raw(gmail.raw(mid), previous).values()):
                evidence.append({'message_id': mid, 'body': Path(previous['artifact']).read_text(),
                                 **{k: previous[k] for k in ('recipient', 'subject', 'date')}})
        recovered = transition(directory, 'recover', {'key': key, 'sent': evidence})
        return {'status': recovered['status'], 'id': recovered.get('message_id')}
    if prior_ids:
        raise RuntimeError('Existing Sent match; no mail sent by this run')
    info = transition(directory, 'prepare', {'key':key, 'subject':subject, 'recipient':recipient,
                      'body':body, 'date':date, 'manifest':manifest})
    if info['status'] != 'prepared' or info['date'] != date or info['subject'] != subject or info['recipient'] != recipient or info['body_sha256'] != body_hash(body) or info['manifest'] != manifest:
        raise RuntimeError('Prepared issue differs; stop for manual review')
    transition(directory, 'posting', {'key': key})
    try:
        result = gmail.request('/upload/gmail/v1/users/me/messages/send?uploadType=media', payload)
        mid = result['id']
        if not re.fullmatch(r'[A-Za-z0-9_-]+', mid):
            raise RuntimeError('Invalid send receipt')
        transition(directory, 'receipt', {'key':key, 'message_id':mid})
    except Exception:
        transition(directory, 'recover', {'key': key})
        raise RuntimeError('Send result unconfirmed. Check Sent and ledger; do not resend.') from None
    checks = {}
    try:
        checks.update(verify_raw(gmail.raw(mid), info))
    except Exception:
        checks['mime_readback'] = False
    try:
        checks['found_in_sent_search'] = mid in gmail.sent_ids(marker, recipient)
    except Exception:
        checks['found_in_sent_search'] = False
    atomic(directory/f'verification-{marker}.json', {'message_id':mid, **checks})
    return {'status':'sent', 'id':mid, 'checks':checks}


def main():
    if not os.environ.get('DSH_SESSION_ID'):
        raise RuntimeError('DSH session required; Codex must use its Gmail plugin')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('pdf', type=Path, nargs='+', help='One or more verified PDFs for the same message')
    p.add_argument('--title', required=True)
    p.add_argument('--source', default='', help='Public HTTPS original for a single PDF only')
    p.add_argument('--task-id', required=True, help='Stable task ID; keep unchanged when recovering the same delivery')
    args = p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,120}', args.task_id) or not args.title.strip() or any(c in args.title for c in '\r\n'):
        p.error('Invalid task ID or title')
    os.umask(0o077)
    pdfs = [path.resolve(strict=True) for path in args.pdf]
    # Keep the same private ledger even when the input order changes.
    directory = min(path.parent for path in pdfs) / 'mail-delivery'
    try:
        result = deliver(Gmail(), pdfs, args.title, args.source, args.task_id, directory, datetime.now(TZ))
    except HTTPError as exc:
        sys.exit(f'Gmail returned HTTP {exc.code} before receipt; check the local ledger before retry.')
    print(json.dumps(result,ensure_ascii=False))
    if result['status'] == 'maybe_sent':
        sys.exit(2)


if __name__ == '__main__':
    main()
