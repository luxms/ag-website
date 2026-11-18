---
title: Повторные попытки
weight: 10
description: "Настройте автоматические повторные попытки при неудачных запросах к бэкендам."
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

Если запрос к бэкенду завершается неудачно, agentgateway может *{{< gloss "Retry" >}}повторить{{< /gloss >}}* его. Каждая повторная попытка направляется в тот же бэкенд маршрута, что и исходный запрос. Чтобы для трафика LLM также отмечать конечную точку как неработоспособную и пробовать другую, используйте [маршрутизацию с переключением на резерв через виртуальные модели]({{< link-hextra path="/documentation/llm/virtual-models/#failover-routing" >}}).

Если не задать `attempts`, неудачный запрос повторяется один раз. Чтобы отключить повторные попытки, задайте `attempts: 0`.

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    retry:
      # Maximum number of retries after the original request.
      # Note: A value of 3 allows up to 3 retries after the initial attempt.
      attempts: 3
      # Optional; if set, a delay between each additional attempt
      backoff: 500ms
      # A list of HTTP response codes to consider retry-able.
      # In addition, retries are always permitted if the request to a backend was never started.
      codes: [429, 500, 503]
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
    retry:
      # Maximum number of retries after the original request.
      # Note: A value of 3 allows up to 3 retries after the initial attempt.
      attempts: 3
      # Optional; if set, a delay between each additional attempt
      backoff: 500ms
      # A list of HTTP response codes to consider retry-able.
      # In addition, retries are always permitted if the request to a backend was never started.
      codes: [429, 500, 503]
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}

Если для запроса включены повторные попытки и у него есть тело HTTP, это тело буферизуется.
Если общий размер тела превышает порог, повторные попытки отключаются.