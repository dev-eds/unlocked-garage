# Save Garage - Copyright (C) 2026 CoreyLyu76 (gta6-save-editor) and NotHGM - GNU GPL v3; NotHGM's parts also carry
# the additional terms in NOTICE. See LICENSE.
"""Save Garage local service. The web UI only talks to the /api endpoints here; see docs/API.md."""
import atexit, io, json, os, sys, subprocess, threading, time, shutil, struct, zipfile, sqlite3, mimetypes, re, traceback, ipaddress, math, secrets, hashlib, queue, filecmp, tempfile
from contextlib import closing
from functools import lru_cache
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, quote, unquote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import money, savedit, updater, slotreuse, savetimes, gtatitles, drafts, garlicmgr
import models3d

MAX_RECOVERY = 32 * 1024 * 1024
MAX_RECOVERY = 32 * 1024 * 1024

FROZEN = getattr(sys, 'frozen', False)
# Desktop mode (packaged builds, or the portable launchers set SAVEGARAGE_DESKTOP=1): per-user data folder,
# a Quit button in the UI and an automatic exit when the page has been closed for a while.
DESKTOP = FROZEN or os.environ.get('SAVEGARAGE_DESKTOP') == '1'
ROOT = Path(getattr(sys, '_MEIPASS', None) or Path(__file__).resolve().parent.parent)
VENDOR, UI = ROOT / 'vendor', ROOT / 'ui'
MAC = sys.platform == 'darwin'
# A packaged build runs from a read-only folder, so runtime data goes to the user's folder.
if MAC:
    APP_SUPPORT = Path.home() / 'Library' / 'Application Support'
elif os.name == 'nt':
    APP_SUPPORT = Path(os.environ.get('LOCALAPPDATA', str(Path.home())))
else:
    APP_SUPPORT = Path(os.environ.get('XDG_DATA_HOME') or Path.home() / '.local' / 'share')
DATA = APP_SUPPORT / 'SaveGarage' if DESKTOP else ROOT / 'data'
VERSION = '1.55.0'
VERSION = '1.55.0'
PORT = int(os.environ.get('SAVEGARAGE_PORT', '7283'))          # 7283 spells SAVE on a phone keypad
# The UI listens on this computer only unless SAVEGARAGE_HOST says otherwise. SAVEGARAGE_ALLOW lists the client
# networks that may use the UI and API (default: this computer). The Host and Origin checks below also accept
# the SAVEGARAGE_HOST address.
BIND = os.environ.get('SAVEGARAGE_HOST', '127.0.0.1')
ALLOW_NETS = [ipaddress.ip_network(n.strip(), strict=False) for n in os.environ.get('SAVEGARAGE_ALLOW', '127.0.0.0/8').split(',') if n.strip()]
OK_HOSTS = ['127.0.0.1', 'localhost'] + ([BIND] if BIND not in ('', '0.0.0.0', '127.0.0.1', 'localhost') else [])
# The desktop apps start the engine on a random port with a session token in SAVEGARAGE_TOKEN. Every request must then
# carry it: the app's own calls as the X-SaveGarage-Token header, the page as the cookie that GET /?sg_token=<token>
# sets (in the app's window or in the default browser). Other users of this computer, and programs that weren't given
# the token, get 403. Without SAVEGARAGE_TOKEN nothing changes.
TOKEN = os.environ.get('SAVEGARAGE_TOKEN', '')
if TOKEN and not re.fullmatch(r'[A-Za-z0-9_-]{32,128}', TOKEN):
    raise SystemExit('SAVEGARAGE_TOKEN must be 32 to 128 letters, digits, - or _')
COOKIE = 'sg_session_%d' % PORT                 # one per port: a browser sends 127.0.0.1's cookies to every port
# the desktop app that started this engine, "<platform>/<version>" (state.shell), else ''
SHELL = os.environ.get('SAVEGARAGE_SHELL', '')
SHELL = SHELL if re.fullmatch(r'[a-z][a-z-]{0,15}/[0-9][0-9.]{0,15}', SHELL) else ''
# what a browser without the session cookie gets for a page: an old tab of a desktop app's session, or a copied address
CLOSED_PAGE = ('<!doctype html><meta charset="utf-8"><meta name="color-scheme" content="dark"><title>Save Garage</title>'
               '<body style="font:16px system-ui,sans-serif;background:#100f27;color:#f8f0e8;margin:3em">'
               '<h1>This Save Garage page has closed</h1><p>Open Save Garage again from its app.</p></body>').encode('utf-8')
# the page's own file types, named here rather than by the system's MIME table (Windows can map .js to text/plain, which
# a module script with nosniff refuses)
STATIC_TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
                '.svg': 'image/svg+xml', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2',
                '.gz': 'application/octet-stream'}


GTA_TITLES = list(gtatitles.KNOWN)      # GTA VI title IDs (regions); PPSA29660: GarlicSaves treats it as GTA VI too
# the World tab's edits: world.py (time, health, armour), player.py (each character and the relationship), levels.py
# (strength, cardio and focus), growth.py (the four capacity bars), fog.py (the map), and teleport.py (where the player
# loads in, the Teleport tab) while savedit.TELEPORT is on (held back from 1.49.0, on in 1.50.0); 1.55.0: radio.py (story-gated
# radio tracks turned on) and phonecontacts.py (phone contacts put back or added), both experimental
WORLD_KEYS = ('time', 'health', 'armour', 'lucia', 'jason', 'relationship', 'relationshipForce', 'levels', 'growth',
              'fog', 'radio', 'contacts') + (('teleport',) if savedit.TELEPORT else ())
NOWIN = 0x08000000 if os.name == 'nt' else 0
PY = sys.executable
LAST_SEEN = {'t': time.time()}


def py_cmd(mod, *args):
    """Run a module in a subprocess: through main.py from source, through the executable itself when packaged."""
    head = [PY, '--mod'] if FROZEN else [PY, '-u', str(ROOT / 'engine' / 'main.py'), '--mod']
    return head + [mod, *map(str, args)]
LOCK = threading.RLock()

CFG = {}
try:
    CFG = json.loads((DATA / 'config.json').read_text('utf-8'))
except Exception:
    pass
if not isinstance(CFG, dict):
    CFG = {}

# Save Garage's PS5 connection is Garlic SaveMgr, found on this computer's network (engine/garlicmgr.py). The console in
# use is kept as "garlicMgr" in config.json {"url": the base URL, "host": its address}; the last console used is
# last_console.json in the data folder. There is no sign-in, no pairing and no key of our own.
LOCK = threading.RLock()


def write_private(path, text):
    """Write a file so a reader never sees half of it and it survives a power cut once this returns, readable and
    writable by its owner only (mode 600; on Windows the per-user data folder keeps it to the user)."""
    path = Path(path)
    tmp = path.with_name('%s.%s.tmp' % (path.name, secrets.token_hex(4)))
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_BINARY', 0), 0o600)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(text if isinstance(text, bytes) else text.encode('utf-8'))
            f.flush()
            os.fsync(f.fileno())
        if os.name != 'nt':
            os.chmod(str(tmp), 0o600)           # whatever the umask
        os.replace(str(tmp), str(path))
    except BaseException:
        try:
            os.unlink(str(tmp))
        except OSError:
            pass
        raise
    if os.name != 'nt':                         # the rename itself, too
        try:
            d = os.open(str(path.parent), os.O_RDONLY)
            try:
                os.fsync(d)
            finally:
                os.close(d)
        except OSError:
            pass


def save_config(remove=(), **changes):
    """Save settings to config.json in the data folder (written by write_private, mode 600), keeping what else it holds
    (garlicMgr, autoUpdate, proxy, ...). remove: entries to take out."""
    path = DATA / 'config.json'
    with LOCK:
        try:
            cur = json.loads(path.read_text('utf-8'))
        except FileNotFoundError:
            cur = {}
        except ValueError:
            raise Fail('internal', 'data/config.json is not valid JSON, so it was left as it is')
        if not isinstance(cur, dict):
            raise Fail('internal', 'data/config.json is not a JSON object, so it was left as it is')
        if not changes and not any(k in cur for k in remove):
            return                              # nothing to change: the file is left as it is
        cur.update(changes)
        for k in remove:
            cur.pop(k, None)
        DATA.mkdir(parents=True, exist_ok=True)
        write_private(path, json.dumps(cur, indent=2))
        CFG.update(changes)
        for k in remove:
            CFG.pop(k, None)


def load_console():
    """At start, read the console in use from the data folder (garlicMgr in config.json, or last_console.json) and probe it
    once. A console that doesn't answer is still set, so its downloads can be opened offline."""
    url = last_console_url()
    if not url:
        return None
    found = garlicmgr.probe(url, timeout=2.0)
    with LOCK:
        STATE['console'] = {'url': (found or {}).get('url') or garlicmgr.base_url(url) or url,
                            'host': (found or {}).get('host') or garlicmgr.host_of(url),
                            'name': (found or {}).get('name') or 'PS5'}
        STATE['consolePaired'] = True
        STATE['consoleStatus'] = 'ready' if found else 'offline'
        STATE['users'] = (found or {}).get('users') or []
    return found


UPDATER = updater.Updater(VERSION, updater.detect(ROOT, VERSION, DESKTOP),
                          busy=lambda: JOB['status'] == 'running', auto=CFG.get('autoUpdate', True) is not False,
                          skip=CFG.get('skipVersion'))
RESTART = threading.Event()                                 # set by /api/update/restart: main() starts Save Garage again
SRV = {'s': None}

# console: the Garlic SaveMgr in use {'url', 'host', 'name'}; users: who the console has; entryId: the GTA VI title ID
# of the open download.
STATE = {'console': None, 'consolePaired': False, 'consoleStatus': 'unconnected', 'session': None, 'user': None, 'entryId': None, 'title': None, 'fileCount': 0,
         'slots': [], 'skipped': [], 'users': [], 'readyToUpload': False, 'network': None, 'reuseSummary': None,
         'platform': None, 'titleCopy': None}
JOB = {'id': 0, 'kind': None, 'status': 'idle', 'stage': None, 'needPower': False, 'progress': None, 'error': None, 'hint': None, 'accounts': None,
       'wait': None, 'log': [], 'backup': [], 'crypto': {}}
CHOICE = {'event': threading.Event(), 'account': None}   # the account and GTA VI copy picked on the Download step
CANCEL = threading.Event()                                  # set by /api/cancel, so a job between steps stops
PROC = {'p': None}


HOME = os.path.expanduser('~')
CONSOLE_DIR_RE = re.compile(r'(consoles[\\/])[0-9A-Fa-f]{12}(?![0-9A-Fa-f])')


def scrub(msg):
    """Text for the details, which people paste into bug reports: the data folder becomes <data>, the home folder (it
    holds the computer's user name) ~, and a PS5's ID in a consoles/ path <console>."""
    s = str(msg)
    for path, short in ((str(DATA), '<data>'), (HOME, '~')):
        if len(path) > 3:
            s = s.replace(path, short)
    return CONSOLE_DIR_RE.sub(r'\1<console>', s)


def log(msg):
    with LOCK:
        JOB['log'].append({'t': round(time.time(), 1), 'm': scrub(msg)[:300]})
        del JOB['log'][:-200]


TRACE_PART = 2000           # the most the job log keeps of one part of a traceback: a frame, or the exception's text


def log_traceback(e):
    """The whole traceback of the exception that ended a job, as one entry of the job log, which the page shows under
    "Show details" for bug reports: every frame, scrubbed as every entry is. Only a part longer than TRACE_PART is cut
    (an exception's text can quote a whole value)."""
    parts = [scrub(p) for p in traceback.format_exception(type(e), e, e.__traceback__)]
    text = ''.join(p if len(p) <= TRACE_PART else p[:TRACE_PART] + '\u2026\n' for p in parts).rstrip()
    with LOCK:
        JOB['log'].append({'t': round(time.time(), 1), 'm': text})
        del JOB['log'][:-200]


def vendor_env(extra=None):
    e = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUNBUFFERED='1')
    e.update(extra or {})
    return e


# ---------------------------------------------------------------- the console in use (Garlic SaveMgr)
def console_key(url):
    """A stable 12-hex folder name for one console, from its Garlic SaveMgr address: where its downloads and their
    decrypted saves are kept (DATA/consoles/<key>)."""
    return hashlib.sha256(str(url).encode('utf-8')).hexdigest()[:12]


def console_dir():
    return DATA / 'consoles' / console_key(STATE['console']['url'])


def console_client():
    """The client for the console in use, or Fail('no_console')."""
    c = STATE.get('console')
    if not c:
        raise Fail('no_console')
    return garlicmgr.Client(c['url'])


def remember_console(c):
    """Keep the console in use in config.json (garlicMgr) and last_console.json, so it is picked up at the next start."""
    entry = {'url': c['url'], 'host': c.get('host') or garlicmgr.host_of(c['url'])}
    save_config(garlicMgr=entry)
    (DATA / 'last_console.json').write_text(json.dumps({'url': entry['url'], 'host': entry['host']}), 'utf-8')


def last_console_url():
    """The address of the console used last (last_console.json, else config.json's garlicMgr), or None."""
    try:
        got = json.loads((DATA / 'last_console.json').read_text('utf-8'))
        if isinstance(got, dict) and isinstance(got.get('url'), str) and got['url'].strip():
            return got['url'].strip()
    except (OSError, ValueError):
        pass
    got = CFG.get('garlicMgr')
    if isinstance(got, dict) and isinstance(got.get('url'), str) and got['url'].strip():
        return got['url'].strip()
    return None


def select_console(found):
    """Make a probe's answer (garlicmgr.probe) the console in use, as POST /api/console does. Picks up its latest
    download only as restore_session() does after a restart (restorable(): at most RESTORE_HOURS old and never sent back),
    so a save sent back since, or one the player may have played on since, is never opened without asking."""
    with LOCK:
        STATE['console'] = {'url': found['url'], 'host': found['host'], 'name': found.get('name') or 'PS5'}
        STATE['consolePaired'] = True
        STATE['consoleStatus'] = 'ready'
        STATE.update(session=None, slots=[], skipped=[], users=found.get('users') or [], readyToUpload=False, user=None,
                     entryId=None, reuseSummary=None, titleCopy=None)
        try:
            restore_session()
        except Exception as e:
            log('restore skipped: %r' % e)
        if JOB['status'] != 'running':
            sweep_recoveries(console_dir() / 'sessions')
    remember_console(STATE['console'])


def forget_console():
    """Forget the console in use (the console itself is untouched)."""
    with LOCK:
        if JOB['status'] == 'running':
            raise Fail('busy')
        STATE.update(console=None, consolePaired=False, consoleStatus='unconnected', session=None, slots=[], skipped=[],
                     users=[], readyToUpload=False, user=None, entryId=None, reuseSummary=None, titleCopy=None)
        save_config(remove=('garlicMgr',))
        (DATA / 'last_console.json').unlink(missing_ok=True)


# ---------------- background jobs ----------------
# ---------------- background jobs ----------------
class Fail(Exception):
    """part and field: for save_bad_request, the part of the edit that was refused and what in it (savedit.named), which
    the page's message names. slot: the save a refusal is about (save_autosave_too_big: always the Autosave), in the job's
    error, so the page can say which save it was when another one is open (1.51.0: "I'm not editing my autosave")."""
    def __init__(self, code, detail='', part=None, field=None, slot=None):
        super().__init__(code); self.code, self.detail, self.part, self.field, self.slot = code, detail, part, field, slot


def start_job(kind, fn):
    with LOCK:
        if JOB['status'] == 'running' or RESTART.is_set():      # nothing new starts while Save Garage restarts
            raise Fail('busy')
        JOB.update(id=JOB['id'] + 1, kind=kind, status='running', stage='starting', needPower=False, progress=None, error=None, hint=None, accounts=None,
                   wait=None, log=[], slotFile=None, slotIndex=None, slotCount=None, keyBusy=False, backup=[], crypto={},
                   started=time.time(), stageSince=time.time(), timings=[])
        CANCEL.clear()
    def failed(code, detail, part=None, field=None, slot=None):
        log('FAIL %s %s' % (code, detail))
        error = {'code': code, 'detail': scrub(detail)[:300]}
        if slot:                                # the save the refusal is about (Fail.slot)
            error['slot'] = str(slot)[:80]
        if part:                                # the part of the edit a save_bad_request was about, and what in it (savedit.named)
            error['part'] = str(part)[:80]
            if field:
                error['field'] = scrub(field)[:120]
        with LOCK:
            JOB.update(status='error', error=error, needPower=False, accounts=None, wait=None)

    def internal(e):                            # an error with no code: its traceback
        log_traceback(e)
        with LOCK:
            JOB.update(status='error', error={'code': 'internal', 'detail': scrub(repr(e))[:300]}, needPower=False, accounts=None)

    def run():
        try:
            fn()
            with LOCK:
                _stage_ended(time.time())
            remember_stage_times()              # before the job reads as done, so the next one has them
            with LOCK:
                JOB.update(status='done', needPower=False, accounts=None)
        except Fail as e:
            failed(e.code, e.detail, e.part, e.field, e.slot)
        except garlicmgr.GarlicMgrError as e:   # the console stopped answering, or turned a request down
            failed(e.code, e.detail)
        except Exception as e:
            internal(e)
        finally:
            kill_proc()
    threading.Thread(target=run, daemon=True).start()
    return JOB['id']


def stage(s, **kw):
    with LOCK:
        now = time.time()
        if s != JOB.get('stage') or kw.get('slotIndex', JOB.get('slotIndex')) != JOB.get('slotIndex'):
            _stage_ended(now)
            JOB['stageSince'] = now
        JOB.update(stage=s, **kw)
    log('stage: ' + s)


# ---------------- how long a save takes, for the page's estimate (1.53.0) ----------------
# The time each stage of a Save edits job took, the last STAGE_TIMES_KEEP of each, kept in <DATA>/stage-times.json (only
# seconds: nothing about the save). public_state turns them into state.job.estimate while a save of one file runs:
# about how long is left, from this computer's own recent saves, or None until there is one of each stage.
STAGE_TIMES = None
STAGE_TIMES_KEEP = 8
TIMED_STAGES = ('patching', 'encrypting', 'importing')


def _stage_ended(now):
    """Under LOCK: the stage that ends now, with how long it took, in JOB['timings'] (a Save edits job of one save)."""
    if JOB.get('kind') == 'patch' and JOB.get('stage') in TIMED_STAGES and (JOB.get('slotCount') or 1) == 1 \
            and JOB.get('stageSince'):
        JOB.setdefault('timings', []).append((JOB['stage'], max(0.0, now - JOB['stageSince'])))


def stage_times():
    """{stage: [seconds, ...]} of the last Save edits jobs (stage-times.json), read once."""
    global STAGE_TIMES
    if STAGE_TIMES is None:
        try:
            got = json.loads((DATA / 'stage-times.json').read_text('utf-8'))
            STAGE_TIMES = {k: [float(x) for x in got.get(k, [])][-STAGE_TIMES_KEEP:] for k in TIMED_STAGES}
        except (OSError, ValueError, TypeError, AttributeError):
            STAGE_TIMES = {k: [] for k in TIMED_STAGES}
    return STAGE_TIMES


def remember_stage_times():
    """The stage times of the job that just ended well, added to stage-times.json (a job that reused an encrypted
    image or kept its edits on this computer is left out: it says nothing about the next send-back)."""
    with LOCK:
        done = list(JOB.get('timings') or [])
    if {k for k, _ in done} != set(TIMED_STAGES):
        return
    times = stage_times()
    for k, secs in done:
        times[k] = (times[k] + [round(secs, 2)])[-STAGE_TIMES_KEEP:]
    try:
        write_private(DATA / 'stage-times.json', json.dumps(times))
    except OSError:
        pass


