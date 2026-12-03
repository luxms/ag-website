# Russian standalone documentation

This branch translates only agentgateway standalone **1.8.x**. Read
`translation/source.json` for the frozen English source commit. The directory
named `latest` does not authorize following a newer upstream release.

For upstream updates, follow `translation/UPSTREAM_WORKFLOW.md`. Detection
must not advance the accepted source or overwrite Russian content. LLM Security Gateway
pages in `content-rus/` are local content, registered in
`translation/local-pages.json`, and are never upstream translation targets.

## Team and ownership

- Lead / Hugo engineer: scope, build configuration, navigation, integration,
  translation inventory and validation; GPT-6.2 Sol.
- Translator A: quickstarts, then explicitly assigned content batches;
  GPT-6.2 Sol.
- Translator B: installation and concepts, then explicitly assigned batches;
  GPT-6.2 Sol.
- Reviewer: independent English/Russian comparison, terminology, commands and
  technical meaning; GPT-6 Astra.

The user authorized this translation team. Assign exclusive file ownership
before parallel edits, including shared assets. No concurrent edits to a shared
include. Ask the lead to allocate dependencies outside your batch.

## Translation contract

- Read and follow [the translation style guide](translation/STYLE_GUIDE.md)
  before translating or reviewing prose. In particular, `test server` means
  «тестовый сервер» and `test installations` means «тестовые инсталляции»;
  never render such server wording as «пример сервера».
- Edit Russian prose in place on `dranik`; Git preserves the English snapshot.
- Preserve code fences byte-for-byte, identifiers, URLs, versions, shortcode
  control parameters and explicit anchors. Translate display text only.
- Preserve English labels of the actual product UI so instructions match it.
- Preserve existing heading anchors when translating heading text.
- Use «шлюз», «маршрут», «политика», «провайдер LLM», «сервер MCP»,
  «исполняемый файл», «веб-интерфейс», «автономный режим (standalone)».
- Translate complete sentences naturally, retain qualifications and warnings,
  and never add product behavior absent from the source.
- A translated wrapper is incomplete until its rendered shared prose is also
  translated. Code-only includes do not require translation.
- Track pending editorial review in translation metadata and the README. The
  user requested removal of the translation-status banner from all pages.
  Do not describe the translation as fully reviewed until that review is complete.

## Validation

`npm ci` installs the locked CSS dependencies. `make build` builds only the
mounted standalone 1.8 tree. `make serve` previews the same scope.
Run `python3 scripts/check-russian-scope.py public` after building and
`git diff --check` before handing off. Compare translated fences and shortcode
control parameters with the frozen source. Report local checks separately from
CI and deployment. Preserve unrelated work and stage only intended files.
