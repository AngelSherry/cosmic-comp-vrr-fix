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
        require(not suspect.search(data.replace(b'/usr/src/build/home/.cargo/', b'/cargo/')), 'Check path or credential marker: ' + member)
        runner += data.count(b'/home/runner/work/')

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
                    tail = b''
                    while part := f.read(1024 * 1024):
                        scan(tail + part, rel)
                        tail = part[-256:]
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
    if fields['pkgname'] == 'cosmic-comp-vrr-fix':
        required = {'usr/bin/cosmic-comp', 'usr/bin/cosmic-touchpad-curve',
                    'usr/lib/cosmic-comp-vrr-fix/steam-overlay-idle-guard.py',
                    'usr/lib/systemd/user/steam-overlay-idle-guard.service'}
    else:
        required = {'.INSTALL', 'usr/bin/sunshine', 'usr/share/sunshine/web/index.html'}
        require(not any(path.endswith('esm-stats.json') for path in members), 'Build report leaked')
    require(required <= members, 'Missing files: ' + str(required - members))
    print(f'{pkg.name}: {len(members)} entries, {len(installed)} packages, '
          f'{runner} upstream runner path hits; metadata and content checks OK')


if __name__ == '__main__':
    audit(*map(Path, sys.argv[1:]))
