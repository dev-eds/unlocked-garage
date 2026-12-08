# Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""GarlicMgr (Garlic SaveMgr) client: the PS5 connection.

Save Garage no longer pairs with a PS5 or uses its Data Transfer feature. It talks to Garlic SaveMgr, the homebrew
payload that mounts a save image on the console and serves it over HTTP on port 8082 (earthonion/garlic-savemgr, GPL-3.0):

  GET  /api/status                     {"mounted", "mount_point", "save_path"}
  GET  /api/users                      {"users": [{"id", "name"}]}
  GET  /api/saves                      {"saves": [{"title_id", "save_name", "path", "dir", "title_name", "type",
                                                   "backup", "usb", "uid"}]}
  GET  /api/mount?idx=N                mount one save (its image is copied to /data and mounted)
  GET  /api/unmount                    finalize the mount: the edited image is written back to the save
  GET  /api/download                   the mounted save as a zip of its decrypted folder (the game's own container
                                       file, sce_sys/, chives.json)
  POST /api/upload_file?name=<file>    write one file into the mounted save (raw body)
  GET  /api/download_file?name=<file>  one file of the mounted save

The save file inside the mounted folder is the game's own ASAV container, not a decrypted save: GarlicMgr removes the
PS5's PFS encryption (it has the console's keys), but the game's own save container stays encrypted. Save Garage decodes
and re-encodes that container with its key file (engine/xboxsave.py), exactly as the "Jailbroken PS5 with Garlic
Manager" export always did, so nothing here needs GarlicSaves or a sign-in.

Everything in this module is read-only as far as this computer goes; nothing is cached. A console is addressed by its
base URL, "http://<host>:8082".
"""
import ipaddress
import json
import re
import socket
import threading
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

PORT = 8082
TIMEOUT = 8.0                     # seconds for one request (a whole save image downloads in one)
PROBE_TIMEOUT = 0.9               # one host of a network sweep
MAX_JSON = 2 * 1024 * 1024        # what /api/saves may answer
GTA_TITLE_RE = re.compile(r'PPSA[0-9]{5}')
SAVE_NAME_RE = re.compile(r'(?i)(sdimg_(?:savedatasarc[0-9]{4}|sce_sdmemory))')
USER_RE = re.compile(r'[0-9a-fA-F]{8}')


class GarlicMgrError(Exception):
    """code: for the page to translate (docs/API.md); detail: more, in English."""

    def __init__(self, code, detail=''):
        super().__init__('%s %s' % (code, detail))
        self.code, self.detail = code, detail


def base_url(value):
    """'http://host:port' from what the player typed (an address with or without a scheme or port), or None."""
    if not isinstance(value, str) or not value.strip():
        return None
    v = value.strip()
    if '://' not in v:
        v = 'http://' + v
    try:
        u = urllib.parse.urlsplit(v)
        host = u.hostname
        port = u.port or PORT
    except ValueError:
        return None
    if not host or not 0 < port < 65536:
        return None
    if not re.fullmatch(r'[A-Za-z0-9.-]+', host):
        return None
    return 'http://%s:%d' % (host, port)


def host_of(url):
    """The bare host of a console URL, for display."""
    try:
        return urllib.parse.urlsplit(url).hostname or url
    except ValueError:
        return url


class Client:
    """One console's Garlic SaveMgr. Every call is a plain request with no state kept here."""

    def __init__(self, url, timeout=TIMEOUT):
        self.url = base_url(url) or url
        self.timeout = timeout
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    # ------------------------------------------------------------ requests
    def _request(self, path, data=None, ctype=None, limit=None):
        req = urllib.request.Request(self.url + path, data=data, method='POST' if data is not None else 'GET')
        req.add_header('Accept', 'application/json, application/zip, application/octet-stream')
        if ctype:
            req.add_header('Content-Type', ctype)
        try:
            with self._opener.open(req, timeout=self.timeout) as r:
                return r.read() if limit is None else r.read(limit)
        except urllib.error.HTTPError as e:
            body = b''
            try:
                body = e.read(4096)
            except OSError:
                pass
            detail = ''
            try:
                detail = str(json.loads(body.decode('utf-8', 'replace')).get('error') or '')[:200]
            except (ValueError, AttributeError):
                detail = body.decode('utf-8', 'replace')[:200]
            raise GarlicMgrError('garlicmgr_refused', '%d %s' % (e.code, detail)) from None
        except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, OSError) as e:
            raise GarlicMgrError('garlicmgr_unreachable', str(getattr(e, 'reason', e))[:200]) from None

    def _json(self, path):
        data = self._request(path, limit=MAX_JSON)
        try:
            got = json.loads(data.decode('utf-8', 'replace'))
        except ValueError:
            raise GarlicMgrError('garlicmgr_not_running', 'the answer is not Garlic SaveMgr') from None
        if not isinstance(got, dict):
            raise GarlicMgrError('garlicmgr_not_running', 'the answer is not Garlic SaveMgr')
        if got.get('error'):
            raise GarlicMgrError('garlicmgr_refused', str(got['error'])[:200])
        return got

    # ------------------------------------------------------------ the API
    def status(self):
        return self._json('/api/status')

    def users(self):
        got = self._json('/api/users')
        out = []
        for u in got.get('users') or []:
            if isinstance(u, dict) and isinstance(u.get('id'), str) and USER_RE.fullmatch(u['id']):
                name = u.get('name')
                out.append({'id': u['id'].lower(), 'name': name if isinstance(name, str) and name else u['id']})
        return out

    def saves(self):
        got = self._json('/api/saves')
        out = []
        for s in got.get('saves') or []:
            if not isinstance(s, dict):
                continue
            name = s.get('save_name')
            title = s.get('title_id')
            uid = s.get('uid')
            if not isinstance(name, str) or not isinstance(title, str) or not isinstance(uid, str):
                continue
            out.append({'title_id': title, 'save_name': name, 'dir': s.get('dir'), 'title_name': s.get('title_name'),
                        'type': s.get('type'), 'backup': bool(s.get('backup')), 'usb': bool(s.get('usb')),
                        'uid': uid.lower(), 'path': s.get('path')})
        return out

    def mount(self, idx):
        return self._json('/api/mount?idx=%d' % int(idx))

    def unmount(self):
        return self._json('/api/unmount')

    def download(self):
        """The mounted save as a zip (bytes): the decrypted folder, the game's container file inside it."""
        data = self._request('/api/download')
        if data[:2] != b'PK':
            raise GarlicMgrError('garlicmgr_bad_download', 'the console did not send a zip')
        return data

    def upload_file(self, name, data):
        q = urllib.parse.urlencode({'name': name})
        got = self._request('/api/upload_file?' + q, data=bytes(data), ctype='application/octet-stream')
        try:
            out = json.loads(got.decode('utf-8', 'replace'))
        except ValueError:
            raise GarlicMgrError('garlicmgr_refused', 'the console did not answer') from None
        if not isinstance(out, dict) or out.get('error'):
            raise GarlicMgrError('garlicmgr_refused', str((out or {}).get('error') or 'writing the save failed')[:200])
        return out


