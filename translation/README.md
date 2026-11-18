# Russian standalone 1.7 documentation

Frozen English source: `33cf4cdf4b4c1d02119b7cef788fcf2eca953ac9`.
The directory named `latest` continues to mean this 1.7.x snapshot.
Only its documentation tree and the documentation overview are built.

Follow the [translation style guide](STYLE_GUIDE.md) for all translations and
editorial reviews. It records required terminology and user-approved rules.

For new upstream commits and releases, follow the
[update workflow](UPSTREAM_WORKFLOW.md). `make upstream-check` prepares an
English/Russian change packet without changing the accepted source.
Custom Dranik content lives in `content-rus/` and is registered separately in
`local-pages.json`; it is not included in the upstream translation counts.

All 288 content pages and 226 effective shared source assets are translated or
verified to contain only code and identifiers. The three imported v1.7.0
configuration/CEL reference extracts and the site's glossary and navigation
are also localized. Code examples, identifiers, URLs, product names and actual
English application controls remain as in the source. Screenshots show the
original product UI; diagram source inside fenced examples is unchanged.

A complete independent editorial review of every page is still pending.
The translation-status banner was removed at the user's request; review status
remains recorded here and in the translation metadata. Completed independent checks
are recorded in the batch manifests; structural validation and selected
technical reviews do not substitute for that full review.

## Inventory and review

- `source.json`: frozen commit and version policy.
- `dependencies.json`: effective shared content dependencies, including the
  Azure `reuse-append` table.
- `progress.json`: all scoped files, ownership, source hashes and dependency
  completion. Regenerate with `python3 scripts/update-russian-progress.py`.
- `batches/*-ownership.json`: exclusive editing assignments.
- `batches/pilot.json`: the original pilot inventory, retained as evidence.
- `batches/*.json`: translation and actual review evidence.
- `baseline-headings.json`: original heading IDs; never regenerate it from
  translated content.
- `validation.json`: final local build, integrity, scope and browser smoke results.
- `english-allowlist.json`: exact rendered exceptions with reasons, covering
  command names, product names, literal errors, code and real product controls.
- `sources/external/` and `assets-rus/external/manifest.json`: frozen English
  reference extracts and provenance for their Russian versions.

GPT-6.1 Sol translators and lead handled content and Hugo integration.
GPT-6 Astra performed independent comparison and translated explicitly
assigned shared batches. The lead checked selected security, storage and cost
semantics in those batches; additional cross-review evidence is recorded in
`batches/translator-a-review.json`.

## Integration decisions

The homepage renders the real documentation overview in its original version
context, preserving conditional includes. Documentation URLs remain under
`/docs/standalone/latest/`. Marketing pages, Kubernetes documentation, other
versions, language/version selectors and the upstream chatbot are excluded.
References to excluded Kubernetes docs open the upstream website.

Two already-broken upstream references (configuration schema and CEL context)
resolve to the corresponding v1.7.0 schema files on GitHub. The static schema
table override fixes the upstream double-escaped row-filter expression; the
original shortcode arguments remain unchanged as exact lookup keys. Its
extraction rule is documented in the external reference manifest.

The theme is pinned in `go.mod`. It emits a `.Site.Data` deprecation warning
with Hugo 0.169; the local build succeeds. Project settings use the current
`locale` and module mount `files` keys.

## Local validation

```sh
npm ci
python3 scripts/update-russian-progress.py
make build
python3 scripts/check-russian-scope.py public
python3 scripts/check-russian-translation.py public --strict
git diff --check
```

The scope checker verifies local link destinations and the publication
boundary. The translation checker compares all scoped source fences,
shortcode control parameters, explicit anchors, external reference identifiers
and the 1,535 original rendered heading IDs. Its English-text heuristic is a
review aid; exact exceptions are individually classified, not automatically
accepted. It does not prove complete semantic equivalence.

`make serve` previews at `http://localhost:1313`. The active review preview
uses `public-rus/` at `http://localhost:8765/`. Rebuild that directory with:

```sh
hugo --gc --minify --destination public-rus --cleanDestinationDir
```

The Russian CI workflow runs the build and structural checks, but it has not
been executed remotely in this task. No commit, push or public deployment was
performed. Installer commands and external example URLs retain the frozen
source text; a floating installer URL is not converted into a 1.7-pinned
installer by freezing the documentation.

Final local checks passed for 514 upstream source files, all 335 rendered HTML
files including the custom Dranik page and redirects, and all 1,535 heading
IDs at the 332 baseline URLs. The
strict English audit has zero unclassified candidates after 50 individually
justified exceptions. Desktop/mobile smoke checks verified Russian search,
Markdown preview and Unicode download filenames; no JavaScript exceptions were
observed. See `validation.json` for scope and limitations.
