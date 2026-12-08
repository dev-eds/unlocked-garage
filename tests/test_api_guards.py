"""Helpers used by other tests (a request to the app's handler without a server), and the Save data browser's offset
refusal (pull request #38). The sign-in tests that used to live here are gone with the GarlicSaves sign-in."""
import email.message
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))  # synth.py, when run on its own
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'engine'))
import app
import money
import synth

CONSOLE = {'url': 'http://192.0.2.10:8082', 'host': '192.0.2.10', 'name': 'PS5'}
SLOT = 'sdimg_SAVEDATASARC0001'


def request(method, path, body=None):
    """A request to the app's handler, without a server, from this computer: (HTTP status, answer)."""
    data = json.dumps(body or {}).encode() if method == 'POST' else b''
    h = app.H.__new__(app.H)
    h.client_address, h.path, h.command, h.request_version = ('127.0.0.1', 50000), path, method, 'HTTP/1.1'
    h.requestline = '%s %s HTTP/1.1' % (method, path)
    h.headers = email.message.Message()
    h.headers['Host'] = 'localhost'
    if method == 'POST':
        h.headers['Content-Type'], h.headers['Content-Length'] = 'application/json', str(len(data))
    h.rfile, h.wfile = io.BytesIO(data), io.BytesIO()
    (h.do_POST if method == 'POST' else h.do_GET)()
    head, _, answer = h.wfile.getvalue().partition(b'\r\n\r\n')
    return int(head.split()[1]), json.loads(answer)


class SaveDataOffset(unittest.TestCase):
    def test_a_negative_offset_is_refused(self):
        stats = synth.stats_section([('int32', 'studied', 0, 'story000', n) for n in range(5)])
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / 'SARC0001').write_bytes(synth.container([(money.SEC_STAT, stats)]))
            slot = {'file': SLOT, 'inner': 'SARC0001', 'dir': folder, 'modified': False}
            url = '/api/savedata?file=%s&section=%08x&path=%s&offset=' % (SLOT, money.SEC_STAT, quote('["$0x7a47cb05"]'))
            with patch.dict(app.STATE, {'console': CONSOLE, 'session': folder, 'slots': [slot], 'localEdit': False}):
                app.CACHE.clear()
                status, answer = request('GET', url + '-1')
                self.assertEqual((status, answer['error']), (400, 'bad_request'))
                status, answer = request('GET', url + '0')
                self.assertEqual((status, answer['offset'], answer['total']), (200, 0, 1))
                self.assertEqual(request('GET', url + '1')[1]['items'], [])        # past the end: nothing, not an error


if __name__ == '__main__':
    unittest.main()
