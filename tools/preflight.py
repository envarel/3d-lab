"""Offline checks for a trusted checkout. No asset downloads or network access."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SENSITIVE = re.compile(
    rb'-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----|gh[pousr]_[\w]{30,}|github_pat_[\w]{42,}|'
    rb'(?:AKIA|ASIA)[A-Z0-9]{16}|sk-(?:proj-)?[\w-]{30,}|xox[baprs]-[\w-]{15,}|'
    rb'AIza[\w-]{32}|https?://[^/\s:@]{1,70}:[^@\s/]{3,90}@')
ASSIGN = re.compile(rb'''(?i)(?:api[_-]?key|password|access[_-]?token|client[_-]?secret|secret[_-]?key)\s*["']?\s*[:=]\s*["'][^"'\r\n]{7,}["']''')
POINTER = b'version https://git-lfs.github.com/spec/v1\n'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def digest(data):
    if not data.startswith(POINTER):
        return hashlib.sha256(data).hexdigest()
    match = re.fullmatch(rb'oid sha256:([a-f0-9]{64})\nsize [1-9][0-9]*\n', data[len(POINTER):])
    if not match:
        raise ValueError('Malformed Git LFS pointer')
    return match[1].decode()


def scan(ref):
    if git('rev-parse', '--is-shallow-repository').strip() == b'true':
        raise ValueError('Full history required')
    issues = []
    identities = git('log', '--format=%H %ae %ce', ref).decode().splitlines()
    for row in identities:
        sha, *emails = row.split()
        if len(emails) != 2 or any(not e.lower().endswith('@users.noreply.github.com') for e in emails):
            issues.append('Review commit email in '+sha[:12])
    objects = git('rev-list', '--objects', ref).splitlines()
    with subprocess.Popen(['git','cat-file','--batch'], cwd=ROOT, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as proc:
        for row in objects:
            oid = row.split(b' ')[0]
            proc.stdin.write(oid+b'\n')
            proc.stdin.flush()
            _, kind, length = proc.stdout.readline().split()
            data = proc.stdout.read(int(length))
            if proc.stdout.read(1) != b'\n':
                raise ValueError('Incomplete object')
            if kind in (b'commit', b'blob') and b'\0' not in data[:8192]:
                if SENSITIVE.search(data) or ASSIGN.search(data):
                    issues.append('Review possible credential in Git object '+oid.decode()[:12])
        proc.stdin.close()
    if proc.returncode:
        raise ValueError('History read failed')
    return issues


def integrity(ref):
    rows = git('show', ref+':assets.sha256').decode().splitlines()
    expected = {}
    for row in rows:
        sha, path = row.split('  ',1)
        if path in expected or not re.fullmatch('[0-9a-f]{64}',sha):
            raise ValueError('Invalid checksum inventory')
        expected[path] = sha
    issues = []
    # Check committed blobs, including pointers in clones that skip LFS smudge.
    for row in git('ls-tree','-rlz',ref).split(b'\0'):
        if not row:
            continue
        fields, raw = row.split(b'\t',1)
        path = raw.decode()
        mode, kind, oid, size = fields.split()
        if kind != b'blob' or mode == b'120000':
            issues.append('Review special entry '+path)
            continue
        if int(size) > 50*1024**2:
            issues.append('Use Git LFS for '+path)
            continue
        if path not in expected and int(size)>1024:
            continue
        data = git('cat-file','blob',oid)
        if data.startswith(POINTER) or path in expected:
            if digest(data) != expected.pop(path,None):
                issues.append('Checksum missing or changed for '+path)
    return issues+['Missing file '+name for name in expected]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ref',default='HEAD')
    args = parser.parse_args()
    revision = git('rev-parse','--verify','--end-of-options',args.ref+'^{commit}').decode().strip()
    problems = scan(revision)+integrity(revision)
    if problems:
        raise SystemExit('\n'.join(problems))
    print('Checked reachable Git text, no-reply identities and inventory at',revision[:12])
