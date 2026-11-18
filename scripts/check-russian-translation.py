#!/usr/bin/env python3
"""Read-only translation audit: integrity errors and English-prose candidates.

Candidates require editorial classification, not automatic replacement. Code,
actual product UI labels, identifiers and names may legitimately remain English.
Use --strict only after recording justified exact-text exceptions in the optional
translation/english-allowlist.json (list of {text, reason} objects).
"""
import argparse
from collections import Counter
from html.parser import HTMLParser
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

REPO = Path(__file__).resolve().parents[1]
PREFIX = '/docs/standalone/latest/'
BLOCKS = {'p', 'li', 'td', 'th', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'button', 'figcaption', 'label', 'summary'}
SKIP = {'script', 'style', 'pre', 'code', 'svg', 'math'}
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
CYRILLIC = re.compile('[А-Яа-яЁё]')
ENGLISH_GRAMMAR = re.compile(r'\b(the|this|that|these|those|you|your|with|without|from|for|when|which|where|will|can|must|should|use|set|configure|returns|allows|default|enable|disable|request|response|name|type|description|optional|required)\b', re.I)


def fences(text):
    result, block, marker = [], [], None
    for line in text.splitlines(keepends=True):
        found = re.match(r'^\s*(`{3,}|~{3,})', re.sub(r'^\s*(?:>\s*)+', '', line))
        if marker:
            block.append(line)
            if found and found[1][0] == marker[0] and len(found[1]) >= len(marker):
                result.append(''.join(block)); block, marker = [], None
        elif found:
            marker, block = found[1], [line]
    if marker:
        raise ValueError('Unclosed code fence')
    return result


def shortcodes(text):
    # Only display parameters may change. Paths, gates, keys, positions and
    # every other argument must match in the same sequence.
    return [re.sub(r'\b(title|subtitle|caption|alt|description|text|label)="[^"]*"', r'\1="DISPLAY"',
                   re.sub(r'^(\{\{[%<]\s*badge\b[^}]*?)\bcontent="[^"]*"', r'\1content="DISPLAY"', re.sub(r'^(\{\{[%<]\s*tab\b[^}]*?)\bname="[^"]*"', r'\1name="DISPLAY"', code)))
            for code in (re.sub(r'[ \t]+\n', '\n', c) for c in re.findall(r'\{\{[<%].*?[>%]\}\}', text, re.S))]


def english_candidate(text, kind):
    text = ' '.join((text or '').split())
    words = re.findall(r'[A-Za-z]+', text)
    if not words:
        return False
    if not CYRILLIC.search(text):
        return (len(words) >= 4 and bool(ENGLISH_GRAMMAR.search(text))) or len(words) >= 9 or (kind in {'h1','h2','h3','h4','th','aria-label','title','placeholder'} and len(words) >= 3)
    # Flag long untranslated clauses inside otherwise Russian prose.
    return any(len(re.findall(r'[A-Za-z]+', part)) >= 7 and ENGLISH_GRAMMAR.search(part)
               for part in re.split(r'[А-Яа-яЁё]+', text))


class PageAudit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.candidates = []
        self.headings = []
        self.fragments = []
        self.ids = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        hidden = any(x['skip'] for x in self.stack) or tag in SKIP
        frame = {'tag': tag, 'skip': hidden, 'text': [], 'heading': tag in {'h2','h3','h4','h5','h6'}}
        if attrs.get('id'):
            self.ids.append(attrs['id'])
            if frame['heading'] or any(x['heading'] for x in self.stack):
                self.headings.append(attrs['id'])
        if tag == 'a' and (attrs.get('href') or '').startswith('#'):
            self.fragments.append(attrs['href'][1:])
        if not hidden:
            for key in ('aria-label', 'title', 'placeholder', 'alt'):
                value = attrs.get(key, '')
                if english_candidate(value, key):
                    self.candidates.append({'kind': key, 'text': ' '.join(value.split())})
            if tag == 'meta' and attrs.get('name') == 'description':
                value = attrs.get('content', '')
                if english_candidate(value, 'description'):
                    self.candidates.append({'kind': 'description', 'text': value})
        if tag not in VOID:
            self.stack.append(frame)

    def handle_data(self, data):
        if any(x['skip'] for x in self.stack):
            return
        for frame in reversed(self.stack):
            if frame['tag'] in BLOCKS:
                frame['text'].append(data)
                break

    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i]['tag'] == tag:
                for frame in self.stack[i:]:
                    text = ' '.join(''.join(frame['text']).split())
                    if not frame['skip'] and english_candidate(text, frame['tag']):
                        self.candidates.append({'kind': frame['tag'], 'text': text})
                del self.stack[i:]
                break


