---
title: Повторные попытки
weight: 10
description: "Настройте автоматические повторные попытки при неудачных запросах к бэкендам."
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

Если запрос к бэкенду завершается неудачно, agentgateway может *{{< gloss "Retry" >}}повторить{{< /gloss >}}* его. Каждая повторная попытка направляется в тот же бэкенд маршрута, что и исходный запрос. Чтобы для трафика LLM также отмечать конечную точку как неработоспособную и пробовать другую, используйте [маршрутизацию с переключением на резерв через виртуальные модели]({{< link-hextra path="/documentation/llm/virtual-models/#failover-routing" >}}).

## Настройка повторных попыток {#configure}

Добавьте политику `retry` к слушателю MCP, шлюзу LLM или маршруту. Если не указать `attempts`, неудачный запрос повторяется один раз. Чтобы отключить повторные попытки, задайте `attempts` равным `0`.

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
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  port: 3000
  policies:
    retry:
      # Retry rate-limited and unavailable provider responses up to 2 times.
      attempts: 2
      # Wait 5 seconds between attempts, to give the provider's rate limit time to reset.
      backoff: 5s
      codes: [429, 503]
  models:
  - name: gpt-4o-mini
    provider: openai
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

## Повторные попытки для запросов с большим телом {#large-bodies}

Если для запроса с HTTP-телом включены повторные попытки, тело помещается в буфер, чтобы его можно было отправить повторно.
Если размер тела превышает предел буфера фронтенда, запрос не повторяется. По умолчанию предел составляет 2 Мб, а для запросов LLM — 32 Мб.
Чтобы повторять запросы с большим телом, увеличьте предел в поле `frontendPolicies.http.maxBufferSize`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  http:
    # Maximum request or response body size to buffer, in bytes.
    maxBufferSize: 10485760
```

## Выбор запросов и ответов для повторных попыток {#conditions}

По умолчанию попытка повторяется, если код ответа указан в `codes`. Решение можно уточнить двумя необязательными выражениями CEL.

* `precondition` вычисляется по запросу до отправки. Если выражение возвращает `false`, запрос отправляется один раз без повтора. Используйте `precondition`, чтобы повторять только идемпотентные запросы, например `GET`.
* `condition` вычисляется по каждому ответу. Попытка повторяется, если код ответа указан в `codes` или выражение `condition` возвращает `true`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- policies:
    retry:
      attempts: 2
      backoff: 200ms
      codes: [503]
      # Optional; a CEL expression on the request. When false, the request is never retried.
      precondition: 'request.method == "GET"'
      # Optional; a CEL expression on each response. When true, the response is also retried.
      condition: 'response.headers["x-retry"] == "true"'
  backends:
  - host: localhost:8080
```

В этой конфигурации запрос `GET` с ответом `503` поступает на бэкенд три раза: исходный запрос и две повторные попытки с интервалом 200 миллисекунд. Запрос `POST` с ответом `503` поступает на бэкенд один раз. Для запроса `GET` ответ `200` с заголовком `x-retry: true` приводит к таким же повторным попыткам, как ответ `503`.

Каждая повторная попытка содержит заголовок `x-retry-attempt` с номером попытки начиная с `1`. В исходном запросе этого заголовка нет. Бэкенд может использовать его, чтобы отличать повторные попытки от новых запросов.