def job_estimate(job, now):
    """{'seconds': about how long is left, 'late': the current stage is taking much longer than usual} for a running
    Save edits job of one save, from stage_times() (GarlicSaves' own ETA for the encrypt when it gives one); None when
    there is nothing to go on yet, or for any other job."""
    if job.get('kind') != 'patch' or job.get('status') != 'running' or (job.get('slotCount') or 1) != 1:
        return None
    cur = job.get('stage')
    if cur == 'starting':
        cur = 'patching'
    if cur not in TIMED_STAGES:
        return None
    times = stage_times()
    if not all(times[k] for k in TIMED_STAGES):
        return None
    med = {k: sorted(v)[len(v) // 2] for k, v in times.items()}
    spent = max(0.0, now - (job.get('stageSince') or now))
    left = med[cur] - spent
    late = spent > max(2 * med[cur], med[cur] + 15)
    etas = [c.get('eta') for c in (job.get('crypto') or {}).values() if c.get('eta') is not None]
    if cur == 'encrypting' and etas:
        left = max(etas)
        late = False
    rest = TIMED_STAGES[TIMED_STAGES.index(cur) + 1:]
    return {'seconds': int(round(max(1.0, left) + sum(med[k] for k in rest))), 'late': late}


def kill_proc():
    p = PROC['p']; PROC['p'] = None
    if p and p.poll() is None:
        try:
            subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True, creationflags=NOWIN) if os.name == 'nt' else p.kill()
        except Exception:
            pass


def spawn(args, env=None, stdin_text=None):
    p = subprocess.Popen(py_cmd(*args), cwd=str(DATA), env=vendor_env(env), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         stdin=subprocess.PIPE, text=True, encoding='utf-8', errors='replace', creationflags=NOWIN)
    PROC['p'] = p
    if stdin_text is not None:
        p.stdin.write(stdin_text); p.stdin.flush()
    return p


def run_tool(args, timeout=120):
    r = subprocess.run(py_cmd(*args), cwd=str(DATA), env=vendor_env(), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout, creationflags=NOWIN)
    if r.returncode != 0:
        raise Fail('tool_failed', (r.stdout + r.stderr)[-300:])
    return r.stdout


# ---------------- the console's saves (Garlic SaveMgr) ----------------
# The console in use is a Garlic SaveMgr payload (engine/garlicmgr.py). There is no sign-in and no pairing: POST
# /api/discover sweeps this computer's networks for one, POST /api/console picks the address a player typed, and every
# save is read straight from the console.


def discover():
    """Every Garlic SaveMgr on this computer's networks (garlicmgr.discover), each as the page lists it."""
    found = garlicmgr.discover()
    last = garlicmgr.base_url(last_console_url() or '')
    if last and not any(c['url'] == last for c in found):     # on another subnet: probed directly, as it was used once
        c = garlicmgr.probe(last)
        if c:
            found.append(c)
    return [{'url': c['url'], 'host': c['host'], 'name': c['name'], 'users': c['users'],
             'gtaSaves': c['gtaSaves']} for c in found]


def probe_console(value):
    """garlicmgr.probe for an address the player typed (or /api/console/last's stored one), or Fail."""
    url = garlicmgr.base_url(value)
    if not url:
        raise Fail('console_not_found', 'that is not an address')
    found = garlicmgr.probe(url)
    if not found:
        raise Fail('console_not_found', '%s did not answer as Garlic SaveMgr' % url)
    return found


def sfo_fields(path):
    p = Path(path).read_bytes(); out = {}
    magic, ver, kt, dt, n = struct.unpack_from('<4sIIII', p, 0)
    for i in range(n):
        ko, fmt, ln, mx, do = struct.unpack_from('<HHIII', p, 20 + 16 * i)
        k = p[kt + ko:p.index(b'\0', kt + ko)].decode()
        d = p[dt + do:dt + do + ln]
        out[k] = d.rstrip(b'\0').decode('utf-8', 'replace') if fmt == 0x204 else d
    acct = b''
    for off in (0x1b8, 0x15c):
        v = p[off:off + 8]
        if any(v):
            acct = v; break
    out['_account'] = acct.hex()
    return out


DECRYPT_TRIES = 3                       # decrypts of one slot, in all, before it is left out as unreadable


class Unreadable(Exception):
    """A story save of the console that can't be read: why is 'empty' (a slot the game hasn't saved anything in yet) or
    'layout' (a save, but not laid out the way Save Garage knows, or a container that doesn't check out)."""

    def __init__(self, name, why, detail='', backup=False):
        super().__init__('%s: %s %s' % (name, why, detail))
        self.why, self.backup = why, backup


def inner_name(name):
    return 'memory.dat' if name == 'sdimg_sce_sdmemory' else name.replace('sdimg_SAVEDATA', '')


EMPTY_HEAD = 0x170                      # an ASAV header's size: the game writes its save from the file's first byte


def empty_copy(name, top):
    """Whether a decrypted save folder is a copy of a slot the game hasn't saved in yet: the Autosave's memory.dat is a
    fixed 2 MiB file that starts out as zeros, and the game writes its save container (ASAV) from byte 0. A folder whose
    save file has no save in its first EMPTY_HEAD bytes is 'empty' (left out of a download, never read as a save)."""
    f = top / inner_name(name)
    if not f.is_file() or not (top / 'sce_sys' / 'param.sfo').is_file():
        return False
    with open(f, 'rb') as fh:
        head = fh.read(EMPTY_HEAD)
    return not head or not any(head)


def damaged(name, top):
    """Why a decrypted save folder isn't a readable save copy, or None. A good copy of an empty slot (empty_copy()) isn't
    damaged: None, and the caller leaves it out as 'empty' instead."""
    f = top / inner_name(name)
    if not f.is_file():
        return 'no %s in it' % inner_name(name)
    if not (top / 'sce_sys' / 'param.sfo').is_file():
        return 'no param.sfo in it'
    with open(f, 'rb') as fh:
        head = fh.read(4)
    if head != b'JSAV':
        if empty_copy(name, top):
            return None
        return 'its save file starts with %r, not JSAV' % head
    return None


def save_keys():
    """The key file values (xbox/keys.json in the data folder), or Fail('xbox_keys_missing') when the player hasn't set
    it up. Save Garage never ships the values; the page asks for the key file in the Connect step."""
    keys = xbox_keys()
    if keys is None:
        raise Fail('xbox_keys_missing', 'the key file')
    return keys


def decode_container(name, raw):
    """The JSAV inside a console save file (the game's own ASAV container, version 1 on the PS5): (jsav, container). raw
    is the file as the console sent it (a fixed 2 MiB memory.dat for the Autosave, whose container ends where its header
    says). Raises Unreadable('empty') or Unreadable('layout')."""
    raw = bytes(raw)
    try:
        if raw.startswith(b'SLAYER1\0'):                     # a decrypted export that kept its container wrapper
            raw = xboxsave.unwrap_slayer(raw) or raw
        if raw[:4] == b'JSAV':                               # already decrypted: nothing to take apart
            xboxsave.check_jsav(raw)
            return raw, None
        if raw[:4] != b'ASAV':
            if not raw or not any(raw[:EMPTY_HEAD]):
                raise Unreadable(name, 'empty')
            log('%s: its save file starts with %r, not ASAV' % (name, raw[:4]))
            raise Unreadable(name, 'layout')
        h = xboxsave.parse_header(raw)
        xboxsave.check_story_header(h, len(raw))
        if h.version != xboxsave.PS5:
            raise Unreadable(name, 'layout', 'a container of version %d' % h.version)
        if not any(raw[:EMPTY_HEAD]):                         # an Autosave the game hasn't written yet
            raise Unreadable(name, 'empty')
        jsav, h = xboxsave.decode(raw, save_keys())
        return jsav, bytes(raw[:h.end])
    except xboxsave.XboxSaveError as e:
        if e.code == 'xbox_keys_missing':
            raise Fail('xbox_keys_missing', name)
        log('%s: the save container does not read (%s)' % (name, e.code))
        raise Unreadable(name, 'layout', e.detail)


def load_slot(sess, name, zip_bytes):
    """Read one save of the console (Garlic SaveMgr's GET /api/download: the mounted save's folder with the game's own
    ASAV container in it and sce_sys/param.sfo). The folder is unpacked into sess/dec/<image>, the container is decoded to
    its JSAV and its balances are read. Raises Unreadable when the save can't be read."""
    top = sess / 'dec' / name
    if top.is_dir():
        shutil.rmtree(top)
    top.mkdir(parents=True)
    try:
        unpack_save_zip(zip_bytes, top)
    except (OSError, ValueError, zipfile.BadZipFile) as e:
        raise Unreadable(name, 'layout', 'the zip does not unpack (%s)' % type(e).__name__)
    inner = inner_name(name)
    file = top / inner
    if not file.is_file():
        raise Unreadable(name, 'empty' if not any(top.rglob('*')) else 'layout', 'no %s in the zip' % inner)
    jsav, container = decode_container(name, file.read_bytes())
    if container:
        (top / 'save.container').write_bytes(container)
    file.write_bytes(jsav)
    try:
        slot = read_slot(name, top)
    except Exception as e:
        raise Unreadable(name, 'layout', repr(e))
    slot['container'] = container
    return slot


def unpack_save_zip(zip_bytes, top):
    """Unpack Garlic SaveMgr's zip of a mounted save into top: every entry is kept as it is, with no entry able to leave
    top (no absolute path, no '..', no link)."""
    with zipfile.ZipFile(io.BytesIO(bytes(zip_bytes))) as z:
        members = z.infolist()
        if len(members) > 4096:
            raise ValueError('too many entries')
        for info in members:
            name = info.filename.replace('\\', '/')
            parts = [x for x in name.split('/') if x not in ('', '.')]
            if not parts or any(x == '..' for x in parts) or name.startswith('/') or info.is_dir():
                continue
            dest = top.joinpath(*parts).resolve()
            if top.resolve() not in dest.parents:
                raise ValueError('an entry outside the save')
            dest.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, open(dest, 'wb') as out:
                shutil.copyfileobj(src, out)
    # a zip that kept the title folder's own level is flattened here
    nested = [x for x in top.iterdir() if x.is_dir() and (x / 'sce_sys' / 'param.sfo').is_file()]
    if nested and not (top / 'sce_sys' / 'param.sfo').is_file():
        inner = nested[0]
        for child in list(inner.iterdir()):
            shutil.move(str(child), str(top / child.name))
        inner.rmdir()


def skipped_slot(sess, name, why):
    """How the page lists a save left out of a download: its file, and its title and when it was saved (savedAt) when the
    copy's param.sfo can be read."""
    try:
        sfo = sfo_fields(sess / 'dec' / name / 'sce_sys' / 'param.sfo')
    except Exception:
        sfo = {}
    subtitle = sfo.get('SUBTITLE', '')
    return {'file': name, 'subtitle': subtitle if isinstance(subtitle, str) else '', 'why': why,
            'savedAt': savetimes.from_params(sfo.get('PARAMS'))}


# sce_sdmemory is the game's autosave (what Continue loads); its memory.dat has the same format as manual saves
SLOT_RE = re.compile(r'sdimg_(SAVEDATASARC\d+|sce_sdmemory)')


def read_slot(name, top, standalone=False):
    """Read a save slot's balances from its decrypted folder, and when the PS5 last wrote it (savedAt, from its param.sfo:
    savetimes.py; None for a file on its own, which has none)."""
    inner = inner_name(name)
    f = top / inner
    if not f.is_file():
        raise Fail('unexpected_save_layout', name)
    sfo = {'_account': None, 'SUBTITLE': inner} if standalone else sfo_fields(top / 'sce_sys' / 'param.sfo')
    data = f.read_bytes()
    info = money.scan(data)
    try:                                        # ammo each protagonist carries
        ammo = savedit.ammo(savedit.section(data, money.SEC_INV))
    except Exception:
        ammo = []
    return {'file': name, 'inner': inner, 'subtitle': sfo.get('SUBTITLE', ''), 'revision': sfo.get('SAVEDATA_REVISION', b'').hex() if isinstance(sfo.get('SAVEDATA_REVISION'), bytes) else '',
            'dir': str(top), 'account': sfo['_account'], 'items': info['items'], 'ledger': info['ledger'], 'ammo': ammo,
            'size': len(data), 'sizeLimit': savedit.AUTOSAVE_MAX if name == savedit.AUTOSAVE_FILE else None,
            'savedAt': savetimes.from_params(sfo.get('PARAMS')), 'modified': False, 'changes': [], 'applied': None,
            'draftKey': drafts.key_for(name, data)}     # which save the page's unsaved edits belong to (drafts.py)


def draft_store():
    """The unsaved edits the page keeps here across a restart (drafts.py), in the data folder."""
    return drafts.Store(DATA / 'drafts')


def draft_keys():
    """The draftKeys of the saves open now: the only drafts the page may read or write."""
    with LOCK:
        return {s.get('draftKey') for s in STATE.get('slots') or [] if s.get('draftKey')}


# ---------------- detail data for the editor ----------------
CACHE = {}


def slot_by_file(name):
    return next((s for s in STATE['slots'] if s['file'] == name), None)


def slot_bytes(slot):
    return (Path(slot['dir']) / slot['inner']).read_bytes()


CACHE_BUILDING = {}                             # key -> the lock its one build holds (cached)
_MISSING = object()


def cached(key, fn):
    """fn() for this session, built once: the page asks for the same data from several places at once (four GET
    /api/items when Wardrobe and gear opened, each building it, 1.53.0), so a second request for a key being built
    waits for that build instead of starting its own."""
    k = (STATE['session'],) + key
    got = CACHE.get(k, _MISSING)
    if got is not _MISSING:
        return got
    with LOCK:
        building = CACHE_BUILDING.setdefault(k, threading.Lock())
    with building:
        try:
            got = CACHE.get(k, _MISSING)
            if got is _MISSING:
                got = CACHE[k] = fn()
        finally:
            with LOCK:
                CACHE_BUILDING.pop(k, None)
    return got


def is_ps5_session():
    """Whether the open save is a PS5 one (a console transfer or a PS5 file): recording optional tasks (sidemissions.py,
    experimental) is offered on PS5 saves only, the only platform it was tried on. False for Xbox Series, VIctory and
    Whiplash saves."""
    plat = STATE.get('platform')
    if not isinstance(plat, dict):
        return True
    return str(plat.get('source') or 'ps5').lower() == 'ps5'


def completion_readers(b, parts=None):
    """(key, reader) for every part of the Completion tab. The checklist comes last: run in order with parts = the dict
    the results go into, it checks each line against the other parts' items (itemsAgree) without reading them again."""
    import compendium, discovery, challenges, gyms, activities, checklist, tasks, gangs, robberies, fencing, activities2, hoops, vehicles_compendium, socialposts, storyfixes, sidemissions, hideoutwatches, heistprep
    import collectibles2 as collectibles
    readers = [('stunts', lambda: savedit.stunts(savedit.section(b, money.SEC_STAT))), ('compendium', lambda: compendium.read(b)),
               ('discovery', lambda: discovery.read(b)), ('challenges', lambda: challenges.read(b)), ('gyms', lambda: gyms.read(b)),
               ('activities', lambda: activities.read(b)), ('tasks', lambda: tasks.read(b)),
               ('gangs', lambda: gangs.read(b)), ('robberies', lambda: robberies.read(b)), ('fencing', lambda: fencing.read(b)),
               ('activities2', lambda: activities2.read(b)), ('hoops', lambda: hoops.read(b)), ('vehicles', lambda: vehicles_compendium.read(b)),
               ('collectibles', lambda: collectibles.read(b)), ('missedEvents', lambda: socialposts.read(b)), ('storyFixes', lambda: storyfixes.read(b)),
               ('hideoutWatches', lambda: hideoutwatches.read(b)), ('heistPrep', lambda: heistprep.read(b)),
               ('cheats', lambda: challenges.read_cheats(b))]
    if is_ps5_session():
        readers.append(('sidemissions', lambda: sidemissions.read(b)))
    readers.append(('checklist', lambda: checklist.read(b, parts=parts)))
    return readers


def completion_preview(slot, body):
    """The game's 100% checklist as it would be after these stat, gun, item, garage and Completion edits (guns, items and
    garage cars add to the compendium, which the checklist counts). Nothing is written."""
    import checklist
    c = body.get('completion') or {}
    if not isinstance(c, dict) or not isinstance(body.get('stats') or [], list) or not isinstance(body.get('guns') or {}, dict) \
            or not isinstance(body.get('items') or {}, dict) or not isinstance(body.get('garage') or {}, dict):
        raise ValueError('completion, guns, items and garage must be objects and stats a list')
    if c.get('sidemissions') and not is_ps5_session():
        return {'ok': False, 'failed': ['sidemissions'], 'detail': 'ps5_only'}
    edits = {'stats': body.get('stats') or [], 'completion': {k: c[k] for k in savedit.COMPLETION_KEYS if c.get(k)}}
    for part in ('guns', 'items', 'garage'):
        if body.get(part):
            edits[part] = body[part]
    b = slot_bytes(slot)
    try:
        nb, _ = savedit.apply(b, edits)
    except Exception as e:                      # find which parts fail on their own, so the page can say which
        failed = []
        for k, v in edits['completion'].items():
            try:
                savedit.apply(b, {'completion': {k: v}})
            except Exception:
                failed.append(k)
        for part in ('guns', 'items', 'garage'):
            if edits.get(part):
                try:
                    savedit.apply(b, {part: edits[part]})
                except Exception:
                    failed.append(part)
        if edits['stats']:
            try:
                savedit.apply(b, {'stats': edits['stats']})
            except Exception:
                failed.append('stats')
        return {'ok': False, 'failed': failed, 'detail': repr(e)[:200]}
    r = checklist.read(nb, items=False)
    return {'ok': True, 'overall': r['overall'],
            'lines': [{'key': l['key'], 'value': l.get('value'), 'of': l.get('of'), 'percent': l.get('percent'), 'done': l.get('done')} for l in r['lines']]}


def slot_featured(slot):
    return cached(('featured', slot['file']), lambda: savedit.featured(savedit.section(slot_bytes(slot), money.SEC_STAT)))


def varying_keys():
    """Stat keys whose value differs between the slots of this download (a sign the game actually uses them)."""
    def build():
        vals = {}
        for s in STATE['slots']:
            groups, _ = savedit.stat_rows(savedit.section(slot_bytes(s), money.SEC_STAT))
            for g, G in groups.items():
                for r in range(len(G['value'])):
                    vals.setdefault((g, G['base'][r], G['qual'][r], G['owner'][r]), set()).add(json.dumps(G['value'][r]))
        return {k for k, v in vals.items() if len(v) > 1}
    return cached(('varies',), build)


def slot_weapons(slot):
    return cached(('weapons', slot['file']), lambda: savedit.weapons(savedit.section(slot_bytes(slot), money.SEC_INV)))


def slot_guns(slot):
    """The guns each character can be given (guns.py), or None with the reason when the save can't show them."""
    def build():
        import guns
        try:
            return guns.read(slot_bytes(slot)), None
        except Exception as e:                  # a save this can't read leaves the rest of the Ammo tab working
            return None, repr(e)[:200]
    return cached(('guns', slot['file']), build)


def slot_consumables(slot):
    """Each character's consumables and the most it carries (consumables.py), or None with the reason when the save
    can't show them, for the Ammo tab."""
    def build():
        import consumables
        try:
            return consumables.read(slot_bytes(slot)), None
        except Exception as e:                  # a save this can't read leaves the rest of the Ammo tab working
            return None, repr(e)[:200]
    return cached(('consumables', slot['file']), build)


def slot_missing_ammo(slot):
    """Ordinary ammo types each character doesn't carry yet (ammo.py, experimental), or None with the reason when the
    save can't show them, for the Ammo tab."""
    def build():
        import ammo as ammo_add
        try:
            return ammo_add.read(slot_bytes(slot)), None
        except Exception as e:                  # a save this can't read leaves the rest of the Ammo tab working
            return None, repr(e)[:200]
    return cached(('missingAmmo', slot['file']), build)


def slot_items(slot):
    """What each character has of the item catalogue (items.py), for the Wardrobe and gear section, and the saved outfits
    each can be given (outfits.py, its Saved outfits part: None with the reason in errors when this save can't show them)."""
    def build():
        import items
        b = slot_bytes(slot)
        out = items.read(b)
        out['sizeLimit'] = slot.get('sizeLimit')
        out['removable'] = items.removable_status(b)       # shop cosmetics (hair, make-up, tattoos) the Remove button can take out
        try:                                    # 1.52.0: why the salon may be stuck (Show details under the Remove button)
            out['salonReport'] = items.salon_report(b)
        except Exception:
            out['salonReport'] = {'problem': 'items_layout', 'characters': {}}
        try:                                    # owned garments Remove owned clothing can take out (removeclothes.py, issue #129)
            import removeclothes
            out['removableClothing'] = removeclothes.status(b)
        except Exception as e:                  # a save this can't read leaves the rest of the section working
            out['removableClothing'] = {'lucia': {'problem': 'items_layout'}, 'jason': {'problem': 'items_layout'}}
        import weaponunlocks
        out['variantStates'] = weaponunlocks.status(b)     # owned weapon variants the locker won't equip yet (fixVariants)
        try:
            import outfits
            out['outfits'], out['errors'] = outfits.read(b), {}
        except Exception as e:                  # a save this can't read leaves the rest of the section working
            out['outfits'], out['errors'] = None, {'outfits': repr(e)[:200]}
        try:                                    # an inventory that breaks a rule: what is wrong and what can be repaired
            import invrepair
            out['invRepair'] = invrepair.read(b)
        except Exception as e:                  # a save this can't read leaves the rest of the section working
            out['invRepair'] = None
            out['errors']['invRepair'] = repr(e)[:200]
        try:                                    # Lucia's story hairstyle now and the ones on offer (storyhair.py)
            import storyhair
            out['storyHair'] = storyhair.read(b)
        except Exception as e:                  # a save this can't read leaves the rest of the section working
            out['storyHair'] = None
            out['errors']['storyHair'] = repr(e)[:200]
        try:                                    # the parlours' tattoos, and which ones each character has (tattoos.py)
            import tattoos
            out['tattoos'] = tattoos.read(b)
        except Exception as e:                  # a save this can't read leaves the rest of the section working
            out['tattoos'] = None
            out['errors']['tattoos'] = repr(e)[:200]
        try:                                    # the Barber: hair, colours, beards, brows and lashes now and on offer (barber.py)
            import barber
            out['barber'] = barber.read(b)
        except Exception as e:                  # a save this can't read leaves the rest of the section working
            out['barber'] = None
            out['errors']['barber'] = repr(e)[:200]
        return out
    return cached(('items', slot['file']), build)


def slot_garage(slot):
    """The Garage section's data for one save (garage.read): its vehicles, garages and spots, every property, the model
    catalogue and the budgets, with the Autosave's size limit."""
    def build():
        import garage
        out = garage.read(slot_bytes(slot))
        out['sizeLimit'] = slot.get('sizeLimit')
        return json.dumps(out, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    return cached(('garage', slot['file']), build)


ITEM_CATALOG = {}


def item_catalog():
    """The item catalogue as JSON bytes, built once."""
    if 'b' not in ITEM_CATALOG:
        import items
        ITEM_CATALOG['b'] = json.dumps(items.catalog(), ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    return ITEM_CATALOG['b']


def garment_catalog():
    """The clothing catalogue (garments.py, read only: names, categories, outfits, links) as JSON bytes, built once."""
    if 'g' not in ITEM_CATALOG:
        import garments
        ITEM_CATALOG['g'] = json.dumps(garments.build(), ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    return ITEM_CATALOG['g']


def garment_names(lang):
    """The wardrobe's garment names in one of the page's languages (garmentnames_i18n.py, display only) as JSON bytes,
    built once per language: {"lang", "names": {item hash: name}, "types": {type token: word}, "gameText": whether the
    game ships text in it}. An unknown language (or English) answers empty maps."""
    key = 'n:' + lang
    if key not in ITEM_CATALOG:
        import garmentnames_i18n as N
        known = lang in N.LANGS
        ITEM_CATALOG[key] = json.dumps({'lang': lang if known else 'en', 'names': N.names(lang), 'types': N.types(lang),
                                        'gameText': bool(N.LANGS.get(lang))}, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    return ITEM_CATALOG[key]


OUTFIT_ART_EXTS = {'.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg'}
OUTFIT_ART_ORDER = {'.webp': 0, '.png': 1, '.jpg': 2, '.jpeg': 3}
OUTFIT_ART_MAX = 16 * 1024 * 1024
_OUTFIT_ART_NAME = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._ -]{0,95}\.(?:webp|png|jpe?g)$', re.IGNORECASE)
_OUTFIT_ART_KEY = re.compile(r'^[a-z0-9][a-z0-9-]{0,63}$')


def _sniff_image_ext(data):
    """Identify PNG, JPEG or WebP from magic bytes, or None."""
    if not data or len(data) < 12:
        return None
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        return '.png'
    if data.startswith(b'\xff\xd8\xff'):
        return '.jpg'
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return '.webp'
    return None


def outfit_art_save(key, data):
    """Save one validated user screenshot into <DATA>/outfit-art/<key>.<ext> and return the updated manifest."""
    clean = (key or '').strip().lower()
    if not _OUTFIT_ART_KEY.fullmatch(clean):
        raise Fail('bad_request')
    if not data or len(data) > OUTFIT_ART_MAX:
        raise Fail('bad_request')
    ext = _sniff_image_ext(data)
    if not ext:
        raise Fail('bad_image')
    folder = DATA / 'outfit-art'
    folder.mkdir(parents=True, exist_ok=True)
    target = (folder / f'{clean}{ext}').resolve()
    if folder.resolve() not in target.parents:
        raise Fail('bad_request')
    for old_ext in OUTFIT_ART_EXTS:
        old = (folder / f'{clean}{old_ext}').resolve()
        if folder.resolve() in old.parents and old != target:
            old.unlink(missing_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix='.tmp-art-', dir=str(folder))
    try:
        with os.fdopen(fd, 'wb') as out:
            out.write(data)
        os.replace(tmp_name, target)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    return outfit_art_manifest()


def outfit_art_remove(key):
    """Delete any user-uploaded screenshot for <key> in <DATA>/outfit-art/ and return the updated manifest."""
    clean = (key or '').strip().lower()
    if not _OUTFIT_ART_KEY.fullmatch(clean):
        raise Fail('bad_request')
    folder = DATA / 'outfit-art'
    if folder.is_dir():
        root = folder.resolve()
        for ext in OUTFIT_ART_EXTS:
            p = (folder / f'{clean}{ext}').resolve()
            if root in p.parents and p.is_file():
                p.unlink(missing_ok=True)
    return outfit_art_manifest()


def outfit_art_manifest():
    """Local user-supplied outfit screenshots in ui/art/outfits/ or <DATA>/outfit-art/ (read only: stem -> URL)."""
    items = {}
    sources = ((UI / 'art' / 'outfits', 'art/outfits/'), (DATA / 'outfit-art', '/api/outfit-art/'))
    for folder, prefix in sources:
        if not folder.is_dir():
            continue
        found = {}
        try:
            entries = sorted(folder.iterdir(), key=lambda p: (OUTFIT_ART_ORDER.get(p.suffix.lower(), 9), p.name.lower()))
        except OSError:
            continue
        for f in entries:
            if not f.is_file() or not _OUTFIT_ART_NAME.fullmatch(f.name):
                continue
            ext = f.suffix.lower()
            if ext not in OUTFIT_ART_EXTS:
                continue
            try:
                st = f.stat()
            except OSError:
                continue
            if st.st_size <= 0 or st.st_size > OUTFIT_ART_MAX:
                continue
            stem = f.stem.lower()
            if stem not in found:
                found[stem] = f'{prefix}{quote(f.name)}?m={int(st.st_mtime)}'
        items.update(found)
    return {'items': items}


def outfit_art_file(name):
    """Serve one validated image file from <DATA>/outfit-art/, or None if missing or invalid."""
    clean = unquote(name or '')
    if not _OUTFIT_ART_NAME.fullmatch(clean):
        return None
    ext = Path(clean).suffix.lower()
    ctype = OUTFIT_ART_EXTS.get(ext)
    if not ctype:
        return None
    folder = (DATA / 'outfit-art').resolve()
    if not folder.is_dir():
        return None
    target = (folder / clean).resolve()
    if folder not in target.parents or not target.is_file():
        return None
    try:
        st = target.stat()
        if st.st_size <= 0 or st.st_size > OUTFIT_ART_MAX:
            return None
        data = target.read_bytes()
    except OSError:
        return None
    if OUTFIT_ART_EXTS.get(_sniff_image_ext(data) or '') != ctype:     # a file dropped in by hand that isn't the image its name says
        return None
    return data, ctype


def slot_detail(slot):
    guns, err = slot_guns(slot)
    cons, cerr = slot_consumables(slot)
    mammo, merr = slot_missing_ammo(slot)
    errors = {k: v for k, v in (('guns', err), ('consumables', cerr), ('missingAmmo', merr)) if v}
    return {'file': slot['file'], 'featured': slot_featured(slot), 'ammo': slot.get('ammo') or [], 'weapons': slot_weapons(slot),
            'guns': guns, 'consumables': cons, 'missingAmmo': mammo, 'errors': errors, 'applied': slot.get('applied'), 'modified': slot['modified']}


def slot_stats(slot):
    def build():
        t = savedit.stats_table(savedit.section(slot_bytes(slot), money.SEC_STAT))
        vk = varying_keys()
        for G in t['groups']:
            G['varies'] = [r for r in range(len(G['value'])) if (G['key'], G['base'][r], G['qual'][r], G['owner'][r]) in vk]
        return json.dumps(t, ensure_ascii=False).encode('utf-8')
    return cached(('stats', slot['file']), build)


def _completion_label(x):
    """A readable line for a Completion feature's log entry that has no label of its own."""
    if x.get('gym'):
        return 'Gym membership added'
    if x.get('title') or x.get('category') and x.get('n'):
        return 'Challenge completed: ' + str(x.get('category', '')).capitalize()
    if 'added' in x and x.get('group'):
        return 'Compendium: %s added' % x['group']
    if x.get('step') == 'compendium_vehicles':                 # the Completion tab's vehicles, or garage cars it lacked
        return 'Vehicle compendium'
    if 'score' in str(x.get('step', '')):
        return 'Challenge progress kept in step'
    return str(x.get('category') or x.get('feature') or 'Change')


def summarize(plog):
    out = []
    overall = None
    for x in plog:
        w = x.get('what')
        if w == 'money':
            out.append({'kind': x.get('kind'), 'from': x.get('from'), 'to': x.get('to')})
        elif w == 'ammo':
            out.append({'kind': 'ammo', 'label': '%s (%s)' % (x.get('label') or x['type'] + ' ammo', 'Lucia' if x['inv'] == 0 else 'Jason'),
                        'from': x['from'], 'to': x['to']})
        elif w in ('world', 'raw', 'completion', 'guns', 'items', 'consumables', 'missing_ammo', 'outfits', 'equip', 'garage', 'storyhair', 'tattoos', 'barber'):
            label = str(x.get('label') or _completion_label(x))
            if w == 'completion' and x.get('step') == 'stat' and label in ('100% completion (overall figure)', '100% completion'):
                # The feature modules and the final checklist refresh use different labels for the same figure.
                if overall is None:
                    overall = {'kind': 'stat', 'label': label, 'from': x['from'], 'to': x['to']}
                    out.append(overall)
                else:
                    overall['to'] = x['to']
                continue
            same = next((c for c in out if c.get('kind') == 'stat' and c['label'] == label), None)
            if same and w == 'completion':
                same['count'] = same.get('count', 1) + 1
            else:
                to = x.get('to', ('%s added' % x['added']) if 'added' in x else 'done')
                out.append({'kind': 'stat', 'label': label, 'from': x.get('from', ''), 'to': to})
        elif w == 'stat':
            label = x.get('label') or 'Stat'
            same = next((c for c in out if c.get('kind') == 'stat' and c['label'] == label), None)
            if same:                                   # bulk edits (such as every stunt) collapse into one line
                same['count'] = same.get('count', 1) + 1
            else:
                out.append({'kind': 'stat', 'label': label, 'from': x['from'], 'to': x['to']})
    return out


RESTORE_HOURS = float(os.environ.get('SAVEGARAGE_RESTORE_HOURS', 6))


def restorable(made, snapshot):
    """Whether the automatic restore after a restart may pick up a download (snapshot), or a recovery made from it: made,
    when it was downloaded or recovered (Unix time), at most RESTORE_HOURS ago and not later than now (a clock that went
    back); not sent back since; not an earlier download used again (reused-from.txt, pull request #33)."""
    return (0 <= time.time() - made <= RESTORE_HOURS * 3600 and not (snapshot / 'uploaded').exists()
            and not (snapshot / 'reused-from.txt').exists())


# What a save's edits were and what they changed (its "changes", which the Send step lists) are kept next to it in the
# session's mod/ folder when they are saved, so both are there again after a restart; restoring the save removes them.
SAVED_EDITS = ('.edits.json', '.changes.json')
SAVED_EDIT_DATE = '.edited-at.txt'


def saved_edits(sess, name):
    """(applied, changes) kept for the save name in sess/mod: None and [] for one that isn't there or can't be read."""
    def kept(suffix, kind):
        try:
            v = json.loads((sess / 'mod' / (name + suffix)).read_text('utf-8'))
        except (OSError, ValueError):
            return None
        return v if isinstance(v, kind) else None
    return kept(SAVED_EDITS[0], dict), kept(SAVED_EDITS[1], list) or []


def saved_edit_date(sess, name):
    """The timestamp of a successfully imported edit, independent of a later encryption attempt's workspace."""
    try:
        return savetimes.checked((sess / 'mod' / (name + SAVED_EDIT_DATE)).read_text('ascii').strip())
    except (OSError, UnicodeError):
        return None


def title_copy(title_id, several=False):
    """Which GTA VI copy a download's saves are from: {'title': its title ID, 'region': the store region if Save Garage
    has seen it, else None, 'several': True when the console has GTA VI saves under more than one title ID}."""
    return {'title': title_id, 'region': gtatitles.region_of(gtatitles.SEEN.get(title_id)), 'several': bool(several)}


# ---------------------------------------------------------------- a download (Garlic SaveMgr)
# A console mounts one save image at a time, so a download mounts each GTA VI save of the account in turn, takes its
# decrypted folder (the game's own container file inside it), decodes the container to its JSAV (xboxsave.py, with the
# key file) and keeps both: dec/<image>/ holds the folder with the JSAV in place of the container file, orig/<image>
# holds the container exactly as the console sent it. session.json says which console save each image was, so a send-back
# mounts that save and writes its edited container back.
SESSION_FILE = 'session.json'


def session_meta(sess):
    """A download's session.json: {'url', 'host', 'titleId', 'uid', 'userName', 'several', 'saves': [{'idx', 'image',
    'inner'}]}. None when there is none."""
    try:
        got = json.loads((Path(sess) / SESSION_FILE).read_text('utf-8'))
    except (OSError, ValueError):
        return None
    return got if isinstance(got, dict) and isinstance(got.get('saves'), list) else None


def write_session(sess, meta):
    (Path(sess) / SESSION_FILE).write_text(json.dumps(meta, indent=1), 'utf-8')


def gta_saves(console, title_id=None, uid=None):
    """The console's GTA VI saves of one account (and one GTA VI copy), as its /api/saves lists them, with their index in
    that list: [{'idx', 'image', 'inner', 'titleId', 'uid'}]. sdimg_sce_bu_ backups and USB copies are left out."""
    out = []
    for idx, save in enumerate(console.saves()):
        if save['type'] != 'ps5' or save['backup'] or save['usb'] or save['title_id'] not in GTA_TITLES:
            continue
        m = re.fullmatch(r'(?i)(sdimg_(?:SAVEDATASARC[0-9]{4}|sce_sdmemory))', save['save_name'])
        if not m:
            continue
        if title_id is not None and save['title_id'] != title_id:
            continue
        if uid is not None and save['uid'] != uid:
            continue
        image = m.group(1)
        out.append({'idx': idx, 'image': image, 'inner': inner_name(image), 'titleId': save['title_id'],
                    'uid': save['uid'], 'title': save.get('title_name')})
    out.sort(key=lambda x: (x['inner'] == 'memory.dat', x['image']))
    return out


def account_choices(saves, users):
    """The accounts (and GTA VI copies) the console has a save for, as the Download step offers them: [{'id', 'name',
    'title', 'count'}], one per account and title ID."""
    names = {u['id']: u['name'] for u in users}
    seen = {}
    for s in saves:
        key = (s['uid'], s['titleId'])
        seen.setdefault(key, {'id': s['uid'], 'name': names.get(s['uid']) or s['uid'], 'title': s['titleId'], 'count': 0})
        seen[key]['count'] += 1
    return sorted(seen.values(), key=lambda a: (a['name'].lower(), a['title']))


def job_download():
    """Mount each GTA VI save of the account and GTA VI copy chosen (job.accounts) and read it: the download. Garlic SaveMgr
    hands over the mounted save's decrypted folder; Save Garage decodes the game's container with the key file. Saves the
    console can't show (empty, or a container that doesn't check out) are left out as `skipped`."""
    console = console_client()
    save_keys()                                  # refused now, before anything is mounted, without the key file
    saves_all = gta_saves(console)
    if not saves_all:
        raise Fail('no_gta_save')
    with LOCK:
        picked, choice = JOB.get('accounts') or [], CHOICE['account']
    if picked and choice:
        chosen = next((a for a in picked if a['id'] == choice.get('id') and a['title'] == choice.get('title')), None)
        if chosen is None:
            raise Fail('download_failed', 'the chosen account is not on the console')
        saves = [s for s in saves_all if s['uid'] == chosen['id'] and s['titleId'] == chosen['title']]
        uid, title, uname = chosen['id'], chosen['title'], chosen.get('name') or chosen['id']
        users = STATE.get('users') or []
        several = len({s['titleId'] for s in saves_all}) > 1
    else:
        accounts = account_choices(saves_all, STATE.get('users') or [])
        if len(accounts) > 1:
            with LOCK:
                JOB['accounts'] = accounts
                CHOICE['account'] = None
            stage('choose_account', accounts=accounts)
            CHOICE['event'].clear()
            if not CHOICE['event'].wait(600):
                raise Fail('download_failed', 'cancelled while choosing the account')
            return job_download()
        uid, title, uname = accounts[0]['id'], accounts[0]['title'], accounts[0]['name']
        saves = saves_all
        users = STATE.get('users') or []
        several = False
    if not saves:
        raise Fail('no_gta_save')
    stamp = time.time()
    while True:
        sess = console_dir() / 'sessions' / time.strftime('%Y%m%d-%H%M%S', time.localtime(stamp))
        try:
            sess.mkdir(parents=True)
            break
        except FileExistsError:
            stamp += 1
    (sess / 'dec').mkdir()
    (sess / 'orig').mkdir()
    (sess / 'mod').mkdir()
    slots, skipped, kept = [], [], []
    hashes, sizes = {}, {}
    for n, s in enumerate(saves, 1):
        stage('downloading', slotIndex=n, slotCount=len(saves))
        log('Reading %s from the console…' % s['inner'])
        try:
            console.mount(s['idx'])
            try:
                zip_bytes = console.download()
            finally:
                try:
                    console.unmount()
                except garlicmgr.GarlicMgrError as e:
                    log('The console did not unmount cleanly: %s' % e.detail)
            slot = load_slot(sess, s['image'], zip_bytes)
        except Unreadable as u:
            if u.why == 'empty':
                log('%s: left out, the game hasn\'t saved anything in it yet' % s['image'])
            else:
                log('%s: left out, it can\'t be read (%s)' % (s['image'], u))
            skipped.append(skipped_slot(sess, s['image'], u.why))
            continue
        except garlicmgr.GarlicMgrError as e:
            raise Fail(e.code, '%s: %s' % (s['inner'], e.detail))
        if slot.get('container'):
            (sess / 'orig' / s['image']).write_bytes(slot['container'])
            hashes[s['image']] = backup_digest(sess / 'orig' / s['image'])
            sizes[s['image']] = len(slot['container'])
            slot.pop('container', None)             # the bytes go in orig/; the state stays JSON
        slots.append(slot)
        kept.append({'idx': s['idx'], 'image': s['image'], 'inner': s['inner']})
    if not slots:
        whys = {s['why'] for s in skipped}
        raise Fail('story_slots_empty' if whys == {'empty'} else 'decrypt_failed',
                   ', '.join(s['file'] for s in skipped))
    (sess / 'orig' / 'hashes.json').write_text(json.dumps(hashes), 'utf-8')
    (sess / 'orig' / 'sizes.json').write_text(json.dumps(sizes), 'utf-8')
    write_session(sess, {'url': STATE['console']['url'], 'host': STATE['console'].get('host'), 'titleId': title,
                         'uid': uid, 'userName': uname, 'several': several, 'created': int(time.time()), 'saves': kept})
    slots.sort(key=lambda x: x['file'])
    with LOCK:
        STATE.update(selectionId=secrets.token_hex(12), session=str(sess), user={'id': uid, 'name': uname},
                     entryId=title, title=title, slots=slots, skipped=skipped, users=users, readyToUpload=False,
                     fileCount=len(kept), titleCopy=title_copy(title, several), reuseSummary=None)
        STATE['consoleStatus'] = 'ready'
    remember_recovery(None)
    stage('ready')


def choose_account(owner, title=None):
    """Called when the player picks the account (and GTA VI copy) on the Download step; unblocks job_download."""
    with LOCK:
        if JOB['status'] != 'running' or JOB['stage'] != 'choose_account':
            raise Fail('bad_request')
        found = [a for a in JOB['accounts'] or [] if str(a.get('id')).lower() == str(owner or '').lower()
                 and (title is None or a.get('title') == title)]
        if len(found) != 1:
            raise Fail('bad_request')
        CHOICE['account'] = {'id': str(found[0]['id']), 'title': found[0].get('title'), 'name': found[0].get('name')}
    CHOICE['event'].set()


def restore_session(selected_session=None):
    """After a restart, pick up the latest download (or the recovery made from one that was in use: active-recovery.txt),
    so the page shows the saves again without reading the console. Reads local files only. That automatic restore skips
    what restorable() rules out: the player may have saved new progress since; a recovery's window starts when it was
    made. selected_session: a download ("YYYYMMDD-HHMMSS") or a recovery ("YYYYMMDD-HHMMSS/<id>") the player picked,
    opened whatever its age (the page warns about older and already sent downloads). True once a session is restored."""
    sessions = sorted(p for p in (console_dir() / 'sessions').glob('*') if p.is_dir() and re.fullmatch(r'[0-9]{8}-[0-9]{6}', p.name))
    recovery = None
    automatic = not selected_session
    if selected_session and '/' in selected_session:
        recovery = resolve_recovery(selected_session, snapshot_history())
        if not recovery:
            return
        selected_session = source_snapshot(recovery).name
    elif not selected_session:
        recovery = resolve_recovery(active_recovery(), snapshot_history())
        if recovery and not restorable(recovery_made(recovery), source_snapshot(recovery)):
            recovery = None                     # too old, sent back or from a reused download: the latest download decides
        if recovery:
            selected_session = source_snapshot(recovery).name
    if selected_session:
        sessions = [s for s in sessions if s.name == selected_session]
    if not sessions:
        return
    sess = sessions[-1]
    try:
        made = time.mktime(time.strptime(sess.name, '%Y%m%d-%H%M%S'))
    except ValueError:
        return
    if automatic and not recovery and not restorable(made, sess):
        return
    if recovery:
        sess = recovery
    meta = session_meta(sess)
    if not meta:
        return
    slots, skipped = [], []
    for s in meta['saves']:
        image = s.get('image')
        top = sess / 'dec' / image
        if not isinstance(image, str) or not top.is_dir():
            continue
        why = 'empty' if empty_copy(image, top) else None
        if not why:
            try:
                slot = read_slot(image, top)
            except Exception:
                why = 'layout'
        if why:                                 # left out when it was downloaded, as job_download does
            skipped.append(skipped_slot(sess, image, why))
            continue
        orig = sess / 'orig' / image
        slot['modified'] = _slot_modified(sess, image, orig)
        slot['recovered'] = (sess / 'before-recovery' / image).is_file()
        slot['modified'] |= slot['recovered']
        if slot['modified']:                    # edits saved before a restart, and what they changed
            slot['applied'], slot['changes'] = saved_edits(sess, image)
            slot['editedAt'] = saved_edit_date(sess, image)
        slots.append(slot)
    if not slots:
        return
    with LOCK:
        STATE.update(selectionId=secrets.token_hex(12), session=str(sess),
                     user={'id': meta.get('uid'), 'name': meta.get('userName') or meta.get('uid')},
                     entryId=meta.get('titleId'), title=meta.get('titleId'), slots=slots, skipped=skipped,
                     users=STATE.get('users') or [], readyToUpload=any(s['modified'] for s in slots),
                     fileCount=len(meta['saves']), reuseSummary=None,
                     titleCopy=title_copy(meta.get('titleId'), meta.get('several')))
    if selected_session:
        remember_recovery(recovery)
    log('restored session ' + sess.name)
    return True


def _slot_modified(sess, image, orig):
    """Whether the save of a download holds edits saved for it: its JSAV differs from the container that was downloaded,
    decoded again with the key file (a packed save always differs byte-wise from the game's)."""
    file = sess / 'dec' / image / inner_name(image)
    if not file.is_file():
        return False
    try:
        if not orig.is_file():
            return True                     # an edited save whose container wasn't kept: treat as edited
        jsav, _ = decode_container(image, orig.read_bytes())
        return jsav != file.read_bytes()
    except (OSError, Unreadable, Fail):
        return True


def pause(seconds):
    """Wait before a try, with the seconds left in job.wait for the page. True when Cancel ended it."""
    end = time.monotonic() + seconds
    try:
        while True:
            left = end - time.monotonic()
            if left <= 0:
                return False
            with LOCK:
                JOB['wait'] = math.ceil(left)
            if CANCEL.wait(min(1.0, left)):
                return True
    finally:
        with LOCK:
            JOB['wait'] = None


def patch_edits(body):
    """The edits of a /api/patch body (or one item of /api/patch-many) in the form savedit.apply takes; ValueError for a
    malformed one."""
    if not isinstance(body, dict):
        raise ValueError('edits must be an object')
    edits = {'money': body.get('money', body.get('changes')) or [], 'ammo': body.get('ammo') or [], 'stats': body.get('stats') or []}
    if not all(isinstance(v, list) for v in edits.values()):
        raise ValueError('edits must be lists')
    if any(isinstance(c, dict) and not isinstance(c.get('stacks', False), bool) for c in edits['money']):
        raise ValueError('stacks must be true or false')    # the bank's opt-in to its extra 85,000 stacks
    if any(isinstance(c, dict) and not isinstance(c.get('repair', False), bool) for c in edits['money']):
        raise ValueError('repair must be true or false')    # the BuckMe limit fix (issue #19)
    if body.get('completion'):
        c = body['completion']
        if not isinstance(c, dict):
            raise ValueError('completion must be an object')
        edits['completion'] = {k: c[k] for k in savedit.COMPLETION_KEYS if c.get(k)}
    if body.get('guns'):
        if not isinstance(body['guns'], dict):
            raise ValueError('guns must be an object')
        edits['guns'] = body['guns']
    if body.get('items'):
        if not isinstance(body['items'], dict):
            raise ValueError('items must be an object')
        edits['items'] = body['items']
    if body.get('removeItems'):                 # take out the shop cosmetics that break the hair/make-up/tattoo shops (items.remove)
        if not isinstance(body['removeItems'], dict):
            raise ValueError('removeItems must be an object')
        edits['removeItems'] = body['removeItems']
    if body.get('removeClothing'):              # take owned garments back out of the wardrobe (removeclothes.py, issue #129)
        if not isinstance(body['removeClothing'], dict):
            raise ValueError('removeClothing must be an object')
        edits['removeClothing'] = body['removeClothing']
    if body.get('fixVariants') is not None:     # owned weapon variants made equippable (weaponunlocks.py)
        if body['fixVariants'] is not True and body['fixVariants'] is not False:
            raise ValueError('fixVariants must be true or false')
        if body['fixVariants']:
            edits['fixVariants'] = True
    if body.get('consumables'):                 # the Ammo tab's consumables, to the most a character carries (consumables.py)
        if not isinstance(body['consumables'], dict):
            raise ValueError('consumables must be an object')
        edits['consumables'] = body['consumables']
    if body.get('missingAmmo'):                 # missing ordinary ammo types, at a full load (ammo.py, experimental)
        if not isinstance(body['missingAmmo'], dict):
            raise ValueError('missingAmmo must be an object')
        edits['missingAmmo'] = body['missingAmmo']
    if body.get('outfits'):                     # the Wardrobe's saved outfits, into empty outfit slots (outfits.py, experimental)
        if not isinstance(body['outfits'], dict):
            raise ValueError('outfits must be an object')
        edits['outfits'] = body['outfits']
    if body.get('outfitEditor'):                # the Custom Outfit Editor's saved-outfit slots (outfiteditor.py, experimental)
        if not isinstance(body['outfitEditor'], dict):
            raise ValueError('outfitEditor must be an object')
        edits['outfitEditor'] = body['outfitEditor']
    if body.get('equip'):                       # equip/unequip an item by hash (equip.py, experimental)
        if not isinstance(body['equip'], dict):
            raise ValueError('equip must be an object')
        edits['equip'] = body['equip']
    if body.get('fixInventory'):                # a character's inventory repaired (invrepair.py, experimental)
        if not isinstance(body['fixInventory'], dict):
            raise ValueError('fixInventory must be an object')
        edits['fixInventory'] = body['fixInventory']
    if body.get('storyHair'):                   # Lucia's story hairstyle and colour (storyhair.py)
        if not isinstance(body['storyHair'], dict):
            raise ValueError('storyHair must be an object')
        edits['storyHair'] = body['storyHair']
    if body.get('tattoos'):                     # the parlours' tattoos, added or taken off (tattoos.py, 1.55.0)
        if not isinstance(body['tattoos'], dict):
            raise ValueError('tattoos must be an object')
        edits['tattoos'] = body['tattoos']
    if body.get('barber'):                      # the Barber: hair, colours, beards, brows and lashes (barber.py, experimental)
        if not isinstance(body['barber'], dict):
            raise ValueError('barber must be an object')
        edits['barber'] = body['barber']
    if body.get('garage'):                      # the Garage section's cars and properties (garage.py)
        if not isinstance(body['garage'], dict):
            raise ValueError('garage must be an object')
        edits['garage'] = body['garage']
    if body.get('raw'):
        if not isinstance(body['raw'], list):
            raise ValueError('raw must be a list')
        edits['raw'] = body['raw']
    if body.get('world'):
        if not isinstance(body['world'], dict):
            raise ValueError('world must be an object')
        edits['world'] = {k: body['world'][k] for k in WORLD_KEYS if body['world'].get(k) is not None}
    return edits


# Saves encrypted at the same time by "Save edits to all saves" (1.51.0). Each encrypt waits in GarlicSaves' queue, so
# one after the other a batch waited for the queue once per save; two at a time it waits about half as long. The
# backup service still gets one request at a time (garlic.FailoverGarlic's gate). The saves are still imported, and
# their outcome decided, in order. 1.53.0: a save's encrypt starts as soon as its edits are applied, while the next
# saves' edits are applied, instead of after all of them.
def job_patch_many(items):
    """Several saves' edits in one job (issue #27). A save whose edits change nothing is passed over. An Autosave that
    would get too big (save_autosave_too_big) is passed over too: the other saves are still saved, and the job ends with
    that refusal, naming the Autosave. Any other refusal stops the job there, and the saves before it stay saved."""
    if len(items) == 1:
        return _patch_one_of_many(items)
    done, too_big, failure = [], None, None

    def where(e, n, slot_file):
        return Fail(e.code, (e.detail + ' ' if e.detail else '') + '(save %d of %d: %s)' % (n, len(items), slot_file),
                    e.part, e.field, slot_file)
    for n, (slot_file, edits) in enumerate(items, 1):
        stage('patching', slotFile=slot_file, slotIndex=n, slotCount=len(items))
        try:
            ready = patch_prepare(slot_file, edits)
        except Fail as e:
            if e.code == 'no_change':
                continue
            if e.code == 'save_autosave_too_big':
                log('The Autosave would get too big, so its edits were not saved; the other saves go on.')
                too_big = where(e, n, slot_file)
                continue
            failure = where(e, n, slot_file)
            break
        if ready is None:                        # kept on this computer (a local file): nothing to pack
            done.append(slot_file)
            continue
        try:
            patch_finish(ready)
            done.append(slot_file)
        except Fail as e:
            failure = where(e, n, slot_file)
            break
    if failure is not None:
        raise failure
    if too_big:                                  # slotCount stays: the page says the Autosave's part of several saves didn't fit
        stage('ready_to_upload' if done else 'patching', slotFile=None, slotIndex=None)
        raise too_big
    if not done:
        raise Fail('no_change')
    stage('ready_to_upload', slotFile=None, slotIndex=None, slotCount=None)


def _patch_one_of_many(items):
    """job_patch_many for one save: its edits applied and packed as Save edits does it."""
    (slot_file, edits), = items
    stage('patching', slotFile=slot_file, slotIndex=1, slotCount=1)
    try:
        ready = patch_prepare(slot_file, edits)
    except Fail as e:
        if e.code == 'no_change':
            raise Fail('no_change')
        raise Fail(e.code, (e.detail + ' ' if e.detail else '') + '(save 1 of 1: %s)' % slot_file, e.part, e.field, slot_file)
    if ready is not None:
        try:
            patch_finish(ready)
        except Fail as e:
            raise Fail(e.code, (e.detail + ' ' if e.detail else '') + '(save 1 of 1: %s)' % slot_file, e.part, e.field, slot_file)
    stage('ready_to_upload', slotFile=None, slotIndex=None, slotCount=None)


def job_patch(slot_file, edits):
    """edits: what savedit.apply takes, always applied to the original save. An Autosave whose memory.dat would pass
    savedit.AUTOSAVE_MAX is refused (save_autosave_too_big), whatever the edits are."""
    ready = patch_prepare(slot_file, edits)
    if ready is None:
        return
    patch_finish(ready)
    stage('ready_to_upload')


def patch_prepare(slot_file, edits):
    """A save's edits applied in its mod/ copy, ready to pack: {'slot', 'mod', 'edits', 'plog'}; None when the session
    keeps edits on this computer (a local file: saved already, stage local_saved)."""
    sess = Path(STATE['session'])
    slot = slot_by_file(slot_file)
    if not slot:
        raise Fail('bad_slot')
    if (edits.get('completion') or {}).get('sidemissions') and not is_ps5_session():
        raise Fail('save_ps5_only', 'recording optional tasks is offered on PS5 saves only')
    stage('patching')
    src = Path(slot['dir']) / slot['inner']
    try:
        data, plog = savedit.apply(src.read_bytes(), edits)
    except money.SaveError as e:                     # its detail, when it has one, names the item it was about; a
        # bad_request's names the part of the edit and the field (savedit.named), its part goes to the page too
        raise Fail('save_' + str(e), str(getattr(e, 'detail', '') or ''),
                   getattr(e, 'part', None), getattr(e, 'field', None))
    for x in plog:                                   # picks left out (a saved outfit no longer offered): in the job's log too
        if x.get('skippedPicks'):
            log('Skipped: %s' % x['label'])
    if not plog:
        raise Fail('no_change')
    if slot['file'] == savedit.AUTOSAVE_FILE and len(data) > savedit.AUTOSAVE_MAX:
        # the Autosave goes back into a fixed 2 MiB memory.dat; past this it may not fit its file
        raise Fail('save_autosave_too_big', '%d bytes, at most %d' % (len(data), savedit.AUTOSAVE_MAX), slot=slot['file'])
    if STATE.get('localEdit'):
        folder = sess / 'edited'
        folder.mkdir(exist_ok=True)
        tmp = folder / 'pending.tmp'
        # The editor can shrink a JSON section while preserving the old file length.
        # Export the meaningful bytes, then the zero bytes the game writes after them (money.jsav_padding; padding
        # only to 16 bytes left none when the JSON ended on a 16-byte boundary). The size guard above has measured
        # at least this much.
        data = money.repad(data)
        tmp.write_bytes(data)
        os.replace(tmp, folder / slot['inner'])
        with LOCK:
            slot.update(modified=True, applied=edits, changes=summarize(plog))
        stage('local_saved')
        return None
    mod = sess / 'mod' / Path(slot['dir']).name
    if mod.exists():
        shutil.rmtree(mod)
    shutil.copytree(slot['dir'], mod)
    (mod / slot['inner']).write_bytes(data)
    if slot['file'] == savedit.AUTOSAVE_FILE:            # 1.52.0: the one edit players lost; the page says it too
        log('This is the Autosave: start the game with Continue and load nothing else first, or the game autosaves over '
            'these edits. A manual save keeps them for sure.')
    return {'slot': slot, 'mod': mod, 'edits': edits, 'plog': plog, 'dated': None}


def date_edited(sess, name):
    """The time an edited save is dated when it is packed (encsave.newer_header on the container the console sent): now,
    never earlier than the save's own, so the game lists the edited save as its newest (1.52.0: Continue otherwise loads a
    newer, unedited save). Only the container's time and header checksum change; nothing is written here. Returns the
    time, or None when the container can't be read."""
    try:
        header = (source_snapshot(sess) / 'orig' / name).read_bytes()[:xboxsave.HDR]
        if len(header) != xboxsave.HDR:
            raise ValueError('no header')
        _, when = encsave.newer_header(header + bytes(4096))
        return when
    except (OSError, ValueError, encsave.EncSaveError) as e:
        log('Could not date the edited save %s now (%s); the console gets the time of the save it came from.'
            % (name, getattr(e, 'detail', None) or type(e).__name__))
        return None


def patch_finish(ready):
    """Pack an edited save into the game's container and mark the save saved."""
    sess, slot, edits = Path(STATE['session']), ready['slot'], ready['edits']
    when = date_edited(sess, slot['file'])
    encrypt_and_import(sess, slot, ready['mod'])
    changes = summarize(ready['plog'])
    for suffix, kept in zip(SAVED_EDITS, (edits, changes)):
        (sess / 'mod' / (slot['file'] + suffix)).write_text(json.dumps(kept), 'utf-8')
    edited_at = savetimes.iso(when)
    date_path = sess / 'mod' / (slot['file'] + SAVED_EDIT_DATE)
    if edited_at:
        date_path.write_text(edited_at, 'ascii')
    else:
        date_path.unlink(missing_ok=True)
    with LOCK:
        slot['modified'] = True; slot['applied'] = edits; slot['changes'] = changes
        slot['editedAt'] = edited_at
        STATE['readyToUpload'] = True


LOCAL_PREVIOUS = {}
SAVED_AT = 'saved-at.txt'                       # in a decrypted-edits folder: when the PS5 wrote the save (open_decrypted)
SESSION_FIELDS = ('session', 'slots', 'user', 'users', 'title', 'fileCount', 'selectionId',
                  'entryId', 'readyToUpload', 'skipped', 'reuseSummary', 'platform', 'titleCopy')


def open_decrypted(filename, data, subtitle='', platform=None, saved_at=None, in_job=False):
    """Open a decrypted save on its own (localEdit). platform, for a save that came from another platform or with its
    container (docs/API.md, "Saves from other platforms"): {'info': what state.platform shows, 'container': the ASAV it
    came in or None, 'base': the profile zip it came from or None}; kept in the session's platform/ folder, so the
    edited save can go back the way it came. saved_at: when the PS5 wrote the save (savedAt), for one from a download
    on this computer; kept in saved-at.txt, so the list of saves edited here and opening one again have it too.
    in_job: called from the job that opened it, which is the job running then."""
    if not re.fullmatch(r'SARC[0-9]{4}|memory\.dat', filename):
        raise Fail('invalid_recovery_file')
    validate_recovery(data)
    opened = data
    if len(data) - len(data.rstrip(b'\0')) > 17:
        # more zero bytes after the JSON than the game writes (a GarlicSaves website decrypt): it goes on with the game's
        # own (money.repad); one the game wrote stays byte for byte as it is
        data = money.repad(data)
    name = 'sdimg_sce_sdmemory' if filename == 'memory.dat' else 'sdimg_SAVEDATA' + filename
    with LOCK:
        if (JOB['status'] == 'running' and not in_job) or STATE.get('localEdit'):
            raise Fail('busy')
        dest = DATA / 'decrypted-edits' / secrets.token_hex(12)
        folder = dest / 'dec' / name
        folder.mkdir(parents=True)
        (folder / filename).write_bytes(data)
        slot = read_slot(name, folder, standalone=True)
        if subtitle:
            slot['subtitle'] = subtitle
        slot['savedAt'] = savetimes.checked(saved_at)
        if slot['savedAt']:
            try:
                (dest / SAVED_AT).write_text(slot['savedAt'], 'ascii')
            except OSError:                     # the list of edited saves goes without it
                pass
        public = platform_keep(dest, filename, opened, platform) if platform else None
        LOCAL_PREVIOUS.update({key: STATE.get(key) for key in SESSION_FIELDS})
        STATE.update(localEdit=True, session=str(dest), slots=[slot], user=None, users=[], title=None, fileCount=1,
                     selectionId=secrets.token_hex(12), entryId=None, readyToUpload=False, skipped=[], reuseSummary=None,
                     platform=public, titleCopy=None)
        CACHE.clear()


def offline_backups():
    sessions = {}
    for path in (DATA / 'consoles').glob('*/sessions/*'):
        device = path.parent.parent.name
        if (re.fullmatch(r'[0-9a-fA-F]{12}', device) and re.fullmatch(r'\d{8}-\d{6}', path.name)
                and (path / 'dec').is_dir() and (path / 'orig').is_dir()):
            sessions[device + '/' + path.name] = path
    return sessions


def _resolve_offline_recovery(key):
    if not isinstance(key, str) or not re.fullmatch(r'[0-9a-fA-F]{12}/[0-9]{8}-[0-9]{6}/[0-9a-f]{24}', key):
        return None
    device, date, rec_id = key.split('/')
    base = offline_backups().get(device + '/' + date)
    return next((p for p in recovery_copies(base) if p.name == rec_id), None) if base else None


def _resolve_offline_session(key):
    if not isinstance(key, str):
        return None
    return offline_backups().get(key) or _resolve_offline_recovery(key)


def backup_saves(session):
    """A download's decrypted story saves: {file name (SARC0001, memory.dat): {'title', 'savedAt'}}, savedAt as
    job_download gives it (the save's param.sfo, else the download's headers), or None."""
    saves = {}
    for folder in sorted((session / 'dec').glob('sdimg_*')):
        if not re.fullmatch(r'sdimg_(?:SAVEDATASARC[0-9]{4}|sce_sdmemory)', folder.name):
            continue
        name = inner_name(folder.name)
        if not (folder / name).is_file():
            continue
        try:
            sfo = sfo_fields(folder / 'sce_sys/param.sfo')
        except (OSError, ValueError, IndexError, struct.error):
            sfo = {}
        title = sfo.get('SUBTITLE', '')
        saves[name] = {'file': folder.name, 'title': title if isinstance(title, str) else '',
                       'savedAt': savetimes.from_params(sfo.get('PARAMS'))}
    try:
        savetimes.fill_from_headers(list(saves.values()), session / 'lib', (session / 'download-entry.txt').read_text('utf-8').strip())
    except (OSError, ValueError):                # a download from before 1.37.0 names no entry: param.sfo's time only
        pass
    return {name: {'title': s['title'], 'savedAt': s['savedAt']} for name, s in saves.items()}


def backup_slots(session):
    """A download's decrypted story saves: {file name: mission title}."""
    return {name: s['title'] for name, s in backup_saves(session).items()}


def local_edit_files():
    """The files edited on their own: {'id', 'name', 'modified', 'platform', 'savedAt'}, platform being where a save
    opened from another platform came from (its platform/info.json), else None, savedAt when the PS5 wrote the save it
    was opened from (its saved-at.txt), else None."""
    entries = []
    for f in (DATA / 'decrypted-edits').glob('*/edited/*'):
        if re.fullmatch(r'SARC[0-9]{4}|memory\.dat', f.name) and re.fullmatch('[0-9a-f]{24}', f.parents[1].name):
            try:
                source = json.loads((f.parents[1] / 'platform' / 'info.json').read_text('utf-8')).get('source')
            except (OSError, ValueError, AttributeError):
                source = None
            try:
                saved = savetimes.checked((f.parents[1] / SAVED_AT).read_text('ascii').strip())
            except (OSError, ValueError):
                saved = None
            entries.append({'id': f.parents[1].name, 'name': f.name, 'modified': int(f.stat().st_mtime),
                            'platform': source if source in ('ps5', 'xbox', 'victory', 'whiplash') else None, 'savedAt': saved})
    return sorted(entries, key=lambda e: e['modified'], reverse=True)


def close_decrypted(selection):
    with LOCK:
        if JOB['status'] == 'running':
            raise Fail('busy')
        if not STATE.get('localEdit') or selection != STATE['selectionId']:
            raise Fail('selection_changed')
        STATE.update(LOCAL_PREVIOUS, localEdit=False)
        LOCAL_PREVIOUS.clear()
        STATE['selectionId'] = secrets.token_hex(12)
        CACHE.clear()


def _clear_session_fields(target):
    target.update(session=None, slots=[], skipped=[], readyToUpload=False, user=None, entryId=None,
                  title=None, fileCount=0, reuseSummary=None, selectionId=secrets.token_hex(12), titleCopy=None)


def _inside(target, root):
    """Whether the folder target is safe to delete as something kept under root (DATA's decrypted-edits or consoles):
    neither it nor any folder between it and root is a symlink (or a Windows junction), and it resolves to a folder
    strictly inside root. A link planted anywhere on that path would otherwise send shutil.rmtree outside the data."""
    try:
        rel = target.relative_to(root)
        p = root
        for part in rel.parts:
            p = p / part
            if p.is_symlink() or (hasattr(p, 'is_junction') and p.is_junction()):
                return False
        real, top = target.resolve(), root.resolve()
        return real != top and real.is_relative_to(top) and real.is_dir()
    except (OSError, ValueError):
        return False


def delete_local_item(kind, item_id):
    """POST /api/local-delete (pull request #88, NexusRisen; loopback only, as every /api/local- path is): delete from
    this computer a file edited on its own ('edited', its 24-hex id), a download ('download': "<date>" with a PS5
    chosen, "<console>/<date>" before one is) with its backups and the recovered copies in it, or one recovered copy
    ('recovery': "<date>/<copy>", or "<console>/<date>/<copy>"). The id must name an entry the lists offer
    (local_edit_files, snapshot_history, offline_backups, recovery_copies: fixed-pattern names, symlinks left out),
    and the folder must be inside DATA with no link on the way (_inside); else bad_slot. busy while a job runs. What
    was open from it is closed first (the state, the copy a file opened on its own returns to, active-recovery.txt).
    delete_failed when the folder can't be removed (a file in use on Windows): what was removed by then stays removed."""
    if kind not in ('edited', 'download', 'recovery') or not isinstance(item_id, str):
        raise Fail('bad_slot')
    with LOCK:
        if JOB['status'] == 'running':
            raise Fail('busy')
        device_dir = None
        if kind == 'edited':
            if not re.fullmatch(r'[0-9a-f]{24}', item_id) or not any(e['id'] == item_id for e in local_edit_files()):
                raise Fail('bad_slot')
            root = (DATA / 'decrypted-edits').resolve()
            target = DATA / 'decrypted-edits' / item_id
            if target.is_symlink() or not target.is_dir() or target.resolve().parent != root:
                raise Fail('bad_slot')
            if not _inside(target, DATA / ('decrypted-edits' if kind == 'edited' else 'consoles')):
                raise Fail('bad_slot')
            target_res = target.resolve()
            if STATE.get('localEdit') and STATE.get('session') and Path(STATE['session']).resolve() == target_res:
                STATE.update(LOCAL_PREVIOUS, localEdit=False)
                LOCAL_PREVIOUS.clear()
                STATE['selectionId'] = secrets.token_hex(12)
                CACHE.clear()
        elif kind == 'download':
            target = None
            if STATE.get('console') and re.fullmatch(r'[0-9]{8}-[0-9]{6}', item_id):
                target = snapshot_history().get(item_id)
                device_dir = console_dir()
            elif re.fullmatch(r'[0-9a-fA-F]{12}/[0-9]{8}-[0-9]{6}', item_id):
                target = offline_backups().get(item_id)
                device_dir = target.parent.parent if target else None
            if target is None or target.is_symlink() or target.resolve().parent != (device_dir / 'sessions').resolve():
                raise Fail('bad_slot')
            if not _inside(target, DATA / ('decrypted-edits' if kind == 'edited' else 'consoles')):
                raise Fail('bad_slot')
            target_res = target.resolve()
            if not STATE.get('localEdit') and STATE.get('session') and source_snapshot(Path(STATE['session'])).resolve() == target_res:
                _clear_session_fields(STATE)
                JOB.update(id=JOB['id'] + 1, kind=None, stage=None, status='idle', progress=None,
                           error=None, hint=None, log=[], needPower=False, accounts=None, wait=None)
                CACHE.clear()
            elif STATE.get('localEdit') and LOCAL_PREVIOUS.get('session') and source_snapshot(Path(LOCAL_PREVIOUS['session'])).resolve() == target_res:
                _clear_session_fields(LOCAL_PREVIOUS)
            ptr = device_dir / 'active-recovery.txt'
            try:
                if ptr.is_file() and ptr.read_text('ascii').strip().startswith(target.name + '/'):
                    ptr.unlink(missing_ok=True)
            except (OSError, UnicodeError):
                pass
        else:
            target = None
            if STATE.get('console') and re.fullmatch(r'[0-9]{8}-[0-9]{6}/[0-9a-f]{24}', item_id):
                target = resolve_recovery(item_id, snapshot_history())
                device_dir = console_dir()
            elif re.fullmatch(r'[0-9a-fA-F]{12}/[0-9]{8}-[0-9]{6}/[0-9a-f]{24}', item_id):
                target = _resolve_offline_recovery(item_id)
                device_dir = source_snapshot(target).parent.parent if target else None
            if target is None or target.is_symlink() or target.resolve().parent != (source_snapshot(target) / 'recoveries').resolve():
                raise Fail('bad_slot')
            if not _inside(target, DATA / ('decrypted-edits' if kind == 'edited' else 'consoles')):
                raise Fail('bad_slot')
            target_res = target.resolve()
            if not STATE.get('localEdit') and STATE.get('session') and Path(STATE['session']).resolve() == target_res:
                _clear_session_fields(STATE)
                JOB.update(id=JOB['id'] + 1, kind=None, stage=None, status='idle', progress=None,
                           error=None, hint=None, log=[], needPower=False, accounts=None, wait=None)
                CACHE.clear()
            elif STATE.get('localEdit') and LOCAL_PREVIOUS.get('session') and Path(LOCAL_PREVIOUS['session']).resolve() == target_res:
                _clear_session_fields(LOCAL_PREVIOUS)
            ptr = device_dir / 'active-recovery.txt'
            try:
                if ptr.is_file() and ptr.read_text('ascii').strip() == recovery_key(target):
                    ptr.unlink(missing_ok=True)
            except (OSError, UnicodeError):
                pass
        try:
            shutil.rmtree(target)
        except OSError as exc:
            raise Fail('delete_failed', str(exc)) from exc


def local_result(slot):
    output = Path(STATE['session']) / 'edited' / slot['inner']
    return output if output.exists() else Path(slot['dir']) / slot['inner']


def encrypt_and_import(sess, slot, mod):
    """An edited save's folder (its decrypted files with <inner> replaced by the JSAV) packed into the game's own
    container again, kept in sess/enc/<image>: xboxsave.encode packs the JSAV the way the game does (LZ4, AES-CTR, the
    integrity trailer) under the header of the container the console sent, with its time set now so the game lists the
    edited save as the newest. The console later writes it into the mounted save. Returns the container's path."""
    inner, image = slot['inner'], slot['file']
    jsav = (mod / inner).read_bytes()
    if image == savedit.AUTOSAVE_FILE and len(jsav) > savedit.AUTOSAVE_MAX:
        raise Fail('save_autosave_too_big', '%d bytes, at most %d' % (len(jsav), savedit.AUTOSAVE_MAX), slot=image)
    template = None
    for cand in (source_snapshot(sess) / 'orig' / image, Path(slot['dir']) / 'save.container'):
        if cand.is_file():
            with open(cand, 'rb') as f:
                template = f.read(xboxsave.HDR)
            break
    if not template or len(template) != xboxsave.HDR:
        raise Fail('enc_bad_template', 'no container header was kept for %s' % image)
    keys = save_keys()
    when = int(time.time())
    try:
        head = encsave.newer_header(template + bytes(4096), when)[0][:xboxsave.HDR]
        container = xboxsave.encode(jsav, head, keys, version=xboxsave.PS5)
    except (xboxsave.XboxSaveError, encsave.EncSaveError) as e:
        raise Fail(getattr(e, 'code', None) or 'enc_bad_template', str(getattr(e, 'detail', '')) or str(e)[:200])
    out = sess / 'enc'
    out.mkdir(exist_ok=True)
    path = out / image
    path.write_bytes(container)
    slot['cloudRisk'] = bool(_allocation_risk(path))
    log('%s: edited save packed into the game\'s container (%d bytes), dated %s.' % (
        image, len(container), savetimes.iso(when) or when))
    return path


def _allocation_risk(image_path):
    """Whether a packed save file is stored unpacked (its decoded size about its packed size), so a PS Plus cloud copy of
    it may not download back (CE-100028-1): kept for the page's warning."""
    try:
        h = xboxsave.parse_header(Path(image_path).read_bytes())
        packed, decoded = h.clear - xboxsave.HDR, h.decoded - xboxsave.HDR
        return bool(decoded) and packed > decoded * 0.9
    except (OSError, xboxsave.XboxSaveError):
        return False


def cloud_risk(image, folder):
    """Whether a send-back's container is stored unpacked: state.slots[].cloudRisk, for the page's warning after a
    restart too."""
    return _allocation_risk(image)


# ---------------- Check my saves for cloud problems (engine/cloudcheck.py, 1.51.0) ----------------
REPACK_LABEL = 'Re-packed for PS Plus cloud'


def cloud_check():
    """What an older send-back left in the saves of the open download (cloudcheck.check), for the page. Fail('no_slot')
    without a download from a PS5 (a file opened on its own has no image to check)."""
    if not STATE.get('session') or STATE.get('localEdit') or not STATE.get('slots'):
        raise Fail('no_slot')
    sess = Path(STATE['session'])
    slots = [(s['file'], s['dir'], bool(s.get('modified'))) for s in STATE['slots']]
    import cloudcheck
    report = cloudcheck.public(cloudcheck.check(slots, str(source_snapshot(sess) / 'orig')))
    for row in report['slots']:                 # a re-pack or a send-back of this session that came back the wrong size
        s = slot_by_file(row['file'])
        if row['repacked'] and s and s.get('cloudRisk'):
            row['problems'].append('allocation_mismatch')
            row['unfixable'].append('allocation_mismatch')
            row['flagged'] = True
    report['flagged'] = sum(r['flagged'] for r in report['slots'])
    return report


# ---------------- Earlier clothing edits that aren't on the PS5 (engine/wardrobecheck.py, 1.52.0) ----------------
def earlier_wardrobe_edit(sess, uid):
    """The newest clothing edit saved in a download of this PS5 before sess, for the same account: {'file', 'download',
    'garments'} (wardrobecheck.check's earlier), or None. A download's recovery copies count as that download."""
    import wardrobecheck
    for name, path in sorted(snapshot_history().items(), reverse=True):
        meta = session_meta(path) if path != sess else None
        if name >= sess.name or (uid and meta and str(meta.get('uid') or '').lower() != uid.lower()):
            continue
        found = []
        for root in [path] + sorted(recovery_copies(path), key=recovery_made):
            mod = root / 'mod'
            for f in (sorted(mod.glob('*' + SAVED_EDITS[0])) if mod.is_dir() and not mod.is_symlink() else []):
                image = f.name[:-len(SAVED_EDITS[0])]
                edits, _ = saved_edits(root, image)
                if wardrobecheck.total(wardrobecheck.added(edits)) < wardrobecheck.MIN_GARMENTS:
                    continue
                before = _jsav_in(root / 'dec' / image) or _jsav_in(path / 'dec' / image)
                g = wardrobecheck.given(edits, before, _jsav_in(mod / image))
                if wardrobecheck.total(g) >= wardrobecheck.MIN_GARMENTS:
                    found.append((f.stat().st_mtime, image, g))
        if found:
            _, file, g = max(found, key=lambda x: x[0])
            return {'file': file, 'download': name, 'garments': g}
    return None


def _jsav_in(folder):
    """The story save file (JSAV) directly in a save's folder, as bytes, or None."""
    try:
        for f in sorted(folder.iterdir()):
            if f.is_file() and not f.is_symlink():
                with f.open('rb') as fh:
                    if fh.read(4) == b'JSAV':
                        return f.read_bytes()
    except OSError:
        pass
    return None


def wardrobe_check():
    """Whether the clothes an earlier edit added are in the saves of the open download (wardrobecheck.check), for the
    page; worked out once a download. Fail('no_slot') without a download from a PS5."""
    if not STATE.get('session') or STATE.get('localEdit') or not STATE.get('slots') or not STATE.get('console'):
        raise Fail('no_slot')
    import wardrobecheck
    sess = source_snapshot(Path(STATE['session']))
    key = ('wardrobe-check', str(sess), STATE.get('selectionId'))
    if key not in CACHE:
        uid = str((STATE.get('user') or {}).get('id', '') or '')
        earlier = earlier_wardrobe_edit(sess, uid)
        saves = [(s['file'], (lambda s=s: slot_bytes(s))) for s in STATE['slots']] if earlier else []
        CACHE[key] = wardrobecheck.check(earlier, saves, incomplete=bool(STATE.get('skipped')))
    return CACHE[key]


def job_repack(files, selection):
    """Re-pack the saves named in files for PS Plus cloud (cloudcheck): each one packed again from its own decrypted
    folder with the save file as it is, then ready to send back like an edit. Only a slot the check flags and can fix is
    taken: one that is already edited or re-packed, or has a problem a re-pack can't fix, is refused (cloud_not_fixable),
    before anything is packed."""
    if selection != STATE.get('selectionId'):
        raise Fail('selection_changed')
    report = cloud_check()
    rows = {r['file']: r for r in report['slots']}
    if not files or any(f not in rows or not rows[f]['fixable'] for f in files):
        raise Fail('cloud_not_fixable')
    sess = Path(STATE['session'])
    for n, name in enumerate(files, 1):
        stage('repacking', slotFile=name, slotIndex=n, slotCount=len(files))
        slot = slot_by_file(name)
        mod = sess / 'mod' / Path(slot['dir']).name
        if mod.exists():
            shutil.rmtree(mod)
        shutil.copytree(slot['dir'], mod)
        log('Re-pack for PS Plus cloud: %s (%s).' % (name, ', '.join(rows[name]['problems'])))
        encrypt_and_import(sess, slot, mod)
        changes = [{'kind': 'stat', 'label': REPACK_LABEL, 'from': '', 'to': 'done'}]
        for suffix, kept in zip(SAVED_EDITS, ({}, changes)):
            (sess / 'mod' / (slot['file'] + suffix)).write_text(json.dumps(kept), 'utf-8')
        (sess / 'mod' / (slot['file'] + SAVED_EDIT_DATE)).unlink(missing_ok=True)
        with LOCK:
            slot['modified'] = True; slot['applied'] = {}; slot['changes'] = changes
            slot['editedAt'] = None
            STATE['readyToUpload'] = True
    stage('ready_to_upload', slotFile=None, slotIndex=None, slotCount=None)


def backup_digest(path):
    with path.open('rb') as stream:
        result = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(chunk)
        return result.hexdigest()


@lru_cache(maxsize=256)
def _poll_digest(path, signature):
    return backup_digest(path)


def poll_digest(path):
    status = path.stat()
    return _poll_digest(path, (status.st_ino, status.st_size, status.st_mtime_ns, status.st_ctime_ns))


def snapshot_history():
    history = {}
    if STATE.get('console') and not STATE.get('localEdit'):
        for root in (console_dir() / 'sessions',):
            for path in root.glob('????????-??????'):
                if re.fullmatch(r'[0-9]{8}-[0-9]{6}', path.name) and (path / 'orig').is_dir() and (path / 'dec').is_dir():
                    history.setdefault(path.name, path)
    return history


def recovery_copies(original):
    """A download's recovery copies, the newest first, by when each was made."""
    root = original / 'recoveries'
    if root.is_symlink() or not root.is_dir():
        return []
    return sorted((p for p in root.iterdir() if re.fullmatch('[0-9a-f]{24}', p.name)
                   and not p.is_symlink() and p.resolve().parent == root.resolve()
                   and (p / 'before-recovery').is_dir() and (p / 'lib').is_dir()),
                  key=recovery_made, reverse=True)


def recovery_made(path):
    """When a recovery copy was made (Unix time): "created" in its recovery-source.json. A copy without one, from a build
    of pull request #34 before its merge, falls back to when its folder last changed (which a send-back changes too)."""
    try:
        made = json.loads((path / 'recovery-source.json').read_text('utf-8'))['created']
        if isinstance(made, (int, float)) and not isinstance(made, bool) and math.isfinite(made):
            return float(made)
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return path.stat().st_mtime


def recovery_key(path):
    return source_snapshot(path).name + '/' + path.name


def active_recovery():
    try:
        return (console_dir() / 'active-recovery.txt').read_text('ascii').strip()
    except (OSError, UnicodeError):
        return ''


def remember_recovery(path):
    pointer = console_dir() / 'active-recovery.txt'
    if path is None:
        pointer.unlink(missing_ok=True)
        return
    pointer.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', dir=pointer.parent, delete=False) as tmp:
        tmp.write(recovery_key(path))
    os.replace(tmp.name, pointer)


def resolve_recovery(key, history):
    if not isinstance(key, str) or not re.fullmatch(r'[0-9]{8}-[0-9]{6}/[0-9a-f]{24}', key):
        return None
    date, name = key.split('/')
    original = history.get(date)
    return next((p for p in recovery_copies(original) if p.name == name), None) if original else None


def source_snapshot(session):
    return session.parent.parent if session.parent.name == 'recoveries' else session


BACKUP_MIGRATION = threading.Lock()


def backup_ready(sess, meta, polling=False, originals_only=False):
    """Whether a download still holds the containers the console sent, byte for byte: orig/<image> matches the hashes in
    orig/hashes.json for every save session.json names, and (unless originals_only) every dec/<image> folder still has
    its save file. False when a container was changed or lost, which a send-back must not go ahead from."""
    saves = (meta or {}).get('saves') or []
    orig = Path(sess) / 'orig'
    try:
        hashes = json.loads((orig / 'hashes.json').read_text('utf-8'))
    except (OSError, ValueError, TypeError):
        return False
    if not saves or not isinstance(hashes, dict):
        return False
    digest = poll_digest if polling else backup_digest
    for s in saves:
        name = s.get('image') if isinstance(s, dict) else None
        if not isinstance(name, str):
            return False
        if not originals_only and not (Path(sess) / 'dec' / name / inner_name(name)).is_file():
            return False
        want = hashes.get(name)
        if isinstance(want, str):
            path = orig / name
            try:
                if path.stat().st_size <= 0 or digest(path) != want:
                    return False
            except OSError:
                return False
    return True


def validate_recovery(data, template=None):
    try:
        header = template[:8] if template is not None else struct.pack('<4sI', b'JSAV', 3)
        if not 16 <= len(data) <= MAX_RECOVERY or data[:4] != b'JSAV' or data[:8] != header:
            raise ValueError
        count = sum(struct.unpack_from('<II', data, 8))
        end = 16 + count * 20
        if not 0 < count <= 4096 or end > len(data):
            raise ValueError
        ids = set()
        for section, _, _, start, size in struct.iter_unpack('<IIIII', data[16:end]):
            if section in ids or start < end or not size or start + size > len(data):
                raise ValueError
            ids.add(section)
            end = start + size
            json.loads(data[start:end])
        tail = money._load(template)[4] if template is not None else b']\r\n}'
        # after the JSON only zero bytes: the game writes 2 to 17 there (money.jsav_padding), the GarlicSaves website's
        # decrypts thousands more; any number is taken (within MAX_RECOVERY), and the save goes on with the game's own
        if not {money.SEC_INV, money.SEC_LEDGER, money.SEC_STAT} <= ids or data[end:end+len(tail)] != tail or any(data[end+len(tail):]):
            raise ValueError
        money.scan(data)
    except (ValueError, KeyError, IndexError, TypeError, RecursionError, money.SaveError) as exc:
        raise Fail('invalid_recovery_file') from exc


def sweep_recoveries(sessions):
    """Take out the working copies (.recovery-*) that recoveries cut short left in a console's sessions folder, when Save
    Garage was closed mid-job. Call it only while no other job runs: one job at a time uses one."""
    for leftover in sessions.glob('.recovery-*'):
        if leftover.is_dir() and not leftover.is_symlink():
            try:
                shutil.rmtree(leftover)
            except OSError as e:
                log('Could not remove what a recovery cut short left: %s' % e)


def job_recover(name, selection_id, data):
    """Put a save file from this computer (JSAV) into one save of the open download, as a recovered copy: the edited save
    goes into dec/<image>/<inner>, and the download is then sent back as usual. The copy keeps the console's container as
    the template for the packing, and an untouched copy of the save it replaced (before-recovery)."""
    with LOCK:
        slot = slot_by_file(name)
        if not STATE['session']:
            raise Fail('no_session')
        if selection_id != STATE.get('selectionId'):
            raise Fail('selection_changed')
        if not slot:
            raise Fail('bad_slot')
        sess = Path(STATE['session'])
        meta = session_meta(sess)
    stage('recover_check')
    orig = source_snapshot(sess) / 'orig' / name
    if orig.is_file() and len(data) > orig.stat().st_size:
        raise Fail('invalid_recovery_file')
    validate_recovery(data, slot_bytes(slot))
    # The save goes in with the zero bytes the game writes after its JSON (money.jsav_padding) in place of the file's
    # own, which may be none: a file saved on this computer had none when its JSON ended on a 16-byte boundary.
    data = money.repad(data)
    if slot['file'] == savedit.AUTOSAVE_FILE and len(data) > savedit.AUTOSAVE_MAX:
        raise Fail('save_autosave_too_big', '%d bytes, at most %d' % (len(data), savedit.AUTOSAVE_MAX), slot=slot['file'])
    if not backup_ready(source_snapshot(sess), meta):
        raise Fail('incomplete_backup')
    if not slot.get('modified') and data == slot_bytes(slot):
        with LOCK:
            STATE['readyToUpload'] = True
        log('The selected slot already contains this file; nothing to do.')
        stage('ready_to_upload')
        return
    sweep_recoveries(source_snapshot(sess).parent)
    with tempfile.TemporaryDirectory(prefix='.recovery-', dir=source_snapshot(sess).parent) as scratch:
        dest = Path(scratch) / 'session'
        dest.mkdir()
        for folder in ('dec', 'orig', 'before-recovery'):
            if (sess / folder).exists():
                shutil.copytree(sess / folder, dest / folder)
        shutil.copyfile(sess / SESSION_FILE, dest / SESSION_FILE)
        (dest / 'mod').mkdir()
        for suffix in (*SAVED_EDITS, SAVED_EDIT_DATE):  # retain metadata for the other saves
            for meta_file in (sess / 'mod').glob('*' + suffix):
                if meta_file.name != name + suffix:
                    shutil.copyfile(meta_file, dest / 'mod' / meta_file.name)
        folder = dest / 'dec' / name
        before = dest / 'before-recovery' / name
        before.parent.mkdir(exist_ok=True)
        if not before.exists():
            shutil.copyfile(folder / slot['inner'], before)
        (folder / slot['inner']).write_bytes(data)
        recovered = read_slot(name, folder)
        output = encrypt_and_import(dest, recovered, folder)
        out_size = output.stat().st_size
        orig_size = (source_snapshot(sess) / 'orig' / name).stat().st_size if (source_snapshot(sess) / 'orig' / name).is_file() else 0
        if not 0 < out_size <= max(orig_size, MAX_RECOVERY):
            log('recovery rejected: the packed save is %d bytes, out of range' % out_size)
            raise Fail('recovery_import_failed')
        back, _ = decode_container(name, output.read_bytes())
        if back != data:
            raise Fail('recovery_import_failed')
        with LOCK:
            if CANCEL.is_set() or selection_id != STATE.get('selectionId'):
                raise Fail('recovery_interrupted')
            recovery_root = source_snapshot(sess) / 'recoveries'
            recovery_root.mkdir(mode=0o700, exist_ok=True)
            final = recovery_root / secrets.token_hex(12)
            slots = [dict(recovered, modified=True, recovered=True) if s['file'] == name else dict(s) for s in STATE['slots']]
            for s in slots:
                s['dir'] = str(final / 'dec' / s['file'])
            (dest / 'recovery-source.json').write_text(json.dumps({     # created: when, for the restore window and the order
                'from': hashlib.sha256(str(sess).encode()).hexdigest()[:24], 'slot': name, 'created': round(time.time(), 3)}),
                encoding='utf-8')
            dest.rename(final)
            remember_recovery(final)
            CACHE.clear()
            STATE.update(session=str(final), slots=slots, selectionId=secrets.token_hex(12), readyToUpload=True)
        # Keep the selected copy and the two most recent alternatives of this download.
        try:
            for old in [p for p in recovery_copies(source_snapshot(final)) if p != final][2:]:
                shutil.rmtree(old)
        except OSError as exc:
            log('Could not remove an older recovery: %s' % exc)
    stage('ready_to_upload')


def job_restore(slot_file=None):
    """Put the original saves back (then send as usual to restore). slot_file: only that save's original, and only its
    edits forgotten; the other saves keep theirs (job.slotFile names it)."""
    sess = Path(STATE['session']); stage('importing', slotFile=slot_file)
    meta = session_meta(sess)
    if not backup_ready(source_snapshot(sess), meta, originals_only=True):
        raise Fail('incomplete_backup')
    targets = [s for s in STATE['slots'] if slot_file is None or s['file'] == slot_file]
    if not targets:
        raise Fail('bad_slot')
    for s in targets:
        if s['modified']:
            for suffix in (*SAVED_EDITS, SAVED_EDIT_DATE):
                (sess / 'mod' / (s['file'] + suffix)).unlink(missing_ok=True)
            (sess / 'enc' / s['file']).unlink(missing_ok=True)
            before = sess / 'before-recovery' / s['file']
            if before.is_file():
                shutil.copyfile(before, Path(s['dir']) / s['inner'])
                original = read_slot(s['file'], Path(s['dir']))
                with LOCK:
                    s.update(original, recovered=False)
                    STATE['selectionId'] = secrets.token_hex(12)
                    CACHE.clear()
                before.unlink()
            elif (source_snapshot(sess) / 'orig' / s['file']).is_file():
                try:
                    jsav, _ = decode_container(s['file'], (source_snapshot(sess) / 'orig' / s['file']).read_bytes())
                    (Path(s['dir']) / s['inner']).write_bytes(jsav)
                    original = read_slot(s['file'], Path(s['dir']))
                    with LOCK:
                        s.update(original)
                        STATE['selectionId'] = secrets.token_hex(12)
                        CACHE.clear()
                except (OSError, Unreadable, Fail) as e:
                    log('Could not put the original of %s back (%s).' % (s['file'], e))
            with LOCK:
                s.update(modified=False, changes=[], applied=None, editedAt=None)
    with LOCK:
        STATE['readyToUpload'] = True
    stage('ready_to_upload')


def upload_network_hint(line):
    """job.hint for a [network] line of the transfer code: a PS5 asked for IPv6 data (issue #7) and the adapter carrying
    its connection has no link-local IPv6 address. The upload keeps waiting, so the player can turn IPv6 on and pick Save
    Garage on the PS5 again; the next connection clears the hint."""
    if not line.startswith('[network] '):
        return None
    try:
        event = json.loads(line[len('[network] '):])
    except ValueError:
        return None
    if not isinstance(event, dict) or event.get('issue') != 'local_ipv6':
        return None
    adapter = event.get('adapter')
    return {'code': 'local_ipv6', 'adapter': adapter if isinstance(adapter, str) else '',
            'platform': sys.platform}


def connection_note(line):
    """The transfer tool's "[data] connection from ('fe80::…', 51234, 0, 2)" as a Show details line: which connection
    (data or control) and over IPv4 or IPv6, without the address, which can identify the PS5. A send-back without a
    data line never got the PS5's data connection: network, firewall or VPN (issue #31)."""
    m = re.search(r"\[(data|tcp)\] connection from \('([^']*)'", line)
    if not m:
        return '[%s] connection from the PS5' % ('data' if '[data]' in line.lower() else 'tcp')
    host = m[2].lower()
    return '[%s] connection from the PS5 over %s' % (m[1], 'IPv6' if ':' in host and not host.startswith('::ffff:') else 'IPv4')


SEARCH_LINE = re.compile(r'\[ddp\] \S+: srch\b')       # dt_source's "[ddp] <address>: SRCH", lower-cased


def transfer_path_note(line):
    """The transfer tool's line for the answer the PS5 got to its console-info request, as a Show details line (issue
    #48): whether its data was to come over IPv6 (the newer answer, which some PS5s ask for) or IPv4. With the PS5
    searched line and connection_note's lines, a report shows how far the PS5 got. None for any other line."""
    low = line.lower()
    if low.startswith('[compat] the ps5 asked for the newer console info'):
        return 'The PS5 asked for the newer kind of answer: its data comes over IPv6.'
    if low.startswith('[compat] ipv4 send-back'):
        return 'The PS5 asked for the newer kind of answer and got the older one (IPv4 send-back): its data comes over IPv4.'
    if low.startswith('[compat] legacy console info'):
        return 'The PS5 got the older kind of answer: its data comes over IPv4.'
    return None


def data_address_note(line):
    """The transfer tool's lines for the data address a console-info answer gives the PS5, and for its data connections,
    as Show details lines (issue #158): which kind of address (IPv4, link-local or global IPv6, never the address
    itself), why, which one a data connection reached, and when none came after an answer. On 14.40 a send-back takes a
    second answer and a second data connection for the files, so a report that stops there shows what that answer said.
    None for any other line."""
    low = line.lower()
    m = re.match(r'\[compat\] console info advertises data address (ipv6 link-local|ipv6|ipv4) \S+ port (\d+)$', low)
    if m:
        kind = {'ipv6 link-local': 'link-local IPv6', 'ipv6': 'global IPv6', 'ipv4': 'IPv4'}[m[1]]
        return 'The answer points the PS5 at this computer\'s %s address, port %s.' % (kind, m[2])
    m = re.match(r"\[compat\] advertising the ipv6 data address the ps5's last data connection reached \(([\w-]+)\)", low)
    if m:
        return 'The PS5 gets the same %s IPv6 address its last data connection reached.' % m[1]
    m = re.match(r'\[compat\] advertising a global ipv6 data address \((.*)\)$', low)
    if m:
        why = m[1].replace('the console', 'the PS5')
        if why == 'dt_advertise=global':
            why = 'Send over global IPv6 is on'
        return 'The PS5 gets this computer\'s global IPv6 address (%s).' % why
    if low.startswith('[compat] wanted a global ipv6 data address but found none'):
        return 'This computer has no global IPv6 address, so the PS5 gets its link-local one.'
    m = re.match(r"\[compat\] the data connection reached this pc's ([\w-]+) ipv6 address", low)
    if m:
        return 'The data connection reached this computer\'s %s IPv6 address.' % m[1]
    if low.startswith('[compat] no data connection '):
        return 'No data connection ' + line[len('[compat] no data connection '):].replace(' PC', ' computer') + '.'
    return None


def registry_note(line):
    """The transfer tool's line for an account registry value the PS5 asked for (0xB5) as a Show details line, without
    the PS5 user's ID: the key, its type and whether it went from the download or empty (issue #43). None for others."""
    m = re.match(r'\[data\] (no )?registry value for user=\S+ key=(0x[0-9a-f]+) type=(\d+)', line)
    if not m:
        return None
    return 'The PS5 asked for account registry value %s (type %s): %s' % (
        m[2], m[3], 'the download has none, sent empty' if m[1] else 'sent the one from the download')


UPLOAD_RECEIPT_WAIT = 120
# dt_source's lines for the data channel's 0x92 (Echo), which the PS5 on system software 14.40 asks for with 4,000,000
# bytes and then sends nothing (issue #126): what was asked and how far it got go in the details as they are (sizes,
# flags and timings only). Each record's own line ("echo record") stays out.
ECHO_LINES = ('[data] echo request:', '[data] echo stopped:', '[data] echo done:')
# the transfer code's lines for a request from the PS5 it had no answer for (pull request #40, GitHub issue #43): a
# control or data request it doesn't support, or a user registry key it has no value for. They name the request without
# its payload or the PS5 user's ID, and go in the details as they are.
UNSUPPORTED_REQUEST = ('[compat] unsupported control request ', '[compat] unsupported data request ',
                       '[compat] no registry value ')


def receipt_name(path):
    """A transfer path's file name alone, for a detail people paste into bug reports: never its folders, which hold the
    PS5 user's ID."""
    return re.split(r'[\\/]', str(path).strip())[-1]


def receipt_mismatch(path, got, want):
    """upload_incomplete's detail for a file the PS5 confirmed with another size than the upload's, or that isn't one of
    its files."""
    if want is None:
        return '%s: %d bytes arrived, not one of the files sent' % (receipt_name(path), got)
    return '%s: %d bytes arrived, %d expected' % (receipt_name(path), got, want)


def receipts_short(files, total, missing):
    """upload_incomplete's detail when the PS5 stopped short: the files confirmed, and the names of those it wasn't."""
    names = sorted(receipt_name(p) for p in missing)
    if not names:
        return '%d of %d files arrived; the PS5 didn\'t finish the transfer' % (files, total)
    more = ' and %d more' % (len(names) - 4) if len(names) > 4 else ''
    return '%d of %d files arrived; missing %s%s' % (files, total, ', '.join(names[:4]), more)


def upload_lines(stream, deadline):
    """Read independent control/data notifications with a deadline only while draining a closed session."""
    events = queue.SimpleQueue()

    def pump():
        try:
            for line in stream:
                events.put(line)
        finally:
            events.put(None)

    threading.Thread(target=pump, daemon=True).start()
    while True:
        until = deadline()
        timeout = max(0., until - time.monotonic()) if until is not None else None
        try:
            line = events.get(timeout=timeout)
        except queue.Empty:
            return
        if line is None:
            return
        yield line


def b2_request_type(line):
    """If line is dt_source's "[data] body (8 bytes): ..." for a 0xB2 request, return its little-endian u32 file_type
    (1 = transfer catalogue metadata.db, 2 = save files, 3 = save file headers only); else None."""
    m = re.match(r'\[data\] body \(\d+ bytes\): ([0-9a-fA-F]{8,})$', line.strip())
    if not m:
        return None
    try:
        return struct.unpack_from('<I', bytes.fromhex(m[1][:8]), 0)[0]
    except (ValueError, struct.error):
        return None


def prepare_overwrite_upload(meta_db, manifest_path, now=None):
    """Experimental overwrite test: update the temporary upload catalogue and GFP5 file headers so the outgoing save
    carries a non-future timestamp strictly newer than the console's existing save, clears PS Plus cloud auto-sync
    flags, and assigns a fresh source device ID. Leaves the downloaded library's metadata.db and manifests untouched."""
    now_ts = int(time.time() if now is None else now)
    meta_db = Path(meta_db)
    manifest_path = Path(manifest_path)
    doc = json.loads(manifest_path.read_text('utf-8'))

    old_times = []
    db = sqlite3.connect(str(meta_db))
    try:
        for (ts,) in db.execute('SELECT last_modified_time FROM users_savedata_tbl'):
            if isinstance(ts, int) and savetimes.EARLIEST <= ts < savetimes.LATEST:
                old_times.append(ts)
    finally:
        db.close()

    for entry in doc.values():
        if not isinstance(entry, dict):
            continue
        for item in entry.get('files') or ():
            hdr_hex = item.get('header')
            if not isinstance(hdr_hex, str):
                continue
            try:
                hdr = bytes.fromhex(hdr_hex)
            except ValueError:
                continue
            if len(hdr) == savetimes.HEADER_SIZE and struct.unpack_from('<I', hdr, 0)[0] == savetimes.HEADER_MAGIC:
                t = struct.unpack_from('<Q', hdr, savetimes.HEADER_MTIME)[0]
                if savetimes.EARLIEST <= t < savetimes.LATEST:
                    old_times.append(t)

    old_max = max(old_times) if old_times else 0
    # Stay strictly newer than the console's save without jumping into the future (+3600 caused PS5 Data Transfer
    # to reject the catalogue on live hardware). Only step +1s past old_max if the PC clock trails the console's.
    new_ts = now_ts if now_ts > old_max else old_max + 1
    if new_ts >= savetimes.LATEST:
        new_ts = savetimes.LATEST - 1

    db = sqlite3.connect(str(meta_db))
    try:
        db.execute('PRAGMA journal_mode = DELETE')
        db.execute(
            'UPDATE users_savedata_tbl SET last_modified_time = ?, already_exists = 0, upload_setting = 0',
            (new_ts,),
        )
        db.execute('UPDATE user_info_tbl SET savedata_auto_upload = 0, savedata_auto_sync = 0')
        db.execute('UPDATE device_info_tbl SET device_id = ?', (secrets.token_hex(16),))
        db.commit()
    finally:
        db.close()

    updated_headers = 0
    for entry in doc.values():
        if not isinstance(entry, dict):
            continue
        for item in entry.get('files') or ():
            hdr_hex = item.get('header')
            if not isinstance(hdr_hex, str):
                continue
            try:
                hdr = bytearray.fromhex(hdr_hex)
            except ValueError:
                continue
            if len(hdr) != savetimes.HEADER_SIZE or struct.unpack_from('<I', hdr, 0)[0] != savetimes.HEADER_MAGIC:
                continue
            struct.pack_into('<Q', hdr, savetimes.HEADER_MTIME, new_ts)
            # Also advance adjacent stat timestamps (atime at 0xC0, ctime at 0xE0) only when they already hold a Unix time
            for off in (0xC0, 0xE0):
                t = struct.unpack_from('<Q', hdr, off)[0]
                if savetimes.EARLIEST <= t < savetimes.LATEST:
                    struct.pack_into('<Q', hdr, off, new_ts)
            item['header'] = hdr.hex()
            updated_headers += 1

    tmp = manifest_path.with_name(manifest_path.name + '.overwrite.tmp')
    tmp.write_text(json.dumps(doc, indent=2) + '\n', 'utf-8')
    os.replace(tmp, manifest_path)
    return old_max or None, new_ts, updated_headers


def job_upload(target=None):
    """Send the session's saves back to the console: for every save of the download, mount it again and, when it was
    edited, write the packed container into the mounted folder, then unmount: Garlic SaveMgr finalizes the image and copies
    it back to the save on the console. Unedited saves are left as they are (the console keeps its own copy).

    target: another account on the console to send to instead (its saves are mounted and written in the same way).
    """
    console = console_client()
    sess = Path(STATE['session'])
    meta = session_meta(sess)
    if not meta:
        raise Fail('no_session')
    stage('preparing')
    if not backup_ready(source_snapshot(sess), meta):
        raise Fail('incomplete_backup')
    writes = []
    for s in meta['saves']:
        image = s.get('image')
        if not isinstance(image, str):
            continue
        edited = sess / 'enc' / image
        writes.append({'idx': s.get('idx'), 'image': image, 'inner': s.get('inner') or inner_name(image),
                       'edited': edited if edited.is_file() else None})
    total = len(writes)
    files = 0
    with LOCK:
        JOB['progress'] = {'files': 0, 'total': total}
    for n, item in enumerate(writes, 1):
        stage('transferring', slotFile=item['image'], slotIndex=n, slotCount=total)
        if item['edited'] is None:
            log('%s is unchanged: the console keeps its own copy.' % item['inner'])
            files += 1
            with LOCK:
                JOB['progress'] = {'files': files, 'total': total}
            continue
        idx = item['idx']
        if target is not None:
            idx = _console_save_for_slot(console, item['image'], target)
            if idx is None:
                raise Fail('no_gta_save', 'that account has no %s on the console' % item['inner'])
        log('Writing %s to the console…' % item['inner'])
        try:
            console.mount(idx)
        except garlicmgr.GarlicMgrError as e:
            raise Fail(e.code, '%s: %s' % (item['inner'], e.detail))
        try:
            console.upload_file(item['inner'], item['edited'].read_bytes())
        except garlicmgr.GarlicMgrError as e:
            try:
                console.unmount()
            except garlicmgr.GarlicMgrError:
                pass
            raise Fail(e.code, '%s: %s' % (item['inner'], e.detail))
        try:
            console.unmount()
        except garlicmgr.GarlicMgrError as e:
            log('The console did not unmount cleanly (%s); the save may still be written.' % e.detail)
        files += 1
        with LOCK:
            JOB['progress'] = {'files': files, 'total': total}
    remember_recovery(None)
    (source_snapshot(sess) / 'uploaded').touch()                 # a download that was sent back is not picked up again
    stage('uploaded')
    with LOCK:
        STATE['readyToUpload'] = False


def _console_save_for_slot(console, image, target):
    """The index of the console save (account target) that a download's save goes to: the same image name. None when that
    account has no such save."""
    for s in gta_saves(console, uid=str(target).lower()):
        if s['image'].lower() == image.lower():
            return s['idx']
    return None


# ---------------- HTTP ----------------
# ---------------- the page's state ----------------
REQUEST = threading.local()                     # .loopback: whether the request being answered comes from this computer


def public_state(polling=False):
    with LOCK:
        s = json.loads(json.dumps({k: v for k, v in STATE.items()}))
        for sl in s['slots']:
            sl.pop('dir', None); sl.pop('account', None); sl.pop('container', None)
            for it in sl['items']:
                it.pop('type', None)
        verify = (source_snapshot(Path(s['session'])), session_meta(Path(s['session']))) if s.get('session') and not s.get('localEdit') else None
        if s.get('session'):
            active = Path(s['session'])
            s['draftSession'] = hashlib.sha256(str(active).encode()).hexdigest()[:24]
            if active.parent.name == 'recoveries':
                try:
                    source = json.loads((active / 'recovery-source.json').read_text(encoding='utf-8'))
                    s.update(recoveredFrom=source['from'], recoveredSlot=source['slot'])
                except (OSError, ValueError, KeyError, TypeError):
                    pass
            if not s.get('localEdit'):
                snapshot = source_snapshot(active)
                s['snapshot'] = {'date': snapshot.name, 'sent': (snapshot / 'uploaded').exists(),
                                 'older': snapshot.name < max(snapshot_history(), default=snapshot.name)}
                if active.parent.name == 'recoveries':
                    s['snapshot']['recovery'] = recovery_key(active)
        s.pop('session', None)
        s['hasSession'] = bool(STATE['session'])
        s['consoleUrl'] = (STATE.get('console') or {}).get('url')
        s['job'] = json.loads(json.dumps(JOB)); s['job']['log'] = s['job']['log'][-40:]
        now = time.time()
        job = s['job']                                          # seconds since the job and its stage started, and the estimate
        job['estimate'] = job_estimate(job, now)
        started, since = job.pop('started', None), job.pop('stageSince', None)
        running = job.get('status') == 'running'
        job['elapsed'] = int(max(0, now - started)) if running and started else None
        job['stageElapsed'] = int(max(0, now - since)) if running and since else None
        job.pop('timings', None)
        s['titles'] = GTA_TITLES
        s['canQuit'] = DESKTOP
        s['shell'] = SHELL or None
        s['version'] = VERSION
        s['update'] = update_state()
    # Polls snapshot the state under LOCK; hashing must not block other requests.
    s['backupReady'] = None if s['job']['status'] == 'running' else bool(verify and backup_ready(*verify, polling=polling))
    return s


def update_state():
    """state.update for the page (docs/API.md): the updater's status, plus whether Restart now can be used."""
    u = UPDATER.public()
    u['canRestart'] = u['status'] == 'ready' and JOB['status'] != 'running' and not RESTART.is_set()
    u['restarting'] = RESTART.is_set()
    return u


# ---------------- Xbox-format saves: EXPERIMENTAL, not tested on an Xbox yet (docs/API.md, "Xbox saves") ----------------
# engine/xboxsave.py reads and writes the game's own save container. The /api/xbox/ endpoints answer this computer only,
# send nothing anywhere (the one download, the key file, happens only when the user asks for it), and keep their files
# in the data folder's xbox/ folder. Save Garage has no key values of its own: the user gives them (xbox_install_keys).
import xboxsave, encsave

XBOX_KEEP = 20                                  # imports kept in the data folder; the oldest go first
XBOX_ID_RE = re.compile(r'[0-9a-f]{24}')
XBOX_NOTE = '''GTA VI story save in the Xbox Series format, made by Save Garage {version}.

EXPERIMENTAL: NOT TESTED ON AN XBOX. Keep a copy of anything you replace with it.

{slot}/Save Game Data      the save: the game's ASAV container, version 2 (Xbox), "{title}"
{slot}/Save Game Header    the 296-byte header the game keeps next to it

On an Xbox the game keeps these two blobs in a connected-storage container named {slot}. There is no known way to copy
a save to or from a retail Xbox Series console, so this is for tools that can, now or later.
'''


def xbox_dir():
    return DATA / 'xbox'


def xbox_keys():
    """The key values the user gave (xbox/keys.json in the data folder, mode 600), or None."""
    try:
        return xboxsave.parse_keys((xbox_dir() / 'keys.json').read_bytes())
    except (OSError, xboxsave.XboxSaveError):
        return None


def xbox_imports():
    """The imports kept, newest first."""
    out = []
    for d in (xbox_dir() / 'imports').glob('*'):
        if XBOX_ID_RE.fullmatch(d.name) and (d / 'info.json').is_file():
            try:
                info = json.loads((d / 'info.json').read_text('utf-8'))
            except ValueError:
                continue
            out.append({k: info.get(k) for k in ('id', 'name', 'slot', 'title', 'platform', 'created')})
    return sorted(out, key=lambda i: i.get('created') or 0, reverse=True)


def xbox_status():
    return {'experimental': True, 'tested': False, 'keys': xbox_keys() is not None, 'keysSource': xboxsave.KEYS_SOURCE_URL,
            'keysSourceSha256': xboxsave.KEYS_SOURCE_SHA256, 'maxBytes': xboxsave.MAX_FILE, 'imports': xbox_imports()}


def xbox_install_keys(data):
    """Keep the four values of a key file the user gave, once they match xboxsave.KEYS_FINGERPRINT (nothing in the file
    runs: the values are read as text)."""
    keys = xboxsave.parse_keys(data)
    xbox_dir().mkdir(parents=True, exist_ok=True)
    write_private(xbox_dir() / 'keys.json', xboxsave.keys_json(keys))


def xbox_fetch_keys():
    """Only when the user asks on the page: download the published file once (HTTPS, at most 256 KiB, through the proxy
    Save Garage uses) and keep its values when it is exactly that file. Nothing about the user or the saves goes out."""
    try:
        data = updater.Fetcher(CFG.get('proxy')).get(xboxsave.KEYS_SOURCE_URL, xboxsave.MAX_KEY_FILE, 60, accept='text/plain')
    except updater.UpdateError as e:
        raise Fail('xbox_keys_download', e.code)
    if hashlib.sha256(data).hexdigest() != xboxsave.KEYS_SOURCE_SHA256:
        raise Fail('xbox_keys_unknown', 'the downloaded file is not the one expected')
    xbox_install_keys(data)


def xbox_import(data):
    """An Xbox-format save file (the "Save Game Data" blob; a PS5 container or a SLAYER-wrapped one is read
    the same way) -> its JSAV, kept under xbox/imports/<id> in the data folder with the container it came in, and what
    the page shows (docs/API.md)."""
    info = xboxsave.detect(data)
    fmt = info.get('format')
    if fmt == 'jsav':
        raise Fail('xbox_already_decoded')              # open it as a local file instead
    if fmt not in ('asav', 'slayer'):
        raise Fail(info.get('why') or 'xbox_not_a_save')
    if fmt == 'slayer':
        data = xboxsave.unwrap_slayer(data)
    jsav, h = xboxsave.decode(data, xbox_keys())
    root = xbox_dir() / 'imports'
    iid = secrets.token_hex(12)
    d = root / iid
    d.mkdir(parents=True)
    (d / 'source.asav').write_bytes(data[:h.end])
    (d / 'save.jsav').write_bytes(jsav)
    menu = xboxsave.ps5_menu_fields(h)
    out = dict(xboxsave.describe(h), id=iid, created=int(time.time()), source=fmt, experimental=True, tested=False,
               ps5={'subtitle': menu['SUBTITLE'], 'listParam': menu['SAVEDATA_LIST_PARAM'].hex()})
    (d / 'info.json').write_text(json.dumps(out), 'utf-8')
    kept = sorted((p for p in root.glob('*') if XBOX_ID_RE.fullmatch(p.name)), key=lambda p: p.stat().st_mtime, reverse=True)
    for p in kept[XBOX_KEEP:]:
        shutil.rmtree(p, ignore_errors=True)
    return out


def xbox_import_dir(iid):
    d = xbox_dir() / 'imports' / str(iid)
    if not isinstance(iid, str) or not XBOX_ID_RE.fullmatch(iid) or not (d / 'info.json').is_file():
        raise Fail('xbox_no_import')
    return d


def xbox_export_import(iid, jsav=None):
    """An import as an Xbox "Save Game Data" blob: as it came when jsav is None or unchanged (a PS5 container converted
    1 to 1), else jsav packed into a new container that keeps the import's header (title, slot, time, percentage)."""
    d = xbox_import_dir(iid)
    src = (d / 'source.asav').read_bytes()
    if jsav is None or jsav == (d / 'save.jsav').read_bytes():
        if xboxsave.parse_header(src).version == xboxsave.XBOX:
            return src
        return xboxsave.convert(src, xbox_keys(), xboxsave.XBOX)
    return xboxsave.encode(jsav, src, xbox_keys(), xboxsave.XBOX)


def download_container(slot):
    """The game's own container of a save of a download, as the console sent it, or None: orig/<image> (kept with every
    save) or dec/<image>/save.container."""
    sess = source_snapshot(Path(STATE['session']))
    for cand in (sess / 'orig' / slot['file'], Path(slot['dir']) / 'save.container'):
        if cand.is_file():
            return cand.read_bytes()
    return None


def xbox_export_slot(slot_file):
    """A save of the PS5 download as an Xbox "Save Game Data" blob: as the game wrote it (its container, converted 1 to 1
    and checked against the decrypted copy), or, once Save Garage edited it, the edited JSAV packed into a new container
    that keeps the save's header."""
    slot = slot_by_file(slot_file) if STATE['session'] else None
    if not slot:
        raise Fail('no_slot')
    ps5 = download_container(slot)
    if ps5 is None:
        raise Fail('xbox_no_container')                 # the console's container wasn't kept for this save
    edited = Path(STATE['session']) / 'mod' / Path(slot['dir']).name / slot['inner']
    if slot.get('modified') and edited.is_file():
        return xboxsave.encode(edited.read_bytes(), ps5, xbox_keys(), xboxsave.XBOX)
    return xboxsave.convert(ps5, xbox_keys(), xboxsave.XBOX, expect=slot_bytes(slot))


def xbox_zip(data):
    """The two blobs of an Xbox slot's container and a note, as a zip: (bytes, file name)."""
    import io
    h = xboxsave.parse_header(data)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.writestr('%s/%s' % (h.slot, xboxsave.BLOB_DATA), data)
        z.writestr('%s/%s' % (h.slot, xboxsave.BLOB_HEADER), xboxsave.save_game_header(data))
        z.writestr('README.txt', XBOX_NOTE.format(version=VERSION, slot=h.slot, title=h.title))
    return buf.getvalue(), '%s-xbox.zip' % h.slot


# ---------------- Saves from other platforms: Xbox Series, VIctory and Whiplash. EXPERIMENTAL, not tested there yet ----
# (docs/API.md, "Saves from other platforms"). engine/platforms.py finds the save in what the player has (a file, a slot
# folder, a profile zip, a backup) and writes an edited save back the way each platform takes it. The /api/platform/
# endpoints answer this computer only, as /api/xbox/ does; uploads and exports stay in the data folder's platform/
# folder, the newest PLATFORM_KEEP of each. Nothing is written to a game's own folders, and nothing goes anywhere.
import platforms

PLATFORM_KEEP = 12
PLATFORM_TARGETS = ('xbox', 'victory', 'whiplash', 'ps5-file', 'ps5-container')
PLATFORM_MODES = {'xbox': ('blobs',), 'victory': ('profile', 'alone', 'folder'), 'whiplash': ('backup', 'folder'),
                  'ps5-file': ('file',), 'ps5-container': ('container',)}
PLATFORM_NAMES = {'ps5': 'PS5', 'xbox': 'Xbox Series', 'victory': 'VIctory', 'whiplash': 'Whiplash'}
PLATFORM_README = {
    'victory': '''GTA VI story save for VIctory, made by Save Garage {version}: {what}.

EXPERIMENTAL: NOT TESTED ON VICTORY YET. Keep the zip VIctory makes of your saves before an import.

1. Put this zip in the Saves folder beside game_scarlett_master.exe (where F1 > EXPORT SAVE puts its zips).
2. In the game, press F1 > IMPORT SAVE and pick this zip.
3. Close the game and start it again. VIctory puts the import in place at the start, after zipping your old saves into
   the Saves folder ("backup before import ..."). No new "backup before import" zip there means the import didn't run,
   and the game is still on your old saves: import again and restart.
4. Open Load Game and load this save ({what}) before you play. The game rewrites its Autosave as you play, and
   loading another save brings back that save's look. Once it is loaded, save to a manual slot.

Save Garage dates an edited save with the time you made it, so it is the newest save the game lists.

{keeps}
''',
    'victory-folder': '''GTA VI story save, made by Save Garage {version}: {what}.

EXPERIMENTAL: NOT TESTED ON VICTORY OR WHIPLASH YET. Keep a copy of your saves folder first.

The zip holds one slot's folder, {folder}, with a newer version (v{n}) than the
one you have. With the game closed, copy the 7952987A folder in this zip into the game's data folder (the one that holds
7952987A), and let it merge with the folders there or replace that slot's folder. The game reads the newest version.
''',
    'whiplash': '''GTA VI story save for Whiplash, made by Save Garage {version}: {what}.

EXPERIMENTAL: NOT TESTED ON WHIPLASH YET.

This is your backup of the game's 7952987A folder with that one save changed: {keeps}
1. Close the game.
2. In the game's data folder, rename the 7952987A folder (to 7952987A-before, for example), so you keep it.
3. Put the 7952987A folder from this zip in its place.
4. Start the game and load the save. To go back, delete the new folder and give the old one its name again.

A build with VIctory's F1 > IMPORT SAVE can import this zip instead: put it in the Saves folder beside the game.
''',
    'xbox': '''GTA VI story save in the Xbox Series format, made by Save Garage {version}: {what}.

EXPERIMENTAL: NOT TESTED ON AN XBOX.

{slot}/Save Game Data      the save: the game's ASAV container, version 2 (Xbox)
{slot}/Save Game Header    the 296-byte header the game keeps next to it

On an Xbox the game keeps these two blobs in a connected-storage container named {slot}. There is no known way yet to
copy a save to or from a retail Xbox Series console, so this is for tools that can, now or later.
'''}


def platform_dir():
    return DATA / 'platform'


def platform_prune(root, keep=PLATFORM_KEEP):
    kept = sorted((p for p in root.glob('*') if XBOX_ID_RE.fullmatch(p.name)), key=lambda p: p.stat().st_mtime, reverse=True)
    for p in kept[keep:]:
        shutil.rmtree(p, ignore_errors=True)


def platform_status():
    return dict(xbox_status(), maxUpload=platforms.MAX_UPLOAD, platforms=list(platforms.PLATFORMS), targets=list(PLATFORM_TARGETS))


def platform_store(name, data):
    """Keep an upload (a file or a zip) and say what it is (platforms.inspect: no key needed)."""
    name = str(name or '')[-200:]
    info = platforms.inspect(name, data)
    root = platform_dir() / 'uploads'
    uid = secrets.token_hex(12)
    d = root / uid
    d.mkdir(parents=True)
    (d / 'upload.bin').write_bytes(data)
    public = dict(info, id=uid, fileName=name.replace('\\', '/').rsplit('/', 1)[-1], created=int(time.time()))
    (d / 'info.json').write_text(json.dumps(public), 'utf-8')
    platform_prune(root)
    return public


def platform_upload(uid):
    d = platform_dir() / 'uploads' / str(uid)
    if not isinstance(uid, str) or not XBOX_ID_RE.fullmatch(uid) or not (d / 'info.json').is_file():
        raise Fail('platform_no_upload')
    info = json.loads((d / 'info.json').read_text('utf-8'))
    return (d / 'upload.bin').read_bytes(), info


def platform_public(got, info, base=None):
    """What state.platform shows of a save opened from another platform (docs/API.md)."""
    out = {'source': got['platform'], 'platforms': got['platforms'], 'kind': got['kind'], 'slot': got['slot'],
           'name': got['name'], 'title': got.get('title'), 'container': got.get('container') is not None,
           'fileName': info.get('fileName'), 'experimental': True, 'tested': False, 'base': None}
    if base is not None:
        out['base'] = {'kind': info.get('kind'), 'profile': info.get('profile'),
                       'saves': [{k: s.get(k) for k in ('slot', 'name', 'title', 'percent', 'supported')} for s in info.get('saves', [])]}
    return out


def platform_keep(dest, filename, jsav, platform):
    """Keep what a save opened with platform info needs to go back: its container and profile, in dest/platform/."""
    d = dest / 'platform'
    d.mkdir()
    if platform.get('container'):
        (d / 'container.asav').write_bytes(platform['container'])
    if platform.get('base'):
        (d / 'base.zip').write_bytes(platform['base'])
    # the save the container holds: the one opened now, or, for a save edited earlier and opened again, the one it was
    # opened from first (an export of the edited save must never fall back on the container's 1-to-1 copy)
    sha = platform['containerSha256'] if 'containerSha256' in platform else \
        hashlib.sha256(jsav).hexdigest() if platform.get('container') else None
    info = dict(platform['info'], jsavSha256=sha)
    (d / 'info.json').write_text(json.dumps(info), 'utf-8')
    return {k: v for k, v in info.items() if k != 'jsavSha256'}


def platform_reload(folder):
    """The platform info of a save edited on this computer, to open it again with it (local-reopen)."""
    d = folder / 'platform'
    try:
        info = json.loads((d / 'info.json').read_text('utf-8'))
    except (OSError, ValueError):
        return None
    if not isinstance(info, dict):
        return None
    container = (d / 'container.asav').read_bytes() if (d / 'container.asav').is_file() else None
    base = (d / 'base.zip').read_bytes() if (d / 'base.zip').is_file() else None
    sha = info.pop('jsavSha256', None)
    return {'info': info, 'container': container, 'base': base, 'containerSha256': sha}


def platform_from_backup(folder, name, data, subtitle):
    """A PS5 save opened on its own from a download on this computer keeps the game's own container (its
    save.container, else the download's orig/<image>), so it can go to another platform 1 to 1."""
    try:
        container = (folder / 'save.container').read_bytes() if (folder / 'save.container').is_file() else None
        if container is None:
            image = folder.name if folder.name.startswith('sdimg_') else ('sdimg_sce_sdmemory' if name == 'memory.dat' else 'sdimg_SAVEDATA' + name)
            cand = source_snapshot(folder.parent.parent) / 'orig' / image
            container = cand.read_bytes() if cand.is_file() else None
        if container is None:
            return None
        h = xboxsave.parse_header(container)
    except (OSError, xboxsave.XboxSaveError):
        return None
    got = {'platform': 'ps5', 'platforms': ['ps5'], 'kind': 'download', 'slot': h.slot, 'name': name, 'title': subtitle,
           'container': container}
    return {'info': platform_public(got, {'fileName': name}), 'container': container, 'base': None}


def platform_open(uid, save_id, source=None):
    """Open one save of an upload in the editor, as a local file with its platform. source: where the player says it
    comes from, one of the upload's platforms (the file alone can't tell an Xbox, VIctory or Whiplash save apart: a
    title-folder backup may be VIctory's as well as Whiplash's); else the one inspect gives."""
    if JOB['status'] == 'running' or STATE.get('localEdit'):
        raise Fail('busy')                          # a file open on its own is closed first, as for every local file
    data, info = platform_upload(uid)
    got = platforms.extract(info.get('fileName') or '', data, save_id, xbox_keys())
    if source is not None:
        if source not in got['platforms']:
            raise Fail('bad_request')
        got['platform'] = source
    base = data if got.get('profile') is not None else None
    public = platform_public(got, info, base)
    open_decrypted(got['name'], got['jsav'], got.get('title') or '', {'info': public, 'container': got.get('container'), 'base': base})


def platform_source(body):
    """The save an export starts from: the file open on its own, or a save of the PS5 download (body['file'])."""
    if STATE.get('localEdit'):
        if body.get('selectionId') != STATE.get('selectionId'):
            raise Fail('selection_changed')
        sl = STATE['slots'][0]
        sess = Path(STATE['session'])
        kept = platform_reload(sess) or {}
        info = kept.get('info') or {}
        jsav = local_result(sl).read_bytes()
        slot = info.get('slot') or (xboxsave.AUTOSAVE_SLOT if sl['inner'] == 'memory.dat' else sl['inner'])
        return {'jsav': jsav, 'slot': slot, 'title': info.get('title') or sl.get('subtitle') or '', 'container': kept.get('container'),
                'containerSha256': kept.get('containerSha256'), 'base': kept.get('base'), 'source': info.get('source') or 'ps5',
                'name': sl['inner']}
    if JOB['status'] == 'running':
        raise Fail('busy')
    sl = slot_by_file(body.get('file') or '') if STATE['session'] else None
    if not sl:
        raise Fail('no_slot')
    original = slot_bytes(sl)
    edited = Path(STATE['session']) / 'mod' / Path(sl['dir']).name / sl['inner']
    jsav = edited.read_bytes() if sl.get('modified') and edited.is_file() else original
    container = download_container(sl)
    slot = xboxsave.AUTOSAVE_SLOT if sl['inner'] == 'memory.dat' else sl['inner']
    return {'jsav': jsav, 'slot': slot, 'title': sl.get('subtitle') or '', 'container': container,
            'containerSha256': hashlib.sha256(original).hexdigest() if container else None, 'base': None, 'source': 'ps5',
            'name': sl['inner']}


def platform_base(body, src):
    """The profile an export writes into: an upload the page names (body['base']), the one the save came from
    ('source', the default), or none ('none')."""
    b = body.get('base', 'source')
    if b == 'none':
        return None, None
    if b == 'source' or b is None:
        data = src.get('base')
        if data is None:
            return None, None
    else:
        data, info = platform_upload(b)
        if info.get('kind') not in ('profile', 'backup'):
            raise Fail('platform_not_a_profile')
    z, members = platforms.zip_members(data)
    return platforms.read_profile(z, members), data


def platform_percent(jsav):
    """The 100% checklist figure of a save, for a header made from nothing."""
    try:
        import checklist
        o = checklist.read(jsav, items=False)['overall']
        v = o.get('stored') if o.get('stored') is not None else o.get('computed')
        return float(v) if v is not None else 0.0
    except Exception:
        return 0.0


def platform_export(body):
    """Write the save for a platform (docs/API.md): the file kept in the data folder's platform/exports/, and what the
    page shows about it."""
    target = body.get('target')
    if target not in PLATFORM_TARGETS:
        raise Fail('bad_request')
    mode = body.get('mode') or None
    if mode is not None and mode not in PLATFORM_MODES[target]:
        raise Fail('bad_request')
    src = platform_source(body)
    dest = body.get('slot') or src['slot']
    if not isinstance(dest, str) or not platforms.STORY_RE.fullmatch(dest):
        raise Fail('platform_bad_slot')
    jsav = src['jsav']
    if target == 'ps5-file':
        # ending where its JSON does, with the zero bytes the game writes after it (money.jsav_padding): a save of a
        # PS5 download that an edit made shorter keeps its old length, and /api/recover-slot takes at most 17 zero bytes
        # there
        data, name = money.repad(jsav), xboxsave.name_for(dest)
        summary = {'how': 'file'}
    else:
        if target == 'ps5-container' and dest == xboxsave.AUTOSAVE_SLOT and len(jsav) > savedit.AUTOSAVE_MAX:
            raise Fail('save_autosave_too_big', '%d bytes, at most %d' % (len(jsav), savedit.AUTOSAVE_MAX))
        keys = xbox_keys()
        if keys is None:
            raise Fail('xbox_keys_missing')
        profile, _ = platform_base(body, src) if target in ('victory', 'whiplash') else (None, None)
        if mode is None:
            mode = {'xbox': 'blobs', 'ps5-container': 'container', 'victory': 'profile' if profile is not None else None,
                    'whiplash': 'backup' if profile is not None else 'folder'}[target]
            if mode is None:
                raise Fail('platform_need_profile')
        if mode in ('profile', 'backup') and profile is None:
            raise Fail('platform_need_profile')
        container = src.get('container')
        unchanged = container is not None and src.get('containerSha256') == hashlib.sha256(jsav).hexdigest()
        template = None
        if container is None and profile is not None:
            found = next((s for s in platforms.profile_saves(profile) if s['slot'] == dest and s['asav']), None)
            template = found['asav'] if found else None
        version = xboxsave.PS5 if target == 'ps5-container' else xboxsave.XBOX
        asav = platforms.make_asav(jsav, keys, dest, version, container=container, original=jsav if unchanged else None,
                                   template=template, title=src['title'],
                                   percent=platform_percent(jsav) if container is None and template is None else None)
        fresh = target in ('victory', 'whiplash') and not (unchanged and dest == src['slot'])
        if fresh:          # 1.52.0: an edited save dated now, so the game lists it as the newest (platforms.newest)
            asav = platforms.newest(asav, jsav, keys)
        h = xboxsave.parse_header(asav)
        what = '%s, "%s"' % (dest, h.title)
        if target == 'xbox':
            data, summary = platforms.xbox_zip(asav, dest, jsav, keys, PLATFORM_README['xbox'].format(version=VERSION, what=what, slot=dest))
            name = '%s-xbox.zip' % dest
        elif target == 'ps5-container':
            data, summary = platforms.ps5_container(asav, jsav, keys)
            name = xboxsave.name_for(dest)
        elif mode == 'folder':
            folder = platforms.TITLE_ID + '/' + platforms.SAVES + platforms.container_folder(dest)
            readme = PLATFORM_README['victory-folder'].format(version=VERSION, what=what, folder=folder,
                                                               n=platforms.folder_version(profile, dest))
            data, summary = platforms.slot_folder_zip(asav, dest, jsav, keys, profile, readme)
            name = 'Save Garage - %s folder.zip' % dest
        elif target == 'victory':
            keeps = ('It keeps your other saves and your VIctory profile as they were in the zip you gave Save Garage.'
                     if mode == 'profile' else
                     'It holds only this save: VIctory replaces all your saves with it, and makes a new profile.')
            readme = PLATFORM_README['victory'].format(version=VERSION, what=what, keeps=keeps)
            data, summary = platforms.victory_import(asav, dest, jsav, keys, profile if mode == 'profile' else None, readme)
            name = 'Save Garage - %s for VIctory.zip' % dest
        else:
            readme = PLATFORM_README['whiplash'].format(version=VERSION, what=what,
                                                         keeps='every other save, your profile and storage stay as they were in it.')
            data, summary = platforms.whiplash_backup(asav, dest, jsav, keys, profile, readme)
            name = 'Save Garage - %s for Whiplash.zip' % dest
        summary.update(title=h.title, header='container' if container is not None else 'template' if template is not None else 'made',
                       unchanged=unchanged and dest == src['slot'], time=h.time, dated=fresh)
    root = platform_dir() / 'exports'
    eid = secrets.token_hex(12)
    d = root / eid
    d.mkdir(parents=True)
    (d / 'file').write_bytes(data)
    out = {'id': eid, 'name': name, 'size': len(data), 'target': target, 'mode': mode, 'slot': dest, 'from': src['slot'],
           'source': src['source'], 'summary': summary, 'experimental': True, 'tested': False, 'created': int(time.time())}
    (d / 'info.json').write_text(json.dumps(out), 'utf-8')
    platform_prune(root)
    return out


def platform_download(eid):
    d = platform_dir() / 'exports' / str(eid)
    if not isinstance(eid, str) or not XBOX_ID_RE.fullmatch(eid) or not (d / 'info.json').is_file():
        raise Fail('platform_no_export')
    info = json.loads((d / 'info.json').read_text('utf-8'))
    return (d / 'file').read_bytes(), info


def content_disposition(name):
    """attachment, with an ASCII name and the exact one in RFC 5987 form."""
    from urllib.parse import quote
    plain = re.sub(r'[^A-Za-z0-9 ._()-]', '_', name) or 'save'
    return 'attachment; filename="%s"; filename*=UTF-8\'\'%s' % (plain, quote(name))


class H(BaseHTTPRequestHandler):
    server_version = "SaveGarage"

    def log_message(self, *a):
        pass

    def _send(self, code, obj=None, raw=None, ctype='application/json; charset=utf-8', headers=None):
        body = raw if raw is not None else json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        if 'Cache-Control' not in (headers or {}):
            self.send_header('Cache-Control', 'no-store')
        self.end_headers(); self.wfile.write(body)

    def _octets(self, n, limit=xboxsave.MAX_FILE, empty=False):
        """The request body as raw bytes: application/octet-stream, at most limit bytes."""
        if self.headers.get_content_type() != 'application/octet-stream' or not (0 if empty else 1) <= n <= limit:
            raise Fail('xbox_bad_upload', 'application/octet-stream, 1 to %d bytes' % limit)
        data = self.rfile.read(n) if n else b''
        if len(data) != n:
            raise Fail('xbox_bad_upload', 'the upload ended early')
        return data

    def _json_body(self, n):
        if not 0 < n <= 65536:
            raise Fail('bad_request')
        body = json.loads(self.rfile.read(n) or b'{}')
        if not isinstance(body, dict):
            raise Fail('bad_request')
        return body

    def _xbox(self, method, url, n=0):
        """The /api/xbox/ endpoints (docs/API.md, "Xbox saves"). This computer only, whatever SAVEGARAGE_ALLOW says."""
        path, q = url.path, parse_qs(url.query)
        try:
            try:
                local = ipaddress.ip_address(self.client_address[0]).is_loopback
            except ValueError:
                local = False
            if not local:
                return self._send(403, {'error': 'forbidden'})
            if method == 'GET' and path == '/api/xbox/status':
                return self._send(200, xbox_status())
            if method == 'GET' and path == '/api/xbox/jsav':          # an import's JSAV, for the local-file editor
                d = xbox_import_dir((q.get('id') or [''])[0])
                name = json.loads((d / 'info.json').read_text('utf-8'))['name']
                return self._send(200, raw=(d / 'save.jsav').read_bytes(), ctype='application/octet-stream',
                                  headers={'Content-Disposition': 'attachment; filename="%s"' % name})
            if method == 'POST' and path == '/api/xbox/inspect':      # what a file is; no key needed, nothing kept
                return self._send(200, xboxsave.detect(self._octets(n)))
            if method == 'POST' and path == '/api/xbox/import':
                return self._send(200, xbox_import(self._octets(n)))
            if method == 'POST' and path == '/api/xbox/export':
                if q.get('slot'):                                     # a slot of the PS5 download
                    if JOB['status'] == 'running':
                        raise Fail('busy')
                    data = xbox_export_slot(q['slot'][0])
                elif q.get('id'):                                     # an import, unchanged or with the edited JSAV
                    data = xbox_export_import(q['id'][0], self._octets(n, empty=True) if n else None)
                else:
                    raise Fail('bad_request')
                z, name = xbox_zip(data)
                return self._send(200, raw=z, ctype='application/zip',
                                  headers={'Content-Disposition': 'attachment; filename="%s"' % name})
            if method == 'GET' and path == '/api/platform/status':
                return self._send(200, platform_status())
            if method == 'POST' and path == '/api/platform/inspect':     # what a file or zip is, kept for open and export
                return self._send(200, platform_store((q.get('name') or [''])[0], self._octets(n, limit=platforms.MAX_UPLOAD)))
            if method == 'POST' and path == '/api/platform/open':        # one save of an upload, in the editor
                body = self._json_body(n)
                platform_open(body.get('id'), body.get('save'), body.get('platform'))
                return self._send(200, public_state())
            if method == 'POST' and path == '/api/platform/export':      # the save written for a platform
                return self._send(200, platform_export(self._json_body(n)))
            if method == 'GET' and path == '/api/platform/download':
                data, info = platform_download((q.get('id') or [''])[0])
                return self._send(200, raw=data, ctype='application/zip' if info['name'].endswith('.zip') else 'application/octet-stream',
                                  headers={'Content-Disposition': content_disposition(info['name'])})
            if method == 'POST' and path == '/api/xbox/keys':
                if self.headers.get_content_type() == 'application/octet-stream':
                    if n > xboxsave.MAX_KEY_FILE:         # far bigger than the key file: say it's the wrong file, not "too big"
                        raise Fail('xbox_keys_unknown', 'file too big for the key file')
                    xbox_install_keys(self._octets(n, limit=xboxsave.MAX_KEY_FILE))
                else:
                    body = json.loads(self.rfile.read(n) or b'{}') if 0 < n <= 4096 else {}
                    if not isinstance(body, dict):
                        raise Fail('bad_request')
                    if body.get('forget') is True:
                        (xbox_dir() / 'keys.json').unlink(missing_ok=True)
                    elif body.get('fetch') is True:
                        xbox_fetch_keys()
                    else:
                        raise Fail('bad_request')
                return self._send(200, xbox_status())
            return self._send(404, {'error': 'not_found'})
        except xboxsave.XboxSaveError as e:
            return self._send(409, {'error': e.code, 'detail': e.detail})
        except Fail as e:
            return self._send(409, {'error': e.code, 'detail': str(e.detail)})
        except (KeyError, ValueError) as e:
            return self._send(400, {'error': 'bad_request', 'detail': repr(e)[:300]})
        except Exception as e:
            return self._send(500, {'error': 'internal', 'detail': scrub(repr(e))[:300]})

    def _local_only(self, token=True):
        REQUEST.loopback = False
        try:                                    # only clients from SAVEGARAGE_ALLOW networks
            client = ipaddress.ip_address(self.client_address[0])
        except ValueError:
            return False
        REQUEST.loopback = client.is_loopback
        path = urlsplit(self.path).path
        if not client.is_loopback and (path.startswith('/api/local-') or path in
                ('/api/open-history', '/api/recover-slot', '/api/offline-backups', '/api/open-backup-slot')
                or (getattr(self, 'command', '') == 'POST' and path.startswith('/api/outfit-art'))   # writes to the data folder
                or (STATE.get('localEdit') and path.startswith('/api/'))):
            return False
        if not any(client in net for net in ALLOW_NETS):
            return False
        host = (self.headers.get('Host') or '').split(':')[0]
        if host not in OK_HOSTS:
            return False
        o = self.headers.get('Origin')
        if o and re.fullmatch(r'https?://(%s)(:\d+)?' % '|'.join(re.escape(h) for h in OK_HOSTS), o) is None:
            return False
        return not (token and TOKEN) or self._has_token()      # no desktop token set: nothing more to check

    def _has_token(self):
        """With SAVEGARAGE_TOKEN set: whether the request carries it, as the X-SaveGarage-Token header or the cookie."""
        if not TOKEN:
            return True
        got = self.headers.get('X-SaveGarage-Token')
        if got is None:
            for part in (self.headers.get('Cookie') or '').split(';'):
                name, _, value = part.strip().partition('=')
                if name == COOKIE:
                    got = value
                    break
        return got is not None and secrets.compare_digest(got.encode('utf-8', 'replace'), TOKEN.encode('ascii'))

    def _start_session(self, given):
        """GET /?sg_token=<token>: a desktop app opens the page with its token. Sets the session cookie and goes on to
        the page, so the token doesn't stay in the address bar."""
        if not self._local_only(token=False) or not secrets.compare_digest(given.encode('utf-8', 'replace'), TOKEN.encode('ascii')):
            return self._send(403, {'error': 'forbidden'})
        self.send_response(303)
        self.send_header('Location', '/')
        self.send_header('Set-Cookie', '%s=%s; Path=/; HttpOnly; SameSite=Strict' % (COOKIE, TOKEN))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', '0')
        self.end_headers()

    def do_GET(self):
        url = urlsplit(self.path)
        path = url.path
        if TOKEN and path == '/' and 'sg_token' in parse_qs(url.query):
            return self._start_session(parse_qs(url.query)['sg_token'][0])
        if not self._local_only():
            if TOKEN and not path.startswith('/api/') and self._local_only(token=False):
                return self._send(403, raw=CLOSED_PAGE, ctype='text/html; charset=utf-8')
            return self._send(403, {'error': 'forbidden'})
        if path.startswith(('/api/xbox/', '/api/platform/')):
            return self._xbox('GET', url)
        if path == '/api/local-file':
            with LOCK:
                if (not STATE.get('localEdit') or parse_qs(url.query).get('selectionId') != [STATE['selectionId']]):
                    return self._send(409, {'error': 'selection_changed'})
                return self._send(200, raw=local_result(STATE['slots'][0]).read_bytes(), ctype='application/octet-stream')
        if path == '/api/offline-backups':
            backups = offline_backups()
            query = parse_qs(url.query)
            if 'backup' in query:
                session = _resolve_offline_session(query['backup'][0])
                if session is None:
                    return self._send(404, {'error': 'bad_slot'})
                saves = backup_saves(session)
                return self._send(200, {'slots': {name: s['title'] for name, s in saves.items()},
                                        'savedAt': {name: s['savedAt'] for name, s in saves.items()}})
            ordered = sorted(backups, key=lambda key: (key.split('/')[1], key), reverse=True)
            recoveries = [{'id': key + '/' + copy.name, 'date': key.split('/')[1], 'created': int(recovery_made(copy))}
                          for key in ordered for copy in recovery_copies(backups[key])]
            sent = [key.split('/')[1] for key in ordered if (backups[key] / 'uploaded').exists()]
            return self._send(200, {'backups': ordered, 'recoveries': recoveries, 'sent': sent})
        if path == '/api/drafts':                  # the unsaved edits kept for the saves open now (drafts.py)
            keys = [k for k in parse_qs(url.query).get('keys', [''])[0].split(',') if k][:64]
            mine = draft_keys()
            return self._send(200, {'drafts': draft_store().get([k for k in keys if k in mine])})
        if path == '/api/local-library':
            return self._send(200, {'files': local_edit_files()})
        if path == '/api/local-history':
            with LOCK:
                history = snapshot_history()
                recoveries = [{'id': recovery_key(copy), 'date': date, 'created': int(recovery_made(copy))}
                                  for date in sorted(history, reverse=True) for copy in recovery_copies(history[date])]
                return self._send(200, {'sessions': sorted(history, reverse=True), 'recoveries': recoveries,
                                            'sent': [k for k, p in history.items() if (p / 'uploaded').exists()]})
        if path == '/api/update/notes':                # the latest release's notes, as plain text, for the update prompt
            return self._send(200, UPDATER.notes())
        if path == '/api/state':
            LAST_SEEN['t'] = time.time()
            return self._send(200, public_state(polling=parse_qs(url.query).get('verifyBackup') != ['1']))
        if path == '/api/savedata':                     # browse any section of the save
            q = parse_qs(url.query)
            slot = slot_by_file((q.get('file') or [''])[0]) if STATE['session'] else None
            if not slot:
                return self._send(404, {'error': 'no_slot'})
            try:
                import savebrowse
                b = slot_bytes(slot)
                if not q.get('section'):
                    return self._send(200, {'sections': savebrowse.sections(b)})
                p = json.loads((q.get('path') or ['[]'])[0])
                if not isinstance(p, list) or not all(isinstance(x, (str, int)) for x in p):
                    raise ValueError('bad path')
                offset = int((q.get('offset') or ['0'])[0])
                if offset < 0:                  # a slice from the end, not a page of members
                    raise ValueError('bad offset')
                return self._send(200, savebrowse.node(b, int(q['section'][0], 16), p, offset, 200))
            except Exception as e:
                return self._send(400, {'error': 'bad_request', 'detail': repr(e)[:300]})
        if path == '/api/world':                        # time of day, health and armour, the characters, levels, capacities, the map and the position (the Teleport tab, while savedit.TELEPORT is on)
            slot = slot_by_file((parse_qs(url.query).get('file') or [''])[0]) if STATE['session'] else None
            if not slot:
                return self._send(404, {'error': 'no_slot'})
            try:
                import world, player, levels, growth, fog, teleport, radio, phonecontacts
                b = slot_bytes(slot)
                out = world.read(b)
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
            out['errors'] = {}
            mods = (('player', player), ('levels', levels), ('growth', growth), ('fog', fog), ('radio', radio), ('contacts', phonecontacts)) \
                + ((('teleport', teleport),) if savedit.TELEPORT else ())
            for key, mod in mods:   # each on its own: one that can't be read leaves the rest working
                try:
                    out[key] = mod.read(b)
                except Exception as e:
                    out[key], out['errors'][key] = None, repr(e)[:200]
            return self._send(200, out)
        if path == '/api/teleport/ground':              # where a marker on the Teleport tab's map puts the player (no save needed, nothing written)
            if not savedit.TELEPORT:
                return self._send(404, {'error': 'not_found'})
            q = parse_qs(url.query)
            try:
                import teleport
                x, y = (float((q.get(a) or [''])[0]) for a in ('x', 'y'))
                level = (q.get('level') or ['street'])[0]
                if level not in teleport.LEVELS:
                    raise ValueError(level)
                return self._send(200, dict(teleport.ground(x, y, level), problem=None))
            except ValueError:
                return self._send(400, {'error': 'bad_request'})
            except Exception as e:
                import featurelib
                if isinstance(e, featurelib.FeatureError):      # out_of_range, teleport_water, teleport_no_ground: said on the page
                    return self._send(200, {'problem': str(e)})
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        if path == '/api/completion':                   # the Completion tab: stunts and their counters
            slot = slot_by_file((parse_qs(url.query).get('file') or [''])[0]) if STATE['session'] else None
            if not slot:
                return self._send(404, {'error': 'no_slot'})
            try:
                b = slot_bytes(slot)
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
            # each part on its own: one a save can't show yet (an early save lacks some records) leaves the rest working
            out, errors = {}, {}
            for key, fn in completion_readers(b, out):
                try:
                    out[key] = fn()
                except Exception as e:
                    out[key], errors[key] = None, repr(e)[:200]
            out['errors'] = errors
            return self._send(200, out)
        if path == '/api/completion/reapply':           # done lines the same pick would still change (reapply.py)
            slot = slot_by_file((parse_qs(url.query).get('file') or [''])[0]) if STATE['session'] else None
            if not slot:
                return self._send(404, {'error': 'no_slot'})
            try:
                import reapply
                return self._send(200, {'lines': cached(('reapply', slot['file']), lambda: reapply.check(slot_bytes(slot)))})
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        if path == '/api/trophies':                   # the Trophies tab: each story trophy's state and what can be set
            slot = slot_by_file((parse_qs(url.query).get('file') or [''])[0]) if STATE['session'] else None
            if not slot:
                return self._send(404, {'error': 'no_slot'})
            try:
                import trophydata
                return self._send(200, trophydata.read(slot_bytes(slot)))
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        if path == '/api/items/catalog':               # every item the Wardrobe and gear section can add (static)
            try:
                return self._send(200, raw=item_catalog())
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        if path == '/api/garments':                    # the clothing catalogue (static, no save needed, nothing written)
            try:
                return self._send(200, raw=garment_catalog())
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        if path == '/api/garment-names':              # the garments' names in the page's language (static, display only)
            try:
                lang = (parse_qs(url.query).get('lang') or [''])[0]
                return self._send(200, raw=garment_names(lang if re.fullmatch(r'[a-zA-Z]{2}(?:-[A-Za-z]{2})?', lang) else 'en'))
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        if path == '/api/models3d':                    # 3D: where the Save Garage 3D models are (static)
            return self._send(200, models3d.index(CFG))
        if path == '/api/outfit-art':                  # local user-supplied outfit screenshots (read only, never cached)
            try:
                return self._send(200, outfit_art_manifest())
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        if path.startswith('/api/outfit-art/'):
            got = outfit_art_file(path[len('/api/outfit-art/'):])
            if not got:
                return self._send(404, {'error': 'not_found'})
            return self._send(200, raw=got[0], ctype=got[1], headers={'X-Content-Type-Options': 'nosniff'})
        if path == '/api/items':                       # what each character of this save has of the catalogue
            slot = slot_by_file((parse_qs(url.query).get('file') or [''])[0]) if STATE['session'] else None
            if not slot:
                return self._send(404, {'error': 'no_slot'})
            try:
                return self._send(200, slot_items(slot))
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        if path == '/api/modded-looks':               # Saved outfits' Tryhard and modded looks (moddedlooks.py): no save read
            try:
                import moddedlooks
                return self._send(200, moddedlooks.read())
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        if path in ('/api/outfit-editor', '/api/outfit-editor/export'):   # the outfit editor's data, or one slot as JSON
            q = parse_qs(url.query)
            slot = slot_by_file((q.get('file') or [''])[0]) if STATE['session'] else None
            if not slot:
                return self._send(404, {'error': 'no_slot'})
            try:
                import outfiteditor
                if path == '/api/outfit-editor':          # read once a save (the page asks again after each save and undo)
                    return self._send(200, cached(('outfitEditor', slot['file']), lambda: outfiteditor.read(slot_bytes(slot))))
                return self._send(200, outfiteditor.export(slot_bytes(slot), (q.get('who') or [''])[0], (q.get('slot') or [''])[0]))
            except Exception as e:
                code = str(e) if type(e).__name__ == 'FeatureError' else 'internal'
                return self._send(400 if code != 'internal' else 500, {'error': code, 'detail': repr(e)[:300]})
        if path == '/api/story-hair':                  # Lucia's story hairstyle now, and with ?style= what a swap would change (storyhair.py)
            q = parse_qs(url.query)
            slot = slot_by_file((q.get('file') or [''])[0]) if STATE['session'] else None
            if not slot:
                return self._send(404, {'error': 'no_slot'})
            try:
                import storyhair
                import featurelib as _fl
                out = storyhair.read(slot_bytes(slot))
                style = (q.get('style') or [''])[0]
                if style:                                 # nothing is written
                    try:
                        out['preview'] = storyhair.preview(slot_bytes(slot), {'lucia': {'style': style, 'colour': (q.get('colour') or ['keep'])[0]}})
                    except _fl.FeatureError as e:
                        out['refused'] = str(e)
                return self._send(200, out)
            except Exception as e:
                code = str(e) if type(e).__name__ == 'FeatureError' else 'internal'
                return self._send(400 if code != 'internal' else 500, {'error': code, 'detail': repr(e)[:300]})
        if path == '/api/equip':                       # look an item hash up for one character, and preview equipping it (equip.py)
            q = parse_qs(url.query)
            slot = slot_by_file((q.get('file') or [''])[0]) if STATE['session'] else None
            if not slot:
                return self._send(404, {'error': 'no_slot'})
            try:
                import equip
                import featurelib as _fl
                who, h = (q.get('who') or [''])[0], (q.get('hash') or [''])[0]
                out = {'item': cached(('equip', slot['file'], who, h), lambda: equip.inspect(slot_bytes(slot), who, h))}
                mode = (q.get('mode') or [''])[0]
                if mode in ('equip', 'unequip'):          # what applying it would do (nothing is written)
                    edit = {who: {mode: [h], 'addIfMissing': (q.get('add') or [''])[0] == '1',
                                  'acknowledgeUnverified': (q.get('ack') or [''])[0] == '1'}}
                    if mode == 'unequip' and (q.get('kept') or [''])[0] == '1':
                        edit[who]['takeOffKept'] = True      # the Outfit editor's "Take off" (an unequip only, equip.py)
                    try:
                        out['preview'] = equip.preview(slot_bytes(slot), edit)
                    except _fl.FeatureError as e:
                        out['refused'] = str(e)
                return self._send(200, out)
            except Exception as e:
                code = str(e) if type(e).__name__ == 'FeatureError' else 'internal'
                return self._send(400 if code != 'internal' else 500, {'error': code, 'detail': repr(e)[:300]})
        if path == '/api/garage/mods':                 # the Garage mod editor's slots and options for some models (static data)
            try:
                import garage
                models = [x for v in parse_qs(url.query).get('model') or [] for x in v.split(',') if x][:400]
                return self._send(200, garage.mod_catalogue(models))
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        if path == '/api/garage/partswap':             # the Mod shop's parts from other cars for a model (static data;
            try:                                       # garage.py PARTS FROM OTHER CARS, EXPERIMENTAL)
                import garage
                q = parse_qs(url.query)
                model, donor = (q.get('model') or [''])[0], (q.get('donor') or [None])[0]
                return self._send(200, garage.partswap_catalogue(model, donor))
            except Exception as e:
                code = str(e) if type(e).__name__ == 'FeatureError' else 'internal'
                return self._send(400 if code != 'internal' else 500, {'error': code, 'detail': repr(e)[:300]})
        if path == '/api/wardrobe-check':              # an earlier clothing edit missing from this download (wardrobecheck.py)
            try:
                return self._send(200, wardrobe_check())
            except Fail as e:
                return self._send(404, {'error': e.code})
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        if path == '/api/cloud-check':                 # Check my saves for cloud problems (cloudcheck.py): nothing is changed
            try:
                return self._send(200, cloud_check())
            except Fail as e:
                return self._send(404, {'error': e.code})
        if path == '/api/garage':                      # the Garage section: vehicles, spots, properties, the model catalogue
            slot = slot_by_file((parse_qs(url.query).get('file') or [''])[0]) if STATE['session'] else None
            if not slot:
                return self._send(404, {'error': 'no_slot'})
            try:
                return self._send(200, raw=slot_garage(slot))
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        if path in ('/api/slot', '/api/stats'):       # detail data for the editor
            slot = slot_by_file((parse_qs(url.query).get('file') or [''])[0]) if STATE['session'] else None
            if not slot:
                return self._send(404, {'error': 'no_slot'})
            try:
                if path == '/api/slot':
                    return self._send(200, slot_detail(slot))
                return self._send(200, raw=slot_stats(slot))
            except Exception as e:
                return self._send(500, {'error': 'internal', 'detail': repr(e)[:300]})
        base, rel = UI, path.lstrip('/')
        f = (base / (rel or 'index.html')).resolve()
        if base.resolve() not in f.parents or not f.is_file():
            return self._send(404, {'error': 'not_found'})
        data = f.read_bytes()
        # version the script and stylesheet URLs so an update is never served from a stale browser cache. This covers a
        # page that loads; a page left open across Restart now reloads itself when /api/state reports another version
        # (ui/app.js, onState, issue #84), and reads the version it is from out of app.js's own ?v=.
        if f.name == 'index.html':
            data = re.sub(rb'(src|href)="([^"?]+\.(?:js|css))"',
                          rb'\1="\2?v=' + VERSION.encode() + rb'"', data)
        headers = {'X-Content-Type-Options': 'nosniff'}
        if f.suffix == '.html':                          # engine/models3d.py: the page's one policy (Teleport map, View in 3D)
            headers.update({'Content-Security-Policy': models3d.page_csp(data, CFG), 'Referrer-Policy': 'no-referrer'})
        ctype = STATIC_TYPES.get(f.suffix.lower()) or mimetypes.guess_type(str(f))[0] or 'application/octet-stream'
        self._send(200, raw=data, ctype=ctype + ('; charset=utf-8' if f.suffix in ('.html', '.js', '.mjs', '.css') else ''), headers=headers)

    def do_POST(self):
        if not self._local_only():
            return self._send(403, {'error': 'forbidden'})
        try:
            n = int(self.headers.get('Content-Length') or 0)
            if urlsplit(self.path).path.startswith(('/api/xbox/', '/api/platform/')):
                return self._xbox('POST', urlsplit(self.path), n)
            if urlsplit(self.path).path == '/api/outfit-art':     # a screenshot the user picked, kept in <DATA>/outfit-art/
                if self.headers.get_content_type() != 'application/octet-stream' or not 0 < n <= OUTFIT_ART_MAX:
                    raise Fail('bad_request')
                data = self.rfile.read(n)
                if len(data) != n:
                    raise Fail('bad_request')
                key = parse_qs(urlsplit(self.path).query).get('key', [''])[0]
                return self._send(200, outfit_art_save(key, data))
            if urlsplit(self.path).path == '/api/local-open':
                if self.headers.get_content_type() != 'application/octet-stream' or not 0 < n <= MAX_RECOVERY:
                    raise Fail('invalid_recovery_file')
                data = self.rfile.read(n)
                if len(data) != n:
                    raise Fail('invalid_recovery_file')
                open_decrypted(parse_qs(urlsplit(self.path).query).get('name', [''])[0], data)
                return self._send(200, public_state())
            if urlsplit(self.path).path == '/api/recover-slot':
                if STATE.get('localEdit'):
                    raise Fail('selection_changed')
                if self.headers.get_content_type() != 'application/octet-stream' or not 0 < n <= MAX_RECOVERY:
                    raise Fail('invalid_recovery_file')
                query = parse_qs(urlsplit(self.path).query)
                name = query.get('file', [''])[0]
                selection = query.get('selectionId', [''])[0]
                if not selection or selection != STATE.get('selectionId'):
                    raise Fail('selection_changed')
                if not slot_by_file(name):
                    raise Fail('bad_slot')
                source_name = query.get('source', [''])[0]
                if not re.fullmatch(r'SARC[0-9]{4}|memory\.dat', source_name):
                    raise Fail('invalid_recovery_file')
                cross_type = (source_name == 'memory.dat') != (inner_name(name) == 'memory.dat')
                if cross_type and query.get('confirmTypeChange') != ['1']:
                    raise Fail('invalid_recovery_file')
                data = self.rfile.read(n)
                if len(data) != n:
                    raise Fail('invalid_recovery_file')
                return self._send(200, {'job': start_job('recover', lambda: job_recover(name, selection, data))})
            if urlsplit(self.path).path == '/api/drafts' and n > 2 * drafts.MAX_DRAFT:
                left = n if n <= 64 * drafts.MAX_DRAFT else 0      # read and dropped, so the answer reaches the page
                while left > 0:
                    got = self.rfile.read(min(left, 1 << 16))
                    if not got:
                        break
                    left -= len(got)
                raise Fail('draft_too_big')
            body = json.loads(self.rfile.read(n) or b'{}') if n else {}
            path = self.path.split('?')[0]
            if path == '/api/drafts':                  # one save's unsaved edits kept ({key, draft}), or dropped (draft null)
                if not isinstance(body, dict) or body.get('key') not in draft_keys():
                    raise Fail('bad_slot')       # only a save open now: a draft never lands on another save
                try:
                    if body.get('draft') is None:
                        draft_store().drop(body['key'])
                    else:
                        draft_store().put(body['key'], body.get('file'), body['draft'], body.get('count'), body.get('stunts'))
                except drafts.DraftError as e:
                    raise Fail('draft_too_big' if 'big' in str(e) else 'bad_request', str(e))
                except OSError as e:             # the data folder can't be written: the page keeps its own copy
                    raise Fail('draft_not_kept', repr(e))
                return self._send(200, {'ok': True})
            if path == '/api/outfit-art/remove':
                if not isinstance(body, dict):
                    raise Fail('bad_request')
                return self._send(200, outfit_art_remove(body.get('key')))
            if path == '/api/open-backup-slot':
                backup = body.get('backup')
                session = _resolve_offline_session(backup)
                name = body.get('name')
                saves = backup_saves(session) if session is not None else {}
                if not isinstance(name, str) or name not in saves:
                    raise Fail('bad_slot')
                folder = 'sdimg_sce_sdmemory' if name == 'memory.dat' else 'sdimg_SAVEDATA' + name
                with (session / 'dec' / folder / name).open('rb') as source:
                    data = source.read(MAX_RECOVERY + 1)
                title = saves[name]['title']
                open_decrypted(name, data, title, platform_from_backup(session / 'dec' / folder, name, data, title),
                               saved_at=saves[name]['savedAt'])
                return self._send(200, public_state())
            if path == '/api/local-reopen':
                entry = next((e for e in local_edit_files() if e['id'] == body.get('id')), None)
                if not entry:
                    raise Fail('bad_slot')
                saved = DATA / 'decrypted-edits' / entry['id'] / 'edited' / entry['name']
                if not 0 < saved.stat().st_size <= MAX_RECOVERY:
                    raise Fail('invalid_recovery_file')
                kept = platform_reload(DATA / 'decrypted-edits' / entry['id'])
                open_decrypted(entry['name'], saved.read_bytes(), (kept or {}).get('info', {}).get('title') or '',
                               kept, saved_at=entry['savedAt'])
                return self._send(200, public_state())
            if path == '/api/open-history':
                name = body.get('session')
                with LOCK:
                    if JOB['status'] == 'running' or STATE.get('localEdit'):
                        raise Fail('busy')
                    if not STATE.get('console'):
                        raise Fail('no_console')
                    if not isinstance(name, str) or not re.fullmatch(r'[0-9]{8}-[0-9]{6}(?:/[0-9a-f]{24})?', name):
                        raise Fail('bad_slot')
                    if not restore_session(selected_session=name):
                        raise Fail('incomplete_backup')
                    JOB.update(id=JOB['id'] + 1, kind=None, stage=None, status='idle', progress=None,
                               error=None, hint=None, log=[], needPower=False, accounts=None, wait=None)
                    CACHE.clear()
                return self._send(200, public_state())
            if path == '/api/local-close':
                close_decrypted(body.get('selectionId'))
                return self._send(200, public_state())
            if path == '/api/local-delete':
                delete_local_item(body.get('kind'), body.get('id'))
                return self._send(200, {'ok': True, 'state': public_state()})
            if STATE.get('localEdit'):
                if path not in ('/api/patch', '/api/preview', '/api/stunt-edits', '/api/cancel', '/api/quit', '/api/network',
                                '/api/restore', '/api/update/check', '/api/update/settings', '/api/update/restart', '/api/update/install',
                                '/api/outfit-editor/check', '/api/outfit-editor/import', '/api/garage/share',
                                '/api/garage/import'):
                    raise Fail('selection_changed')
                if path in ('/api/patch', '/api/restore') and body.get('selectionId') != STATE['selectionId']:
                    raise Fail('selection_changed')
                if path == '/api/restore':
                    with LOCK:
                        if JOB['status'] == 'running':
                            raise Fail('busy')
                        sl = STATE['slots'][0]
                        (Path(STATE['session']) / 'edited' / sl['inner']).unlink(missing_ok=True)
                        sl.update(modified=False, applied=None, changes=[])
                    return self._send(200, public_state())
            elif path in ('/api/patch', '/api/restore') and body.get('selectionId') and body['selectionId'] != STATE.get('selectionId'):
                raise Fail('selection_changed')         # a page that shows another download (a save's file names repeat)
            if path == '/api/discover':
                return self._send(200, {'consoles': discover()})
            if path == '/api/console':
                select_console(probe_console(body.get('host')))
                return self._send(200, public_state())
            if path == '/api/console/last':            # the console used last, for Send to PS5
                url = last_console_url()
                if not url:
                    return self._send(200, {'found': False})
                try:
                    found = probe_console(url)
                except Fail:
                    return self._send(200, {'found': False})
                select_console(found)
                return self._send(200, {'found': True, 'state': public_state()})
            if path == '/api/console/forget':          # forget the console in use (it is untouched)
                forget_console()
                return self._send(200, public_state())
            if path == '/api/cancel':
                CANCEL.set(); kill_proc()
                return self._send(200, {'ok': True})
            if path == '/api/quit':
                if JOB['status'] == 'running' and JOB['stage'] == 'transferring':
                    raise Fail('busy')
                self._send(200, {'ok': True})
                threading.Thread(target=lambda: (time.sleep(0.3), kill_proc(), os._exit(0)), daemon=True).start()
                return
            if path == '/api/update/check':            # check GitHub for a new version now
                UPDATER.check_now()
                return self._send(200, update_state())
            if path == '/api/update/settings':         # {"auto": false} turns automatic updates off; {"skip": "x.y.z" | null}
                auto, skip = body.get('auto'), body.get('skip')
                if 'auto' not in body and 'skip' not in body:
                    raise ValueError('auto or skip must be given')
                if 'auto' in body and not isinstance(auto, bool):
                    raise ValueError('auto must be true or false')
                if 'skip' in body and skip is not None and not updater.parse_version(skip):
                    raise ValueError('skip must be a version or null')
                if 'auto' in body:
                    save_config(autoUpdate=auto)
                    UPDATER.set_auto(auto)
                if 'skip' in body:
                    if skip:
                        save_config(skipVersion=skip)
                    else:
                        save_config(remove=('skipVersion',))
                    UPDATER.set_skip(skip)
                return self._send(200, update_state())
            if path == '/api/update/install':          # the update prompt's Update and restart: get the latest version ready
                why = UPDATER.install_now()
                if why:
                    raise Fail(why)
                return self._send(200, update_state())
            if path == '/api/update/restart':          # start again, so the staged update installs
                with LOCK:
                    if JOB['status'] == 'running' or RESTART.is_set():
                        raise Fail('busy')
                    if not UPDATER.ready() or not SRV['s']:
                        raise Fail('no_update')
                    RESTART.set()
                self._send(200, {'ok': True})
                threading.Thread(target=lambda: (time.sleep(0.3), SRV['s'].shutdown()), daemon=True).start()
                return
            if not STATE.get('localEdit') and not STATE['console']:
                raise Fail('no_console')
            if path == '/api/download':
                return self._send(200, {'job': start_job('download', job_download)})
            if path == '/api/choose-account':
                choose_account(body.get('owner'), body.get('title'))
                return self._send(200, {'ok': True})
            if not STATE['session']:
                raise Fail('no_session')
            if path == '/api/stunt-edits':             # stat edits that mark whole stunt types done
                slot = slot_by_file(body.get('file') or '') if STATE['session'] else None
                if not slot:
                    raise Fail('no_slot')
                ids = [i for i in (body.get('groups') or []) if i in {g[0] for g in savedit.STUNT_GROUPS}]
                # options (pull request #101): only the known keys with a boolean value; anything else is dropped
                opts = body.get('options') if isinstance(body.get('options'), dict) else {}
                opts = {k: v for k, v in opts.items() if k in savedit.STUNT_OPTIONS and isinstance(v, bool)}
                return self._send(200, {'edits': savedit.stunt_edits(savedit.section(slot_bytes(slot), money.SEC_STAT), ids, opts)})
            if path == '/api/preview':                 # the 100% checklist after the edits picked so far (nothing is written)
                slot = slot_by_file(body.get('file') or '')
                if not slot:
                    raise Fail('no_slot')
                return self._send(200, completion_preview(slot, body))
            if path in ('/api/garage/share', '/api/garage/import'):   # vehicle share codes and files (vehicleshare.py): nothing written
                import vehicleshare
                import featurelib as _fl
                slot = slot_by_file(body.get('file') or '') if STATE['session'] else None
                if not slot:
                    raise Fail('bad_slot')
                b = slot_bytes(slot)
                try:
                    if path == '/api/garage/share':        # parked cars of this save -> their codes (and a file for several)
                        keys = body.get('keys') if 'keys' in body else [body.get('key')]
                        if not isinstance(keys, list) or not 1 <= len(keys) <= vehicleshare.MAX_CARS:
                            raise _fl.FeatureError('bad_request')
                        cars = [vehicleshare.export(b, k) for k in keys]
                        out = {'cars': cars, 'experimental': True, 'tested': vehicleshare.TESTED,
                               'file': vehicleshare.build_file([dict(c['car'], label=c['label']) for c in cars]),
                               'fileExt': vehicleshare.FILE_EXT}
                        return self._send(200, out)
                    # a code, a file or one car -> each car held against this save; with "target" ({"spot"} or
                    # {"replace"}) and one car, a trial of the whole Garage edit (garage.apply, nothing kept)
                    if isinstance(body.get('car'), dict):
                        cars = [body['car']]
                    else:
                        # "file" names the save here, as everywhere: a vehicle file's text comes as "text"
                        cars = vehicleshare.read({'code': body['code']} if 'code' in body else {'file': body['text']} if 'text' in body else {})
                    target = body.get('target')
                    if target is not None and (not isinstance(target, dict) or len(cars) != 1):
                        raise _fl.FeatureError('bad_request')
                    return self._send(200, {'cars': [vehicleshare.preview(b, c, target, body.get('plate'), body.get('name'))
                                                     for c in cars], 'experimental': True, 'tested': vehicleshare.TESTED})
                except _fl.FeatureError as e:
                    return self._send(200, {'refused': str(e), 'detail': getattr(e, 'detail', None)})
            if path in ('/api/outfit-editor/check', '/api/outfit-editor/import'):   # nothing written
                import outfiteditor
                import featurelib as _fl
                if path == '/api/outfit-editor/import':
                    if 'code' in body or 'file' in body:      # a share code or an outfit file (outfitshare.py): read, nothing checked against a save yet
                        import outfitshare
                        try:
                            return self._send(200, outfitshare.read(body))
                        except _fl.FeatureError as e:
                            return self._send(200, {'refused': str(e), 'detail': getattr(e, 'detail', None)})
                    try:
                        who, sk, target = outfiteditor.from_export(body.get('data'))
                    except _fl.FeatureError as e:
                        return self._send(200, {'refused': str(e)})
                    return self._send(200, {'character': who, 'slot': sk, 'target': target})
                slot = slot_by_file(body.get('file') or '') if STATE['session'] else None
                if not slot:
                    raise Fail('bad_slot')
                b = slot_bytes(slot)
                try:
                    pieces = outfiteditor.check_pieces(b, body.get('edit'))
                except _fl.FeatureError:
                    pieces = None
                try:
                    problems = outfiteditor.check(b, body.get('edit'))
                    _, plog = outfiteditor.apply(b, {w: {**v, 'acknowledgeUnverified': True} for w, v in (body.get('edit') or {}).items()})
                    return self._send(200, {'problems': problems, 'preview': plog, 'pieces': pieces})
                except _fl.FeatureError as e:
                    return self._send(200, {'refused': str(e), 'detail': getattr(e, 'detail', None), 'field': getattr(e, 'field', None),
                                            'pieces': pieces})
            if path == '/api/patch':                   # every edit for one save in one request
                slot = body['slot']
                if not isinstance(slot, str) or not slot_by_file(slot):
                    raise Fail('bad_slot')        # said before a job starts, as /api/patch-many does
                edits = patch_edits(body)
                return self._send(200, {'job': start_job('patch', lambda: job_patch(slot, edits))})
            if path == '/api/cloud-fix':               # re-pack the saves the cloud check flags: {"files": [...], "selectionId"}
                files = body.get('files') if isinstance(body, dict) else None
                if not isinstance(files, list) or not files or len(files) > 32 or not all(isinstance(f, str) for f in files) \
                        or len(set(files)) != len(files):
                    raise Fail('bad_request')
                if body.get('selectionId') != STATE.get('selectionId'):
                    raise Fail('selection_changed')
                rows = {r['file']: r for r in cloud_check()['slots']}
                if any(f not in rows or not rows[f]['fixable'] for f in files):
                    raise Fail('cloud_not_fixable')
                sel = body['selectionId']
                return self._send(200, {'job': start_job('repack', lambda: job_repack(files, sel))})
            if path == '/api/patch-many':              # several saves in one job (issue #27): {"items": [{"slot": ..., edits}, ...]}
                items = body.get('items') if isinstance(body, dict) else None
                if not isinstance(items, list) or not items or len(items) > 32 or not all(isinstance(i, dict) and i.get('slot') for i in items):
                    raise Fail('bad_request')
                if any(not slot_by_file(i['slot']) for i in items) or len({i['slot'] for i in items}) != len(items):
                    raise Fail('bad_slot')
                todo = [(i['slot'], patch_edits(i)) for i in items]
                return self._send(200, {'job': start_job('patch', lambda: job_patch_many(todo))})
            if path == '/api/copy-edits':              # one save's edits matched to other saves (issue #27), nothing written
                src = slot_by_file(body.get('from') or '') if STATE['session'] else None
                to = body.get('to')
                if not src or not isinstance(to, list) or not to or not all(isinstance(t, str) for t in to):
                    raise Fail('bad_request')
                if any(not slot_by_file(t) or t == src['file'] for t in to):
                    raise Fail('bad_slot')
                import copyedits
                edits = patch_edits(body.get('edits') or {})
                sb = slot_bytes(src)
                results = {}
                for t in to:
                    try:
                        out, skipped = copyedits.translate(sb, slot_bytes(slot_by_file(t)), edits,
                                                           limit=savedit.AUTOSAVE_MAX if t == savedit.AUTOSAVE_FILE else None)
                        results[t] = {'edits': out, 'count': copyedits.count(out), 'skipped': skipped}
                    except money.SaveError as e:
                        results[t] = {'error': str(e) or 'copy_failed'}
                return self._send(200, {'results': results})
            if path == '/api/restore':                 # every save's original, or with {"slot": ...} that save's only
                slot_file = body.get('slot')
                if slot_file is not None and not (isinstance(slot_file, str) and slot_by_file(slot_file)):
                    raise Fail('bad_slot')
                return self._send(200, {'job': start_job('restore', lambda: job_restore(slot_file))})
            if path == '/api/upload':
                to = body.get('to') if isinstance(body, dict) else None
                if to is not None:              # another account on the console: its own saves are written
                    if not isinstance(to, str) or not re.fullmatch(r'[0-9a-fA-F]{8}', to) or \
                            to.lower() not in [u['id'] for u in STATE.get('users') or []]:
                        raise Fail('bad_request')
                    if not STATE['session'] or to.lower() == str((STATE['user'] or {}).get('id', '')).lower():
                        to = None
                if not to and not STATE['readyToUpload']:
                    raise Fail('nothing_to_upload')
                return self._send(200, {'job': start_job('upload', lambda: job_upload(to))})
            self._send(404, {'error': 'not_found'})
        except Fail as e:
            self._send(409, {'error': e.code, 'detail': str(e.detail)})
        except (KeyError, ValueError) as e:
            self._send(400, {'error': 'bad_request', 'detail': repr(e)})
        except Exception as e:
            self._send(500, {'error': 'internal', 'detail': repr(e)})


def already_running():
    import urllib.request
    try:
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        req = urllib.request.Request('http://127.0.0.1:%d/api/state' % PORT, headers={'X-SaveGarage-Token': TOKEN} if TOKEN else {})
        with op.open(req, timeout=2) as r:
            return 'titles' in json.loads(r.read().decode('utf-8'))
    except Exception:
        return False


def lifeline_watch():
    """Exit when the desktop app that started this service has gone. With SAVEGARAGE_LIFELINE=stdin the app gives the
    service the read end of a pipe as its standard input and keeps the other end, which closes however the app ends, a
    crash or a force-quit included (the macOS app; the Windows app puts the service in a job object instead). The app
    never writes to it. An update's first start inherits the same standard input, so it ends with the app too."""
    try:
        while os.read(0, 4096):
            pass
    except OSError:
        pass
    kill_proc()
    
    os._exit(0)


def idle_watch():
    """Exit when the page has been closed for 10 minutes and no job is running, so nothing lingers in the background."""
    while True:
        time.sleep(30)
        if JOB['status'] != 'running' and time.time() - LAST_SEEN['t'] > 600:
            kill_proc(); os._exit(0)


def open_browser(url):
    """Open the page in the default browser. On Linux the packaged app (PyInstaller) runs with LD_LIBRARY_PATH pointing
    at its own bundled libraries, and the desktop's opener (xdg-open, kde-open) inherited it and loaded the bundled
    libssl instead of the system's, so the browser never opened (Discord, gumpton, Steam Deck, 1.51.0: "kde-open:
    .../SaveGarage/_internal/libssl.so.3: version `OPENSSL_3.2.0' not found"). The opener gets the library path the
    app was started with (PyInstaller keeps it in LD_LIBRARY_PATH_ORIG), or none."""
    import webbrowser
    if not (sys.platform.startswith('linux') and getattr(sys, 'frozen', False)):
        return webbrowser.open(url)
    with BROWSER_ENV:
        before = os.environ.get('LD_LIBRARY_PATH')
        orig = os.environ.get('LD_LIBRARY_PATH_ORIG')
        if orig:
            os.environ['LD_LIBRARY_PATH'] = orig
        else:
            os.environ.pop('LD_LIBRARY_PATH', None)
        try:
            return webbrowser.open(url)
        finally:
            if before is None:
                os.environ.pop('LD_LIBRARY_PATH', None)
            else:
                os.environ['LD_LIBRARY_PATH'] = before


BROWSER_ENV = threading.Lock()


def main():
    url = 'http://%s:%d' % (BIND if BIND not in ('', '0.0.0.0') else '127.0.0.1', PORT)
    open_ui = (DESKTOP or '--open' in sys.argv) and not os.environ.get('SAVEGARAGE_NO_BROWSER')
    if already_running():                       # already running: just open the page again
        if open_ui:
            open_browser(url)
        return
    DATA.mkdir(parents=True, exist_ok=True)
    load_console()                              # the console used last, if there is one; nothing is started for it
    srv = ThreadingHTTPServer((BIND, PORT), H)
    SRV['s'] = srv
    print('Save Garage running: ' + url, flush=True)
    if os.environ.get('SAVEGARAGE_LIFELINE') == 'stdin':   # a desktop app owns this service: it ends with the app
        threading.Thread(target=lifeline_watch, daemon=True).start()
    elif DESKTOP and (MAC or os.name == 'nt'):     # desktop builds: quit when the page has been gone a while
        threading.Thread(target=idle_watch, daemon=True).start()
    if open_ui:
        open_browser(url)
    UPDATER.start()
    srv.serve_forever()
    if RESTART.is_set():                           # Restart now: free the port, then start again (installs the update)
        srv.server_close()
        kill_proc()
        
        print('Save Garage is restarting to install %s' % (UPDATER.public().get('latest') or 'the update'), flush=True)
        updater.restart_process(chosen=UPDATER.chosen)


if __name__ == '__main__':
    main()