def run(root):
    source = json.loads((REPO / 'translation/source.json').read_text())['commit']
    dependencies = json.loads((REPO / 'translation/dependencies.json').read_text())
    paths = sorted(set(dependencies) | {str(p.relative_to(REPO)) for p in (REPO / 'content/docs/standalone/latest').rglob('*.md')})
    errors = []
    for path in paths:
        old = subprocess.check_output(['git', 'show', f'{source}:{path}'], cwd=REPO, text=True)
        new = (REPO / path).read_text()
        try:
            if fences(old) != fences(new): errors.append({'kind':'fences', 'path':path})
        except ValueError as error:
            errors.append({'kind':'fences', 'path':path, 'detail':str(error)})
        if shortcodes(old) != shortcodes(new): errors.append({'kind':'shortcodes', 'path':path})
        if re.findall(r'\{#[^}]+\}', old) != [x for x in re.findall(r'\{#[^}]+\}', new) if x in re.findall(r'\{#[^}]+\}', old)]:
            errors.append({'kind':'explicit_anchors', 'path':path})
    baseline = json.loads((REPO / 'translation/baseline-headings.json').read_text())
    allow_path = REPO / 'translation/english-allowlist.json'
    allowlist = json.loads(allow_path.read_text()) if allow_path.exists() else []
    allowed = {x['text'] for x in allowlist if x.get('reason')}
    # All rendered HTML receives a prose audit. Only translated upstream URLs
    # have an English heading baseline; local pages must not invent one.
    rendered_pages = {url: (root / url.strip('/') / 'index.html', ids)
                      for url, ids in baseline.items()}
    for page in root.rglob('*.html'):
        url = '/' + page.relative_to(root).as_posix().removesuffix('index.html')
        rendered_pages.setdefault(url, (page, None))
    local_manifest = REPO / 'translation/local-pages.json'
    if local_manifest.exists():
        for entry in json.loads(local_manifest.read_text()):
            path, url = entry['path'], entry['url']
            if not path.startswith('content-rus/') or '..' in Path(path).parts or not url.startswith(PREFIX) or '..' in Path(url).parts:
                errors.append({'kind':'invalid_local_page', 'path':path}); continue
            if not (REPO / path).is_file() or not (root / url.strip('/') / 'index.html').is_file():
                errors.append({'kind':'missing_local_page', 'path':path})
            if url in baseline:
                errors.append({'kind':'local_upstream_collision', 'path':url})
    candidates, rendered = [], 0
    for url, (page, original_ids) in rendered_pages.items():
        if not page.exists():
            errors.append({'kind':'missing_page', 'path':url}); continue
        audit = PageAudit(); audit.feed(page.read_text()); rendered += 1
        if original_ids is not None and original_ids != audit.headings:
            errors.append({'kind':'heading_ids','path':url,'missing':list((Counter(original_ids)-Counter(audit.headings)).elements()),'added':list((Counter(audit.headings)-Counter(original_ids)).elements()),'order_changed':Counter(original_ids)==Counter(audit.headings)})
        seen = set()
        for item in audit.candidates:
            key = (item['kind'], item['text'])
            if key not in seen and item['text'] not in allowed:
                candidates.append({'path':url, **item}); seen.add(key)
    external = REPO / 'assets-rus/external/manifest.json'
    if external.exists():
        for entry in json.loads(external.read_text()):
            original = (REPO / entry['extracted_source']).read_text()
            translated = (REPO / 'assets-rus' / entry['asset']).read_text()
            if hashlib.sha256(original.encode()).hexdigest() != entry['extracted_sha256']:
                errors.append({'kind':'external_source_hash','path':entry['extracted_source']})
            if re.findall(r'`[^`]+`', original) != re.findall(r'`[^`]+`', translated):
                errors.append({'kind':'external_inline_code','path':entry['asset']})
    grouped = {}
    for item in candidates:
        group = grouped.setdefault(item['text'], {'text':item['text'], 'kinds':[], 'paths':[]})
        if item['kind'] not in group['kinds']: group['kinds'].append(item['kind'])
        if item['path'] not in group['paths']: group['paths'].append(item['path'])
    return {'english_candidates_grouped':list(grouped.values()),'source':source,'source_files_checked':len(paths),'rendered_pages_checked':rendered,'integrity_errors':errors,'english_candidates':candidates,'limitations':['English candidates need editorial review; product names and exact UI labels may be intentional.','Images, SVG diagrams, code samples and embedded scripts are excluded from prose detection.','This checker does not certify translation accuracy or verify external services.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('public', type=Path)
    parser.add_argument('--json', type=Path, help='Write the complete diagnostic report')
    parser.add_argument('--strict', action='store_true', help='Fail on unclassified English candidates as well as integrity errors')
    args = parser.parse_args()
    result = run(args.public.resolve())
    if args.json: args.json.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(f"Checked {result['source_files_checked']} source files and {result['rendered_pages_checked']} rendered pages")
    print(f"Integrity errors: {len(result['integrity_errors'])}; English candidates: {len(result['english_candidates'])}")
    print(f"Unique English candidate texts: {len(result['english_candidates_grouped'])}")
    for error in result['integrity_errors'][:30]: print(json.dumps(error,ensure_ascii=False))
    return int(bool(result['integrity_errors']) or (args.strict and bool(result['english_candidates'])))


if __name__ == '__main__':
    sys.exit(main())
