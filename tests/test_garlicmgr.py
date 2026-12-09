# Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The Garlic SaveMgr connection (engine/garlicmgr.py and the download/send-back in engine/app.py), against a fake
console: a small HTTP server on 127.0.0.1 that serves a mounted save the way Garlic SaveMgr does. Nothing goes to a
network. The game's own container is made with test keys, and app.xbox_keys is pointed at them."""
import http.server
import io
import json
import shutil
import sys
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'engine'))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import app
import garlicmgr
import money as M
import synth
import xboxsave as X
from test_xboxsave import KEYS, template, jsav_like, section, CODE, SCRIPT


def mine_jsav():
    """A story save laid out as the game writes it (the CodeSaveBlocks body) and readable by the editor: an inventory
    and a stat section in the same shape the money tests use."""
    import test_money_cash as C
    invs = [C.inventory(0, None), C.inventory(0, None)]
    inv_txt = json.dumps({'$0x7a47cb05': {'$0xd3f59a5e': {'$0x789bdd41': invs}}}, separators=(',', ':')).encode()
    group = {'$0x92f37a48': C.col('int_array', []), '$0x4d20ff5b': C.col('int_array', []),
             '$0x46be9d78': C.col('int_array', []), '$0x450ce2f0': C.col('int64_array', [])}
    st_txt = json.dumps({'$0x7a47cb05': {'$0x0635cbd9': {'$0x97232209': group}}}, separators=(',', ':')).encode()
    return jsav_like([(M.SEC_INV, inv_txt), (M.SEC_STAT, st_txt)],
                     [(0x1ed95b5e, section(SCRIPT, 0x1ed95b5e, {'$0xfc48fc80': True, 'n': list(range(40))}))])

try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes  # noqa: F401
    HAVE_CRYPTO = True
except Exception:                                   # the codec needs cryptography, as the app does
    HAVE_CRYPTO = False


