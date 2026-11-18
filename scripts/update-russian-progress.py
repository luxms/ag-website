#!/usr/bin/env python3
"""Reconcile exclusive batch ownership and effective Hugo dependencies."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BATCHES = ROOT / 'translation/batches'
source = json.loads((ROOT / 'translation/source.json').read_text())
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--accept-source', help='Explicitly accept this exact source SHA after completing the documented update review')
args = parser.parse_args()
previous_path = ROOT / 'translation/progress.json'
previous = json.loads(previous_path.read_text()) if previous_path.exists() else {}
if args.accept_source and args.accept_source != source['commit']:
    raise SystemExit('--accept-source must equal translation/source.json commit exactly')
if previous.get('source_commit', source['commit']) != source['commit'] and args.accept_source != source['commit']:
    raise SystemExit('Source baseline changed. Review and reconcile the update batch first; see translation/UPSTREAM_WORKFLOW.md. Then use --accept-source <exact SHA>.')
dependencies = json.loads((ROOT / 'translation/dependencies.json').read_text())
content = {str(p.relative_to(ROOT)) for p in (ROOT / source['content_root']).rglob('*.md')}
scope = content | set(dependencies)
records = {row['path']: dict(row, owner='pilot') for row in json.loads((BATCHES / 'pilot.json').read_text())['files']}
for owner in ('lead', 'translator-a', 'translator-b', 'reviewer'):
    owned = json.loads((BATCHES / f'{owner}-ownership.json').read_text())['files']
    manifest = json.loads((BATCHES / f'{owner}.json').read_text())
    if owner == 'lead':
        rows = [{'path': p, 'status': 'translated'} for p in manifest['completed']]
    else:
        rows = manifest if isinstance(manifest, list) else manifest['files']
    indexed = {row['path']: row for row in rows}
    for path in owned:
        if path in records:
            raise SystemExit(f'Duplicate ownership: {path}')
        row = indexed.get(path, {})
        state = row.get('status', row.get('state', 'pending'))
        if state == 'prose_translated' or state.startswith(('wrapper_translated', 'translated_shared')):
            state = 'translated'
        if state in {'technical_unchanged', 'code_only_reviewed'}:
            state = 'reviewed_no_prose'
        records[path] = {'path': path, 'owner': owner, 'status': state}
if set(records) != scope:
    raise SystemExit(f'Inventory differs from scope: missing={scope-set(records)}, extra={set(records)-scope}')
complete = {'translated', 'reviewed_no_prose'}
for asset, pages in dependencies.items():
    if records[asset]['status'] not in complete:
        for page in pages:
            records[page].setdefault('pending_shared', []).append(asset)
for path, row in records.items():
    original = subprocess.check_output(['git', 'show', f"{source['commit']}:{path}"], cwd=ROOT)
    row['source_sha256'] = hashlib.sha256(original).hexdigest()
    if row.get('pending_shared'):
        row['pending_shared'].sort()
        if row['status'] in complete:
            row['status'] = 'shared_pending'
finished = all(row['status'] in complete for row in records.values())
result = {
    'status': 'translated_pending_review' if finished else 'in_progress',
    'source_commit': source['commit'],
    'total_content_pages': len(content),
    'total_shared_assets': len(dependencies),
    'complete_content_pages': sum(records[p]['status'] in complete for p in content),
    'complete_shared_assets': sum(records[p]['status'] in complete for p in dependencies),
    'files': [records[p] for p in sorted(records)],
}
(ROOT / 'translation/progress.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(f"{result['complete_content_pages']}/{len(content)} pages; {result['complete_shared_assets']}/{len(dependencies)} shared assets complete. {result['status']}")
