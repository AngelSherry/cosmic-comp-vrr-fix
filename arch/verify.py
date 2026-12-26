#!/usr/bin/env python3
"""Check makepkg's unmodified metadata and all archive members before export."""
import gzip
import hashlib
from pathlib import Path
import pwd
import os
import re
import socket
import subprocess
import sys
import tarfile


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


# Never cut the two known build prefixes in half at either end of an
# inspection window. A truncated Cargo path looks like a personal /home/.
CARGO_HOME = b'/usr/src/build/home/.cargo/'
RUNNER_WORK = b'/home/runner/work/'


def inspection_windows(stream, block_size=1024 * 1024):
    paths = (CARGO_HOME, RUNNER_WORK)
    lookahead = max(map(len, paths))

    def boundary(buf, pos):
        for path in paths:
            start = buf.find(path, pos - len(path) + 1, pos + len(path) - 1)
            if start >= 0:
                return start
        return pos

    data = b''
    while part := stream.read(block_size):
        data += part
        if len(data) <= 512:
            continue
        end = boundary(data, len(data) - lookahead)
        yield data[:end]
        # Retain at least the original 256-byte overlap for all other checks.
        data = data[boundary(data, end - 256):]
    if data:
        yield data


def audit(pkg, recipe, root):
    name = pwd.getpwuid(os.getuid()).pw_name
    host = socket.gethostname().split('.')[0]
    terms = [t.lower().encode() for t in (name, host) if len(t) > 4 and t not in
             ('localhost', 'builder', 'archlinux', 'desktop', 'laptop', 'linux', 'archbuild')]
    suspect = re.compile(rb'/(?:home/(?!runner/work/)|run/user/\d+/|Users/[^/\s]+/)|'
                         rb'-----BEGIN (?:[A-Z0-9]+ )?PRIVATE KEY-----|'
                         rb'gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,}|'
                         rb'https?://[^\s/:@]+:[^\s@/]+@')
    info, members = {}, set()
    runner = 0

    def scan(data, member):
        nonlocal runner
        lower = data.lower()
        require(not any(t in lower for t in terms), 'Local identifier: ' + member)
        require(not suspect.search(data.replace(CARGO_HOME, b'/cargo/')), 'Check path or credential marker: ' + member)
        runner += data.count(RUNNER_WORK)

    with subprocess.Popen(['zstd', '-qdc', '--', str(pkg)], stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout, mode='r|') as archive:
            for m in archive:
                rel = m.name.removeprefix('./')
                require(not m.name.startswith('/') and '..' not in Path(rel).parts, 'Unsafe path')
                require(rel not in members, 'Duplicate file: ' + rel)
                members.add(rel)
                scan((rel + ' ' + m.linkname + ' ' + m.uname + ' ' + m.gname).encode(), rel)
                require(m.uid == m.gid == 0, 'Non-root file owner: ' + rel)
                if not m.isfile():
                    continue
                f = archive.extractfile(m)
                if rel in ('.BUILDINFO', '.PKGINFO', '.MTREE'):
                    data = f.read()
                    if rel == '.MTREE':
                        data = gzip.decompress(data)
                    else:
                        info[rel] = data.decode().splitlines()
                    scan(data, rel)
                else:
                    for window in inspection_windows(f):
                        scan(window, rel)
        proc.stdout.read()
        require(proc.wait() == 0, 'zstd integrity failure')
    require('.MTREE' in members and len(info) == 2, 'Missing metadata')
    build = info['.BUILDINFO']
    digest = hashlib.sha256((recipe / 'PKGBUILD').read_bytes()).hexdigest()
    require('pkgbuild_sha256sum = ' + digest in build, 'PKGBUILD mismatch')
    fields = dict(line.split(' = ', 1) for line in (recipe / '.SRCINFO').read_text().splitlines()
                  if ' = ' in line and not line.startswith('#'))
    fields = {k.strip(): v for k, v in fields.items()}
    ver = (fields['epoch'] + ':' if 'epoch' in fields else '') + fields['pkgver'] + '-' + fields['pkgrel']
    for meta in info.values():
        for line in ('packager = Arch Builder <builder@example.invalid>',
                     'pkgname = ' + fields['pkgname'], 'pkgver = ' + ver):
            require(line in meta, 'Missing metadata: ' + line)
    for key in ('startdir', 'builddir'):
        require(key + ' = /build/pkg' in build, 'Unexpected ' + key)
    expected = set()
    for desc in (root / 'var/lib/pacman/local').glob('*/desc'):
        lines = desc.read_text().splitlines()
        expected.add('-'.join(lines[lines.index(k)+1] for k in ('%NAME%', '%VERSION%', '%ARCH%')))
    installed = [line[12:] for line in build if line.startswith('installed = ')]
    require(expected and len(installed) == len(expected) and set(installed) == expected,
            'Installed package inventory differs from clean root')
    if fields['pkgname'] in ('cosmic-comp-plus', 'cosmic-comp-vrr-fix'):
        required = {'usr/bin/cosmic-comp', 'usr/bin/cosmic-touchpad-curve',
                    f'usr/lib/{fields["pkgname"]}/steam-overlay-idle-guard.py',
                    'usr/lib/systemd/user/steam-overlay-idle-guard.service'}
    else:
        required = {'.INSTALL', 'usr/bin/sunshine', 'usr/share/sunshine/web/index.html'}
        require(not any(path.endswith('esm-stats.json') for path in members), 'Build report leaked')
    require(required <= members, 'Missing files: ' + str(required - members))
    print(f'{pkg.name}: {len(members)} entries, {len(installed)} packages, '
          f'{runner} upstream runner path hits; metadata and content checks OK')


if __name__ == '__main__':
    audit(*map(Path, sys.argv[1:]))
