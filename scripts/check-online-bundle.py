#!/usr/bin/env python3
"""Verify every packaged byte against the built site, for both serving formats."""
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys
import tarfile


def check(site, pack, archive):
    expected = {p.relative_to(site).as_posix(): p.read_bytes()
                for p in site.rglob('*') if p.is_file()}
    data = pack.read_bytes()
    assert data[:8] == b'AGWDOCS1', 'Wrong pack signature'
    length = struct.unpack('<Q', data[8:16])[0]
    manifest = json.loads(data[16:16 + length])
    payload = data[16 + length:]
    assert manifest['entrypoint'] + 'index.html' in expected
    packed = {}
    offset = 0
    for entry in manifest['assets']:
        assert entry['offset'] == offset, 'Noncontiguous pack payload'
        raw = payload[offset:offset + entry['length']]
        offset += entry['length']
        assert hashlib.sha256(raw).hexdigest() == entry['sha256'], entry['path']
        assert entry['encoding'] in {'gzip', 'identity'}
        body = gzip.decompress(raw) if entry['encoding'] == 'gzip' else raw
        assert len(body) == entry['originalLength'], entry['path']
        assert entry['path'] not in packed, 'Duplicate pack path'
        packed[entry['path']] = body
    assert offset == len(payload), 'Trailing payload bytes'
    assert packed == expected, 'Pack differs from built site'
    archived = {}
    with tarfile.open(archive, 'r:gz') as stream:
        for entry in stream:
            if entry.isdir():
                continue
            assert entry.isfile(), 'Unexpected non-file tar member'
            name = entry.name.removeprefix('./')
            assert name not in archived, 'Duplicate tar path'
            archived[name] = stream.extractfile(entry).read()
    assert archived == expected, 'Archive differs from built site'
    version = json.loads(expected['documentation-version.json'])
    assert manifest['version'] == 'llm-security-gateway-' + version['product_release'].removeprefix('v') + '-ru'
    print(f'PASS: {len(expected)} files identical in site, AGWDOCS1 pack and tgz; '
          f'target {version["product_release"]}, source {version["commit"]}')


if __name__ == '__main__':
    check(*(Path(value) for value in sys.argv[1:]))
