#!/usr/bin/env python3
"""Prepare a read-only translation update packet. Requires Git; --live also gh.

Tracked files and the accepted translation baseline are never modified.
Literal shared includes are followed conservatively across conditional blocks;
this is an impact estimate, not a replacement for Hugo dependency tracing.
"""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
INCLUDE = re.compile(r'\{\{[<%]\s*(reuse(?:-append)?)\s+([^}]*?)[>%]\}\}', re.S)
EXTERNAL = re.compile(r'\{\{[<%]\s*github(?:-yaml|-table)?\b[^}]*?\burl="([^"]+)"[^}]*[>%]\}\}', re.S)


def command(args, cwd=ROOT):
    return subprocess.check_output(args, cwd=cwd, stderr=subprocess.PIPE)


def git(*args, repo=ROOT):
    return command(['git', *args], repo)


def resolve(ref, repo=ROOT):
    return git('rev-parse', '--verify', ref + '^{commit}', repo=repo).decode().strip()


def tree(commit, repo=ROOT):
    entries = {}
    for row in git('ls-tree', '-r', '-z', commit, repo=repo).split(b'\0'):
        if not row:
            continue
        meta, path = row.split(b'\t', 1)
        mode, kind, oid = meta.decode().split()
        if kind == 'blob':
            entries[path.decode()] = (mode, oid)
    return entries


