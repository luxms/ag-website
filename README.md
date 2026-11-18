# agentgateway 1.7: Russian standalone documentation

The `dranik` branch builds a Russian-only documentation site for agentgateway
standalone **1.7.x**. All 288 scoped pages and their 226 reused source assets
have been translated or verified as code/identifiers only. The site remains a
review preview: a complete independent editorial pass is still pending.
See [translation status](translation/README.md).

The homepage displays the documentation overview. The build excludes the
marketing site, Kubernetes documentation tree, other versions, upstream
Cloudflare routing files, and the old chatbot/analytics integration. Necessary
references to Kubernetes documentation remain external links.

## Build and preview

Requirements: Hugo **0.169.0 or newer**, Go for Hugo modules, and Node.js/npm.

```sh
npm ci
make build
python3 scripts/check-russian-scope.py public
python3 scripts/check-russian-translation.py public --strict
make serve
```

`make build` cleans the configured output directory and writes to `public/`.
`make serve` previews the same standalone-only scope at `http://localhost:1313`.
There are no version-selection flags on this branch.

For a separate build directory:

```sh
hugo --gc --minify --destination public-rus --cleanDestinationDir
python3 scripts/check-russian-scope.py public-rus
```

Set the real publishing URL with Hugo's `--baseURL` when a host is selected.
No production host or deployment has been configured for the Russian site.
Do not publish the review preview as a finished translation until the editorial
review is complete.

## Source and team

[translation/source.json](translation/source.json) freezes the English source
commit. The source directory is named `latest`, but this branch stays on 1.7.x.
[AGENTS.md](AGENTS.md) records team roles, ownership and translation rules.
[translation/progress.json](translation/progress.json) lists translated source
files and their original checksums.

Code examples are preserved exactly, including the upstream installer that
selects its current latest release. This documentation snapshot does not turn
that command into a 1.7-pinned installer.

Original project: [agentgateway/website](https://github.com/agentgateway/website).
Upstream contribution guidance remains in [CONTRIBUTING.md](CONTRIBUTING.md).

## Upstream updates and Dranik

Run `make upstream-check` to detect new upstream commits/releases and prepare
an English/Russian update packet. Follow the
[update workflow](translation/UPSTREAM_WORKFLOW.md) to translate, review and
accept it. Scheduled detection is prepared locally but is not activated on
GitHub; the workflow explains the default-branch requirement.

The [Dranik page](content-rus/docs/standalone/latest/documentation/dranik.md)
documents the project's own differences and is registered separately in
[local-pages.json](translation/local-pages.json). It is published at
`/docs/standalone/latest/documentation/dranik/` and must be preserved during
upstream updates.
