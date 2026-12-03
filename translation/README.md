# Russian standalone documentation for agentgateway 1.8.1

Frozen English website source: `e463ace87078db8dd8c9498798398220083825a2`.
The `latest` directory at this commit describes standalone **1.8.x** and selects
product patch **1.8.1**. A later upstream commit is not automatically accepted.
The previous Russian 1.7 publication remains in Git history and its original
working directory. This migration was explicitly requested by the user.

All **297 source pages and 240 effective shared assets** are translated or
contain only code/identifiers. The custom LLM Security Gateway page is maintained separately.
The English heading baseline was regenerated from the exact candidate in a
separate English Hugo build: 350 URLs, including aliases, and 1,640 heading IDs.
The final Russian site contains 353 HTML files, including redirects and utility
pages. No marketing homepage, Kubernetes documentation or other version is built.

Follow [STYLE_GUIDE.md](STYLE_GUIDE.md). Actual product UI labels, code, URLs,
identifiers and screenshot UI remain as in the source. Three imported reference
extracts deliberately retain upstream's **v1.8.0** pin; the website's 1.8.1
snapshot itself uses those references. Their immutable source commit and hashes
are recorded in `assets-rus/external/manifest.json`.

A complete independent editorial review is still pending. Risk-based semantic
review and structural checks are recorded in `updates/1.8.1/`; they do not amount
to approval of every sentence. There is no translation-status banner on pages.

## Build and validate

```sh
npm ci
make build
python3 scripts/check-russian-scope.py public
python3 scripts/check-russian-translation.py public --strict
python3 scripts/check-mounted-site.py public
git diff --check
```

`make serve` previews the same scoped sources. The normal web templates support
both `/` and an arbitrary mount such as `/ui/docs/`; navigation, sidebar, redirects
and the Russian search index are generated with the selected base path.

## Online-serving bundles

```sh
make build-bundle
```

This validates the root site, builds the mounted site and writes:

- `out/bundles/agentgateway-1.8.1-ru.tgz`: static files for hosting under `/ui/docs/`.
- `out/bundles/agentgateway-1.8.1-ru.pack`: AGWDOCS1 bundle for the gateway.
- `out/bundles/agentgateway-1.8.1-ru.json`: source provenance, sizes and SHA-256 sums.

The archive has `index.html` at its root. Extract it into the directory served
at `/ui/docs/`; the full entry point is `/ui/docs/docs/standalone/latest/`.
`documentation-version.json` inside both formats identifies the product release,
website commit, language and mount. Every decompressed asset in both formats is
compared byte-for-byte with the built site. The pack compresses individual assets
with gzip level 9; the tgz compresses the entire tar with gzip level 9.

To build for a different static-hosting path, set `BUNDLE_BASE_PATH`, for example:

```sh
BUNDLE_BASE_PATH=/ BUNDLE_DIR=out/root-bundles make build-bundle
```

The gateway configuration expects the pack built for its documentation path:

```yaml
config:
  documentationBundle: /opt/agentgateway/agentgateway-1.8.1-ru.pack
```

Loading a replacement bundle requires restarting the gateway. Generating these
artifacts does not deploy them or restart a running service. The Python packager
comes from `luxms/agentgateway` commit `903b12bdd`; this online packaging path is
independent of PDF generation. Generated files are not committed to Git.

## Upstream updates and review records

See [UPSTREAM_WORKFLOW.md](UPSTREAM_WORKFLOW.md). `make upstream-check` only
prepares a comparison packet; it cannot overwrite translations or advance the
accepted source. The minor-version gate now allows review of 1.8.x candidates.
The 1.7-to-1.8 gate override and translation assignments are recorded in
`updates/1.8.1/`. Local pages in `content-rus/` are never upstream targets.

`source.json`, `dependencies.json`, `baseline-headings.json`, the current batch
ownership manifests and `progress.json` describe this accepted source snapshot.
Historical review files retain their original source SHA and do not certify
newer prose. `validation.json` records local checks separately from CI and
public deployment. The Russian GitHub workflow builds and validates both serving
formats and retains bundles as downloadable Actions artifacts for 30 days.