def blobs(entries, paths, repo=ROOT):
    """Read regular blobs in one Git process; never follow repository symlinks."""
    paths = [p for p in sorted(paths) if p in entries and entries[p][0] in {'100644', '100755'}]
    if not paths:
        return {}
    proc = subprocess.run(['git', 'cat-file', '--batch'], cwd=repo,
                          input=''.join(entries[p][1] + '\n' for p in paths).encode(),
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    data, offset, result = proc.stdout, 0, {}
    for path in paths:
        end = data.index(b'\n', offset)
        size = int(data[offset:end].split()[2])
        start = end + 1
        result[path] = data[start:start + size]
        offset = start + size + 1
    return result


def source_version(data):
    found = re.search(r'(?m)^(?:linkTitle|title):\s*[\"\']?Version\s+(\d+\.\d+\.x)\b', data.decode())
    return found[1] if found else None


def closure(texts, content_root):
    """Return asset->page impact including new, removed and nested includes."""
    dependencies, unresolved, external = defaultdict(set), set(), defaultdict(set)
    pages = [p for p in texts if p.startswith(content_root + '/') and p.endswith('.md')]
    for page in pages:
        visited = set()
        def visit(path):
            if path in visited:
                return
            visited.add(path)
            text = texts[path].decode('utf-8')
            for url in EXTERNAL.findall(text):
                external[url].add(page)
            for _, args in INCLUDE.findall(text):
                match = re.fullmatch(r'\s*"([^"\n]+)"\s*', args)
                if not match:
                    unresolved.add((page, path, args.strip()))
                    continue
                raw = match[1]
                parts = PurePosixPath(raw).parts
                if raw.startswith('/') or '..' in parts:
                    unresolved.add((page, path, raw))
                    continue
                dep = 'assets/' + raw
                dependencies[dep].add(page)
                if dep in texts:
                    visit(dep)
                else:
                    unresolved.add((page, path, raw))
        visit(page)
    return dependencies, sorted(unresolved), external


def changed_files(base, target, repo=ROOT):
    fields = git('diff', '--name-status', '-z', '--find-renames', base, target, '--', repo=repo).decode().split('\0')
    result, i = [], 0
    while i < len(fields) and fields[i]:
        status, path = fields[i:i + 2]; i += 2
        old = path
        if status[0] in {'R', 'C'}:
            path = fields[i]; i += 1
        result.append({'status': status, 'old_path': None if status == 'A' else old,
                       'path': path, 'new_path': None if status == 'D' else path})
    return result


def classify(change, root, old_deps, new_deps):
    paths = {p for p in (change['old_path'], change['new_path']) if p}
    if any(p.startswith(('content-rus/', 'assets-rus/', 'layouts-rus/', 'translation/')) for p in paths):
        return 'local_collision', []
    pages = set()
    for p in paths:
        pages.update(old_deps.get(p, [])); pages.update(new_deps.get(p, []))
    if any(p.startswith(root + '/') for p in paths):
        pages.update(p for p in paths if p.endswith('.md') and p.startswith(root + '/'))
        return 'documentation', sorted(pages)
    if pages:
        return 'shared_content', sorted(pages)
    if any(p.startswith(('assets/img/', 'static/')) for p in paths):
        return 'media_review', []
    if any(p.startswith(('layouts/', 'i18n/', 'data/', 'assets/css/', 'assets/js/')) or p in {'hugo.yaml', 'go.mod', 'go.sum', 'package.json', 'package-lock.json'} for p in paths):
        return 'site_infrastructure_review', []
    return 'out_of_scope', []


def local_url_collisions(candidate_texts, local_pages):
    """Conservative URL check: regular pages, bundles and absolute frontmatter URLs.

    Custom permalink rules still require the isolated Hugo build at acceptance.
    Absolute paths anywhere in frontmatter are deliberately over-inclusive.
    """
    urls = defaultdict(set)
    for path, raw in candidate_texts.items():
        if not path.startswith('content/') or not path.endswith('.md'):
            continue
        relative = path.removeprefix('content/').removesuffix('.md')
        if relative.rsplit('/', 1)[-1] in {'index', '_index'}:
            relative = relative.rsplit('/', 1)[0]
        urls['/' + relative.strip('/') + '/'].add(path)
        text = raw.decode('utf-8') if isinstance(raw, bytes) else raw
        delimiter = text.splitlines()[0] if text else ''
        if delimiter in {'---', '+++'}:
            frontmatter = text.split(delimiter, 2)[1]
            for url in re.findall(r'(?<!\w)/[^\s\"\'\],#]+', frontmatter):
                urls['/' + url.strip('/') + '/'].add(path)
            slug = re.search(r'(?m)^slug\s*[:=]\s*[\"\']?([\w-]+)', frontmatter)
            if slug:
                parent = relative.rsplit('/', 1)[0] if '/' in relative else ''
                urls['/' + '/'.join(filter(None, [parent, slug[1]])) + '/'].add(path)
    return [dict(entry, upstream_paths=sorted(urls['/' + entry['url'].strip('/') + '/']))
            for entry in local_pages if '/' + entry['url'].strip('/') + '/' in urls]


def github(endpoint, paginate=False):
    args = ['gh', 'api', endpoint]
    if paginate:
        args += ['--paginate', '--slurp']
    data = json.loads(command(args))
    return [item for page in data for item in page] if paginate else data


def releases(repo):
    fields = ('id', 'tag_name', 'name', 'html_url', 'published_at', 'updated_at', 'prerelease', 'draft')
    return [{k: row.get(k) for k in fields} for row in github(f'repos/{repo}/releases?per_page=100', True) if not row['draft']]


def semver(tag):
    m = re.fullmatch(r'v?(\d+)\.(\d+)\.(\d+)', tag)
    return tuple(map(int, m.groups())) if m else None


def newer_releases(rows, accepted):
    baseline = semver(accepted)
    if baseline is None:
        raise ValueError('accepted_product_release must be a stable semantic version')
    result = []
    for row in rows:
        # A 1.7.0 prerelease predates the accepted 1.7.0 stable release.
        # Future prereleases are signals only, never automatic upgrade targets.
        match = re.fullmatch(r'v?(\d+)\.(\d+)\.(\d+)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?', row['tag_name'])
        if match and tuple(map(int, match.groups())) > baseline and not row.get('draft'):
            result.append(row)
    return result


def write_packet(out, report, before, after, repo=ROOT):
    # New directory prevents stale files or a prior successful report surviving a failed run.
    out.mkdir(parents=True, exist_ok=False)
    (out / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    relevant = set()
    for row in report['changes']:
        if row['category'] in {'documentation', 'shared_content'}:
            relevant.update(p for p in (row['old_path'], row['new_path']) if p)
    for dirname, snapshot in [('english-before', before), ('english-after', after)]:
        for path in sorted(relevant & snapshot.keys()):
            target = out / dirname / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(snapshot[path])
    for path in sorted(relevant):
        current = repo / path
        if path.endswith('.md') and current.is_file() and not current.is_symlink():
            target = out / 'russian-current' / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(current.read_bytes())
    patch = git('diff', '--no-ext-diff', '--no-textconv', report['baseline'], report['candidate'], '--', *sorted(relevant), repo=repo) if relevant else b''
    (out / 'english.patch').write_bytes(patch)
    lines = ['# Upstream translation update', '', f"Baseline: `{report['baseline']}`", f"Candidate: `{report['candidate']}`", f"Version gate: **{report['version_gate']}** ({report['candidate_version'] or 'unknown'})", f"New website commits: {report['new_commit_count']}", f"Translation files: {report['translation_file_count']}; affected pages: {len(report['affected_pages'])}", f"New product releases: {len(report['new_product_releases'])}", '', 'The accepted source and Russian files have NOT been changed.', '', '| Change | Category | File | Affected pages |', '| --- | --- | --- | --- |']
    for row in report['changes']:
        if row['category'] == 'out_of_scope':
            continue
        path = row['path'].replace('|', '&#124;').replace('\n', ' ')
        lines.append(f"| {row['status']} | {row['category']} | `{path}` | {len(row['affected_pages'])} |")
    lines += ['', '## Review requirements', '', '- Do not apply a blocked candidate: verify the source version/tree first.', '- Follow translation/UPSTREAM_WORKFLOW.md and STYLE_GUIDE.md.', '- Resolve dynamic/missing includes and refresh effective Hugo dependencies.', '- Review media, theme changes and local path collisions separately.', '- Recheck pinned external references and any floating examples before accepting.', '- Publish only after translation, review, source rebaseline and validation.', '', 'See report.json for hashes, page impact, releases, commits and external references.']
    (out / 'report.md').write_text('\n'.join(lines) + '\n')


def prepare(base, candidate, source, config, known_dependencies, repo=ROOT):
    base, candidate = resolve(base, repo), resolve(candidate, repo)
    root = source['content_root']
    old_tree, new_tree = tree(base, repo), tree(candidate, repo)
    def texts(entries):
        return blobs(entries, [p for p in entries if p.endswith('.md') and (p.startswith(root + '/') or p.startswith('assets/'))], repo)
    before, after = texts(old_tree), texts(new_tree)
    old_deps, old_missing, old_external = closure(before, root)
    new_deps, new_missing, new_external = closure(after, root)
    for asset, pages in known_dependencies.items():
        old_deps[asset].update(pages)
    version = source_version(after.get(root + '/_index.md', b''))
    ancestor = subprocess.run(['git', 'merge-base', '--is-ancestor', base, candidate], cwd=repo, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE).returncode
    if ancestor not in (0, 1):
        raise ValueError('Cannot verify candidate ancestry')
    gate = 'eligible_for_review' if version == source['version'] == config['allowed_version'] and ancestor == 0 else 'blocked'
    raw_changes = changed_files(base, candidate, repo)
    touched_pages = set()
    for row in raw_changes:
        _, pages = classify(row, root, old_deps, new_deps)
        touched_pages.update(pages)
    changed_paths = {p for r in raw_changes for p in (r['old_path'], r['new_path']) if p}
    for asset, pages in sorted(new_deps.items()):
        # An unchanged English asset can become relevant for the first time.
        # Unknown conditional dependencies of changed pages also need triage.
        newly_used = asset not in old_deps or bool(pages - old_deps.get(asset, set()))
        newly_scoped = asset not in known_dependencies and bool(pages & touched_pages)
        if asset in after and asset not in changed_paths and (newly_used or newly_scoped):
            raw_changes.append({'status':'DEPENDENCY', 'old_path':asset if asset in before else None,
                                'path':asset, 'new_path':asset, 'reason':'newly_required_dependency'})
    changes = []
    for row in raw_changes:
        category, pages = classify(row, root, old_deps, new_deps)
        row.update(category=category, affected_pages=pages, translation_state='pending' if category in {'documentation','shared_content'} else 'manual_review' if category != 'out_of_scope' else 'excluded')
        for key, snapshot, path in [('old_sha256', before, row['old_path']), ('new_sha256', after, row['new_path'])]:
            row[key] = hashlib.sha256(snapshot[path]).hexdigest() if path in snapshot else None
        changes.append(row)
    count = int(git('rev-list', '--count', base + '..' + candidate, repo=repo))
    report = {'checked_at': datetime.now(timezone.utc).isoformat(), 'baseline': base, 'candidate': candidate,
              'accepted_version': source['version'], 'candidate_version': version, 'version_gate': gate,
              'baseline_is_ancestor': ancestor == 0, 'new_commit_count': count,
              'commits': git('log', '--format=%H %s', base + '..' + candidate, repo=repo).decode().splitlines(),
              'changes': changes, 'translation_file_count': sum(r['translation_state']=='pending' for r in changes),
              'affected_pages': sorted({p for row in changes if row['category'] in {'documentation','shared_content'} for p in row['affected_pages']}),
              'candidate_dependencies': {p:sorted(v) for p,v in sorted(new_deps.items())},
              'unresolved_includes': {'baseline': old_missing, 'candidate': new_missing},
              'external_references': {'baseline': {k:sorted(v) for k,v in old_external.items()}, 'candidate':{k:sorted(v) for k,v in new_external.items()}},
              'release_check': 'not_requested', 'new_product_releases': [],
              'limitations': ['Conditional includes are conservatively included, even if not rendered in 1.7.', 'Dynamic/missing includes require manual impact review.', 'Remote payload changes behind unchanged URLs are not fetched by this detector.', 'Media and infrastructure impacts require review; page lists are not exhaustive for them.', 'No upstream code, hooks, Hugo templates or scripts are executed.']}
    return report, before, after


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--live', action='store_true', help='Query upstream main and releases; fetch candidate objects')
    mode.add_argument('--target', help='Compare a locally available commit without network access')
    parser.add_argument('--output', type=Path, help='New report directory; must not already exist')
    args = parser.parse_args()
    source = json.loads((ROOT / 'translation/source.json').read_text())
    config = json.loads((ROOT / 'translation/upstream.json').read_text())
    known = json.loads((ROOT / 'translation/dependencies.json').read_text())
    if source['repository'].rstrip('/') != 'https://github.com/' + config['website_repository']:
        raise ValueError('Website repository differs from frozen source')
    out = args.output or ROOT / config['report_directory'] / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    if out.exists():
        raise ValueError(f'Report directory already exists: {out}')
    release_data = None
    if args.live:
        branch = github(f"repos/{config['website_repository']}/commits/{config['website_branch']}")
        target = branch['sha']
        release_data = {'website': releases(config['website_repository']), 'product': releases(config['release_repository'])}
        if not re.fullmatch(r'[0-9a-f]{40}', target):
            raise ValueError('Invalid GitHub commit SHA')
        git('fetch', '--no-tags', '--no-write-fetch-head', source['repository'] + '.git', target)
    else:
        target = args.target
    report, before, after = prepare(source['commit'], target, source, config, known)
    if release_data is not None:
        report['release_check'] = 'completed'
        report['releases'] = release_data
        report['new_product_releases'] = newer_releases(release_data['product'], config['accepted_product_release'])
    local_manifest = ROOT / 'translation/local-pages.json'
    report['local_pages'] = json.loads(local_manifest.read_text()) if local_manifest.exists() else []
    report['local_page_collisions'] = local_url_collisions(after, report['local_pages'])
    if report['local_page_collisions']:
        report['version_gate'] = 'blocked'
    external_manifest = ROOT / 'assets-rus/external/manifest.json'
    report['pinned_external_sources'] = json.loads(external_manifest.read_text()) if external_manifest.exists() else []
    write_packet(out, report, before, after)
    print(f"Report: {out / 'report.md'}")
    print(f"{report['new_commit_count']} commits; {report['translation_file_count']} translation files; {len(report['affected_pages'])} affected pages; gate={report['version_gate']}")
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        # Do not print subprocess stderr: credentials can appear in a caller's remote URL.
        print(f'Upstream check failed ({type(error).__name__}). No baseline was advanced.', file=sys.stderr)
        sys.exit(1)
