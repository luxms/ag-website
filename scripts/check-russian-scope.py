#!/usr/bin/env python3
"""Check the built Russian site boundary and the translation's code integrity."""
import html
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

REPO = Path(__file__).resolve().parents[1]
PREFIX = "docs/standalone/latest/"
ATTR = re.compile(r'''<a\b[^>]*?\bhref\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))''')


def fences(text):
    blocks, current, marker = [], [], None
    for line in text.splitlines(keepends=True):
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            current.append(line)
            if match and match[1][0] == marker[0] and len(match[1]) >= len(marker):
                blocks.append("".join(current))
                current, marker = [], None
        elif match:
            marker, current = match[1], [line]
    if marker:
        raise ValueError("Unclosed fenced code block")
    return blocks


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "public").resolve()
    errors = set()
    source = json.loads((REPO / "translation/source.json").read_text())
    inventory = json.loads((REPO / "translation/progress.json").read_text())
    for entry in inventory["files"]:
        name = entry["path"]
        original = subprocess.check_output(
            ["git", "show", f'{source["commit"]}:{name}'], cwd=REPO, text=True
        )
        if fences(original) != fences((REPO / name).read_text()):
            errors.add(f"Code fences changed: {name}")

    pages = list(root.rglob("*.html"))
    if not (root / "index.html").is_file():
        errors.add("Missing documentation homepage")
    for path in pages:
        name = path.relative_to(root).as_posix()
        if name not in {"index.html", "404.html"} and not name.startswith(PREFIX):
            errors.add(f"Out-of-scope HTML: {name}")
        text = path.read_text()
        if name == "index.html" and not re.search(r'<html[^>]*\blang=[\"\']?ru', text):
            errors.add("Homepage language is not Russian")
        if name == "index.html" and "why-agentgateway" not in text:
            errors.add("Homepage does not render the documentation overview")
        # The upstream reference pages contain embedded HTML examples, so check
        # actual href attributes only, not arbitrary strings resembling URLs.
        page_url = "/" + name.removesuffix("index.html")
        for match in ATTR.finditer(text):
            href = html.unescape(next(x for x in match.groups() if x is not None))
            url = urlsplit(href)
            if url.scheme or url.netloc or not url.path:
                continue
            target_url = urlsplit(urljoin(page_url, href))
            target = root / unquote(target_url.path).lstrip("/")
            if target.is_dir():
                target /= "index.html"
            if not target.exists():
                errors.add(f"Missing local link: {target_url.path}")
        if 'class="version-dropdown' in text or 'class=version-dropdown' in text:
            errors.add(f"Unexpected version selector: {name}")
    for excluded in ["_worker.js", "_redirects"]:
        if (root / excluded).exists():
            errors.add(f"Upstream routing file included: {excluded}")
    if errors:
        print("\n".join(sorted(errors)), file=sys.stderr)
        return 1
    print(f"PASS: {len(pages)} HTML files restricted to standalone {source['version']}; local links resolve.")
    print(f'PASS: code fences unchanged in {len(inventory["files"])} translated source files.')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
