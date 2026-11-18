---
title: Зеркалирование
weight: 10
description: "Отправляйте копии запросов в дополнительные бэкенды для теневого тестирования."
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}} {{< badge content="Бэкенд" path="/documentation/configuration/backends/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

{{< gloss "Mirroring" >}}Зеркалирование{{< /gloss >}} позволяет отправлять копию каждого запроса в дополнительный бэкенд.
При неудаче такие запросы не повторяются.
Задайте `percentage` в диапазоне от `0.0` до `1.0`. Например, `0.5` зеркалирует половину запросов. Agentgateway отклоняет конфигурацию со значением вне этого диапазона, например `percentage: 50`.

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    requestMirror:
      backend:
        host: localhost:8080
      # Mirror 50% of requests
      percentage: 0.5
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
    requestMirror:
      backend:
        host: localhost:8080
      # Mirror 50% of requests
      percentage: 0.5
  backends:
  - host: localhost:8000
```
{{< /tab >}}
{{< /tabs >}}