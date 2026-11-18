---
title: Прямой ответ
weight: 14
description: "Возвращайте фиксированный код состояния и тело ответа напрямую из agentgateway без передачи запроса бэкенду."
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

Возвращайте собственный ответ на запрос с помощью политики {{< gloss "Direct Response" >}}прямого ответа{{< /gloss >}}, не передавая запрос бэкенду.

Например, следующая конфигурация возвращает ответ `404 Not found!`.

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    directResponse:
      body: "Not found!"
      status: 404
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
    directResponse:
      body: "Not found!"
      status: 404
```
{{< /tab >}}
{{< /tabs >}}

Задайте либо `body`, либо `bodyExpression`. Agentgateway отклоняет конфигурацию, в которой политика прямого ответа задаёт оба поля.

## Условное выполнение {#conditional-execution}

Чтобы возвращать прямой ответ только при выполнении условия CEL, используйте поле `conditional`. Например, возвращайте `410 Gone` для устаревших путей, пропуская остальные запросы к бэкенду. Подробнее см. в разделе [Условные политики]({{< link-hextra path="/documentation/configuration/policies/conditional-policies" >}}).
