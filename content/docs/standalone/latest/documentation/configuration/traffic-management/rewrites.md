---
title: Перезапись
weight: 13
description: "Изменяйте хост или путь запроса перед его передачей бэкенду через agentgateway."
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

Изменяйте URL входящих запросов с помощью политик {{< gloss "Rewrite" >}}перезаписи{{< /gloss >}}.

Значения `path.full` и `path.prefix` должны начинаться с `/`. Если маршрут использует `path.prefix` и не делегирует обработку группе маршрутов, все его условия сопоставления должны использовать `pathPrefix`. Agentgateway отклоняет конфигурацию, которая нарушает эти правила.

Например, следующая конфигурация изменяет имя хоста запроса на `example.com`, а путь — на `/new-path`.

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    urlRewrite:
      authority:
        full: example.com
      path:
        full: /new-path
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{< /tab >}}
{{< tab name="На основе маршрутов" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- policies:
    urlRewrite:
      authority:
        full: example.com
      path:
        full: /new-path
  backends:
  - host: example.com:443
```
{{< /tab >}}
{{< /tabs >}}