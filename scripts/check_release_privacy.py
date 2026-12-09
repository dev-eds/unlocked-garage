#!/usr/bin/env python3
"""Check the tracked tree for this machine's names, paths and accidental secrets.

Run before a release or a public push:

    python scripts/check_release_privacy.py

It reads only git-tracked files, ignores binary files, and exits 1 when it finds
something that should not be published. It is intentionally conservative: fix
the finding (or add a documented exception) rather than shipping it.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

# Placeholders that are fine to publish.
ALLOWED_HOME_NAMES = {'user', 'you', 'yourname', 'username', 'example', 'deck'}
ALLOWED_SECRET_FILES = {'.env.example'}

SECRET_PATTERNS = [
    ('private key block', re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----\s*[A-Za-z0-9+/=\r\n]{64,}')),
    ('AWS access key', re.compile(r'\bAKIA[0-9A-Z]{16}\b')),
    ('GitHub token', re.compile(r'\bgh[pousr]_[A-Za-z0-9]{20,}\b')),
    ('Slack token', re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{10,}\b')),
    ('Google API key', re.compile(r'\bAIza[0-9A-Za-z_-]{35}\b')),
    ('Stripe live key', re.compile(r'\bsk_live_[0-9A-Za-z]{20,}\b')),
    ('SendGrid key', re.compile(r'\bSG\.[0-9A-Za-z_-]{20,}\.[0-9A-Za-z_-]{20,}\b')),
    ('JWT', re.compile(r'\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b')),
]

# Files that should never be tracked, whatever their contents.
FORBIDDEN_NAMES = {'.env', 'relay.token', 'secrets.json', 'credentials.json', 'id_rsa', 'id_ed25519'}
FORBIDDEN_SUFFIXES = ('.pem', '.p12', '.pfx', '.key')


def tracked_files() -> list[str]:
    try:
        out = subprocess.check_output(['git', 'ls-files', '-z'], text=False)
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f'not a git checkout: {exc}')
    return [name for name in out.decode('utf-8', 'replace').split('\0') if name]


def machine_patterns() -> list[tuple[str, re.Pattern[str]]]:
    who = os.environ.get('USERNAME') or os.environ.get('USER') or ''
    host = os.environ.get('COMPUTERNAME') or os.environ.get('HOSTNAME') or ''
    home = os.environ.get('USERPROFILE') or os.environ.get('HOME') or ''
    pats: list[tuple[str, re.Pattern[str]]] = []
    if who and len(who) >= 3:
        pats.append(('this user name', re.compile(r'\b' + re.escape(who) + r'\b', re.I)))
    if host and len(host) >= 3:
        pats.append(('this computer name', re.compile(re.escape(host), re.I)))
    if home:
        pats.append(('this home folder', re.compile(re.escape(home), re.I)))
    return pats


def main() -> int:
    path_patterns = machine_patterns()
    findings: list[tuple[str, str, int, str]] = []

    names = tracked_files()
    for name in names:
        base = Path(name).name
        if base in FORBIDDEN_NAMES or name.endswith(FORBIDDEN_SUFFIXES):
            findings.append(('tracked secret file', name, 0, base))
        if base in ALLOWED_SECRET_FILES:
            continue

        try:
            raw = Path(name).read_bytes()
        except OSError:
            continue
        if b'\x00' in raw[:4096]:
            continue
        text = raw.decode('utf-8', 'replace')
        for line_no, line in enumerate(text.splitlines(), 1):
            for label, pat in path_patterns:
                if pat.search(line):
                    findings.append((label, name, line_no, line.strip()[:200]))
            # A real home directory is a finding; the /home/user placeholder is not.
            for m in re.finditer(r'(?i)(?:[A-Z]:\\Users\\|/home/|/Users/)([A-Za-z0-9_.-]+)', line):
                if m.group(1).lower() not in ALLOWED_HOME_NAMES and m.group(1).lower() != os.environ.get('USERNAME', '').lower():
                    findings.append(('local home path', name, line_no, line.strip()[:200]))
                    break
            for label, pat in SECRET_PATTERNS:
                if pat.search(line):
                    findings.append((label, name, line_no, '<matched secret pattern>'))
                    break

    if not findings:
        print(f'Privacy check: {len(names)} tracked files, no machine names, local home paths or secret patterns found.')
        return 0

    print(f'Privacy check: {len(findings)} finding(s) in {len(names)} tracked files.', file=sys.stderr)
    for label, name, line_no, detail in findings:
        where = f'{name}:{line_no}' if line_no else name
        print(f'  [{label}] {where}: {detail}', file=sys.stderr)
    print('\nRemove the data, use a placeholder such as /home/user or a generic example, or add a documented exception.',
          file=sys.stderr)
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