class FakeConsole:
    """A Garlic SaveMgr: /api/status, /api/users, /api/saves, /api/mount, /api/download, /api/upload_file, /api/unmount."""

    def __init__(self, saves):
        # saves: [{'save_name', 'title_id', 'uid', 'inner_name', 'container', 'sfo'}]
        self.saves = saves
        self.mounted = None
        self.uploaded = []

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _json(self, obj):
                body = json.dumps(obj).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                path = self.path.split('?')[0]
                c = self.server.console
                if path == '/api/status':
                    return self._json({'mounted': c.mounted is not None, 'mount_point': '/data/mount_sd', 'save_path': ''})
                if path == '/api/users':
                    return self._json({'users': [{'id': '00000001', 'name': 'Player One'},
                                                 {'id': '00000002', 'name': 'Player Two'}]})
                if path == '/api/saves':
                    return self._json({'saves': [{'title_id': s['title_id'], 'save_name': s['save_name'], 'path': '/x',
                                                  'dir': s['save_name'], 'title_name': 'Grand Theft Auto VI',
                                                  'type': 'ps5', 'backup': False, 'usb': False, 'uid': s['uid']} for s in c.saves]})
                if path == '/api/mount':
                    c.mounted = int(self.path.split('idx=')[1].split('&')[0])
                    return self._json({'ok': True, 'files': []})
                if path == '/api/download':
                    if c.mounted is None:
                        return self._json({'error': 'No save mounted'})
                    s = c.saves[c.mounted]
                    buf = io.BytesIO()
                    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_STORED) as z:
                        z.writestr(s['save_name'] + '/' + s['inner_name'], s['container'])
                        z.writestr(s['save_name'] + '/sce_sys/param.sfo', s['sfo'])
                        z.writestr('chives.json', '{}')
                    body = buf.getvalue()
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/zip')
                    self.send_header('Content-Length', str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                if path == '/api/unmount':
                    c.mounted = None
                    return self._json({'ok': True})
                return self._json({'error': 'not found'})

            def do_POST(self):
                n = int(self.headers.get('Content-Length') or 0)
                body = self.rfile.read(n)
                c = self.server.console
                if self.path.startswith('/api/upload_file'):
                    name = self.path.split('name=', 1)[1]
                    c.uploaded.append((name, body, c.mounted))
                    return self._json({'ok': True, 'name': name, 'size': len(body)})
                return self._json({'error': 'not found'})

        self.httpd = http.server.HTTPServer(('127.0.0.1', 0), H)
        self.httpd.console = self
        self.port = self.httpd.server_address[1]
        self.url = 'http://127.0.0.1:%d' % self.port
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


def sfo(subtitle='Hidden Charges'):
    """A minimal param.sfo with the fields Save Garage reads (SUBTITLE; PARAMS' time is zero)."""
    import struct
    keys = [('SUBTITLE', 0x204, subtitle.encode() + b'\0'), ('PARAMS', 0x004, bytes(0x170))]
    kt = 20 + 16 * len(keys)
    dt = kt + sum(len(k) + 1 for k, _, _ in keys)
    idx = bytearray()
    data = bytearray()
    for i, (k, fmt, val) in enumerate(keys):
        idx += struct.pack('<HHIII', sum(len(x[0]) + 1 for x in keys[:i]), fmt, len(val), len(val),
                           sum(len(x[2]) for x in keys[:i]))
        data += val
    names = b''.join(k.encode() + b'\0' for k, _, _ in keys)
    return bytes(struct.pack('<4sIIII', b'\0PSF', 0x101, kt, dt, len(keys))) + bytes(idx) + names + bytes(data)


@unittest.skipUnless(HAVE_CRYPTO, 'the save codec needs cryptography')
class GarlicMgrConnection(unittest.TestCase):

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='sg-garlicmgr-'))
        self.old_data = app.DATA
        self.old_keys = app.xbox_keys
        app.DATA = self.tmp
        app.xbox_keys = lambda: KEYS
        self.container = X.encode(mine_jsav(), template(slot='SARC0003'), KEYS, version=X.PS5)
        self.saves = [{'save_name': 'sdimg_SAVEDATASARC0003', 'title_id': 'PPSA01547', 'uid': '00000001',
                       'inner_name': 'SARC0003', 'container': self.container, 'sfo': sfo()}]
        self.console = FakeConsole(self.saves)
        app.STATE['console'] = {'url': self.console.url, 'host': '127.0.0.1', 'name': 'PS5'}
        app.STATE['users'] = [{'id': '00000001', 'name': 'Player One'}]
        app.STATE['consolePaired'] = True
        app.JOB.update(status='idle', stage=None, kind=None, accounts=None, log=[], error=None)
        app.CHOICE['account'] = None

    def tearDown(self):
        self.console.close()
        app.DATA = self.old_data
        app.xbox_keys = self.old_keys
        shutil.rmtree(self.tmp, ignore_errors=True)
        app.STATE.update(console=None, session=None, slots=[], skipped=[], users=[], user=None, entryId=None, title=None)

    def test_download_reads_the_console_save(self):
        app.job_download()
        self.assertEqual(len(app.STATE['slots']), 1)
        slot = app.STATE['slots'][0]
        self.assertEqual(slot['file'], 'sdimg_SAVEDATASARC0003')
        self.assertEqual(slot['inner'], 'SARC0003')
        self.assertFalse(slot['modified'])
        self.assertEqual(slot['subtitle'], 'Hidden Charges')
        self.assertEqual(app.STATE['user']['id'], '00000001')
        self.assertEqual(app.STATE['title'], 'PPSA01547')
        sess = Path(app.STATE['session'])
        meta = app.session_meta(sess)
        self.assertEqual(meta['saves'], [{'idx': 0, 'image': 'sdimg_SAVEDATASARC0003', 'inner': 'SARC0003'}])
        self.assertTrue((sess / 'orig' / 'sdimg_SAVEDATASARC0003').is_file())
        self.assertEqual(app.slot_bytes(slot), mine_jsav())
        self.assertTrue(app.backup_ready(sess, meta))

    def test_send_back_writes_only_the_edited_save(self):
        app.job_download()
        slot = app.STATE['slots'][0]
        sess = Path(app.STATE['session'])
        self.assertEqual(self.console.uploaded, [])
        app.job_upload()                                     # nothing edited: nothing is written
        self.assertEqual(self.console.uploaded, [])
        # an edit, packed into the console's own container as Save edits does it
        app.encrypt_and_import(sess, slot, Path(slot['dir']))
        self.assertTrue((sess / 'enc' / slot['file']).is_file())
        app.job_upload()
        self.assertEqual(len(self.console.uploaded), 1)
        name, data, idx = self.console.uploaded[0]
        self.assertEqual(name, 'SARC0003')
        self.assertEqual(idx, 0)
        back, h = X.decode(data, KEYS)
        self.assertEqual(back, mine_jsav())
        self.assertEqual(h.version, X.PS5)
        self.assertEqual(h.slot, 'SARC0003')

    def test_upload_as_is_writes_the_download_back_unchanged(self):
        app.job_download()
        sess = Path(app.STATE['session'])
        self.assertEqual(self.console.uploaded, [])
        app.job_upload(all=True)                             # the Upload / Save step with nothing changed
        self.assertEqual(len(self.console.uploaded), 1)
        name, data, idx = self.console.uploaded[0]
        self.assertEqual((name, idx), ('SARC0003', 0))
        self.assertEqual(data, (sess / 'orig' / 'sdimg_SAVEDATASARC0003').read_bytes())   # the console's own container
        self.assertFalse((sess / 'enc' / 'sdimg_SAVEDATASARC0003').exists())

    def test_gta_saves_reads_the_list(self):
        saves = app.gta_saves(garlicmgr.Client(self.console.url))
        self.assertEqual([(s['idx'], s['image'], s['inner']) for s in saves],
                         [(0, 'sdimg_SAVEDATASARC0003', 'SARC0003')])
        self.assertEqual(app.account_choices(saves, app.STATE['users']),
                         [{'id': '00000001', 'name': 'Player One', 'title': 'PPSA01547', 'count': 1}])


if __name__ == '__main__':
    unittest.main()
