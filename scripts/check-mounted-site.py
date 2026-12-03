#!/usr/bin/env python3
"""Check local documentation URLs and FlexSearch paths in a Hugo build."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit


REDIRECT = re.compile(r'\burl=(.*)', re.IGNORECASE)
SEARCH_DATA = re.compile(r'''["']([^"']+\.search-data\.[^"']+\.json)["']''')


class DocumentLinks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.has_sidebar = False
        self.release_labels = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.has_sidebar |= 'data-sidebar-item' in attrs
        label = attrs.get('aria-label', '')
        if tag == 'a' and label.startswith('Документация agentgateway'):
            self.release_labels.append(label)
        for field in ('href', 'src', 'poster'):
            if attrs.get(field):
                self.links.append((f'{tag}[{field}]', attrs[field]))
        srcset = attrs.get('srcset', '')
        if not srcset.startswith('data:'):
            for item in srcset.split(','):
                if fields := item.split():
                    self.links.append((f'{tag}[srcset]', fields[0]))
        if tag == 'meta' and attrs.get('http-equiv', '').lower() == 'refresh':
            if target := REDIRECT.search(attrs.get('content', '')):
                self.links.append(('redirect', target[1].strip()))


def run(public, mount):
    files = {file.relative_to(public).as_posix(): file
             for file in public.rglob('*') if file.is_file()}
    errors = set()
    references = 0

    def check(source, kind, reference):
        nonlocal references
        path = '/' + source.removesuffix('index.html')
        parsed = urlsplit(urljoin(mount + path, reference))
        if not parsed.path or parsed.netloc or parsed.scheme or reference.startswith('#'):
            return
        references += 1
        path = unquote(parsed.path)
        if mount and path != mount and not path.startswith(mount + '/'):
            errors.add(f'{source}: {kind} outside mount: {reference}')
            return
        physical = path.removeprefix(mount).lstrip('/')
        directory = physical.rstrip('/')
        index = f'{directory}/index.html' if directory else 'index.html'
        if physical not in files and index not in files:
            errors.add(f'{source}: {kind} missing target: {reference}')

    pages = 0
    search_routes = 0
    search_indexes = set()
    source = json.loads((Path(__file__).resolve().parents[1] / 'translation/source.json').read_text())
    expected_label = 'Документация agentgateway ' + source['product_release'].removeprefix('v')
    sidebar_page = 'docs/standalone/latest/documentation/configuration/routes/index.html'
    has_sidebar = False
    for path, file in files.items():
        # The upstream static directory also contains a prebuilt demo app
        # with its own deployment base. It is outside the docs templates.
        if path.endswith('.html') and not path.startswith('live-ui/'):
            parser = DocumentLinks()
            parser.feed(file.read_text())
            pages += 1
            if parser.release_labels and parser.release_labels != [expected_label]:
                errors.add(f'{path}: incorrect visible release label: {parser.release_labels}')
            if path == 'index.html' or parser.has_sidebar:
                if parser.release_labels != [expected_label]:
                    errors.add(f'{path}: missing expected release label {expected_label}')
            for kind, reference in parser.links:
                check(path, kind, reference)
            if path == sidebar_page:
                has_sidebar = parser.has_sidebar
        elif '.search-data.' in path and file.suffix == '.json':
            for route in json.loads(file.read_text()):
                check(path, 'search route', route)
                search_routes += 1
        elif '.search.' in path and file.suffix == '.js':
            for reference in set(SEARCH_DATA.findall(file.read_text())):
                check(path, 'search index', reference)
                search_indexes.add(reference)

    if not has_sidebar:
        errors.add(f'{sidebar_page}: documentation sidebar is missing')
    if not search_routes:
        errors.add('No FlexSearch routes found')
    if not search_indexes:
        errors.add('No FlexSearch index URLs found in the generated search script')
    for error in sorted(errors):
        print(error, file=sys.stderr)
    print(f'Checked {pages} documentation HTML files, {references} local references, '
          f'{search_routes} search routes and the documentation sidebar')
    return int(bool(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('public', type=Path)
    parser.add_argument('--base-path', default='/', help='Deployment path, e.g. /ui/docs/')
    args = parser.parse_args()
    if not args.base_path.startswith('/') or args.base_path.startswith('//'):
        parser.error('--base-path must be an absolute URL path')
    return run(args.public, args.base_path.rstrip('/'))


if __name__ == '__main__':
    sys.exit(main())
