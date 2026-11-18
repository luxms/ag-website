---
title: Изменение заголовков
weight: 10
description: "Добавляйте, задавайте или удаляйте заголовки HTTP-запросов и ответов."
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}} {{< badge content="Бэкенд" path="/documentation/configuration/backends/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

Для изменения HTTP-запросов и ответов доступны несколько политик.

Политики `requestHeaderModifier` и `responseHeaderModifier` изменяют заголовки запросов и ответов соответственно.
Они позволяют добавлять (`add`), задавать (`set`) или удалять (`remove`) заголовки.
Если заголовок уже существует, `set` заменяет его значение, а `add` добавляет ещё одно.
Agentgateway отклоняет конфигурацию с модификатором заголовков, содержащим недопустимое имя или значение HTTP-заголовка.

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    requestHeaderModifier:
      add:
        x-req-added: value
      remove:
      - x-remove-me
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
    requestHeaderModifier:
      add:
        x-req-added: value
      remove:
      - x-remove-me
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}

Более сложные операции доступны в [политике `transformation`](../transformations).
Как и политики `HeaderModifier`, она позволяет добавлять (`add`), задавать (`set`) и удалять (`remove`) заголовки, а также изменять тела HTTP.
При этом каждое изменение основано на [выражении CEL]({{< link-hextra path="/documentation/configuration/traffic-management/transformations" >}}) вместо статических строк.