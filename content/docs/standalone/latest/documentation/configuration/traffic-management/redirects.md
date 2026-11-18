---
title: Перенаправления
weight: 11
description: "Возвращайте ответ перенаправления с изменённой схемой, хостом, путём или кодом состояния до обращения к бэкенду."
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}} {{< badge content="Бэкенд" path="/documentation/configuration/backends/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

{{< gloss "Redirect" >}}Перенаправления{{< /gloss >}} позволяют вернуть прямой ответ, направляющий пользователя на другой адрес.

Значения `path.full` и `path.prefix` должны начинаться с `/`. Если маршрут использует `path.prefix` и не делегирует обработку группе маршрутов, все его условия сопоставления должны использовать `pathPrefix`. Agentgateway отклоняет конфигурацию, которая нарушает эти правила.

Например, следующая конфигурация возвращает ответ `307 Temporary Redirect` с заголовком `location: https://example.com/new-path`:

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    requestRedirect:
      scheme: https
      authority:
        full: example.com
      path:
        full: /new-path
      status: 307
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
    requestRedirect:
      scheme: https
      authority:
        full: example.com
      path:
        full: /new-path
      status: 307
```
{{< /tab >}}
{{< /tabs >}}