# ------------------------------------------------------------ finding a console
def _local_ipv4s():
    """This computer's IPv4 addresses, for the sweep. The route to a test address names the interface in use without a
    DNS lookup; the host name is a fallback (it can stall on a bad resolver)."""
    out = []
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(('192.0.2.1', 9))          # no packet is sent; the route picks the interface
            ip = s.getsockname()[0]
            if ip and not ip.startswith(('127.', '169.254.', '198.18.')):
                out.append(ip)
    except OSError:
        pass
    if not out:
        try:
            for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
                if ip.startswith(('127.', '169.254.', '198.18.')):
                    continue
                out.append(ip)
        except OSError:
            pass
    return list(dict.fromkeys(out))


def probe(url, timeout=PROBE_TIMEOUT):
    """Whether a console URL answers as Garlic SaveMgr: {'url', 'host', 'users', 'saves'} or None."""
    url = base_url(url)
    if not url:
        return None
    c = Client(url, timeout=timeout)
    try:
        status = c.status()
    except GarlicMgrError:
        return None
    if 'mounted' not in status:
        return None
    try:
        users = c.users()
        saves = c.saves()
    except GarlicMgrError:
        users, saves = [], []
    gta = [s for s in saves if s['type'] == 'ps5' and not s['backup'] and s['title_id'] in GTA_TITLES]
    return {'url': url, 'host': host_of(url), 'name': 'PS5 (Garlic SaveMgr)', 'firmware': '',
            'users': users, 'saves': saves, 'gtaSaves': len(gta)}


# GTA VI's title IDs, kept in step with engine/gtatitles.py (imported lazily to avoid a cycle at import time)
GTA_TITLES = ('PPSA01547', 'PPSA38500', 'PPSA29660')


def discover(timeout=2.5, limit_hosts=254):
    """Every Garlic SaveMgr on this computer's networks: [probe(...)]. A sweep of each /24 in parallel, then the last
    console used, so a console on another subnet still answers when its address was typed once."""
    hosts = []
    for ip in _local_ipv4s():
        prefix = ip.rsplit('.', 1)[0]
        hosts.extend('%s.%d' % (prefix, n) for n in range(1, min(limit_hosts, 255)))
    hosts = list(dict.fromkeys(hosts))
    found = {}
    if hosts:
        with ThreadPoolExecutor(max_workers=64) as pool:
            futures = {pool.submit(probe, 'http://%s:%d' % (h, PORT), PROBE_TIMEOUT): h for h in hosts}
            try:
                for fut in as_completed(futures, timeout=max(1.0, timeout * 4)):
                    try:
                        got = fut.result()
                    except Exception:
                        continue
                    if got:
                        found[got['url']] = got
            except TimeoutError:                     # a slow network only means fewer answers, never an error
                for fut in futures:
                    try:
                        got = fut.result(timeout=0)
                    except Exception:
                        continue
                    if got:
                        found[got['url']] = got
    return sorted(found.values(), key=lambda c: tuple(int(x) for x in c['host'].split('.') if x.isdigit()))
