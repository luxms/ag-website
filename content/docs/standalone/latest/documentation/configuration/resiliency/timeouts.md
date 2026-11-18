---
title: Тайм-ауты
weight: 10
description: "Задайте тайм-ауты запросов и обращений к бэкендам, чтобы избежать слишком долгого ожидания."
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}} {{< badge content="Бэкенд" path="/documentation/configuration/backends/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

{{< gloss "Timeout" >}}Тайм-ауты{{< /gloss >}} позволяют возвращать ошибку для запросов, обработка которых занимает слишком много времени.

> [!NOTE]
> Тайм-ауты ограничивают длительность запроса. Чтобы промежуточный узел не закрывал длительный поток MCP во время простоя, используйте `sseKeepAlive` на MCP-бэкенде. Подробнее см. в разделе [Поддержание неактивных потоков MCP]({{< link-hextra path="/documentation/mcp/configuration-modes#sse-keep-alive" >}}).

## Тайм-ауты маршрута {#route-timeouts}

На маршруте можно настроить следующие типы тайм-аутов.

|Тайм-аут|Описание|
|-|-|
|`requestTimeout`|Время на входящий запрос, включая все повторные попытки, до возврата заголовков ответа клиенту. Не ограничивает длительность потоковой передачи тела ответа клиенту.|
|`backendRequestTimeout`|Время на каждый запрос к бэкенду, включая получение заголовков и буферизуемого тела ответа. Каждая повторная попытка получает собственный лимит времени. Получение заголовков не сбрасывает и не отменяет срок чтения буферизуемого тела. Тайм-аут не ограничивает потоковую передачу тела без буферизации.|
|`responseIdleTimeout`|Максимальное время ожидания следующего фрейма тела ответа от вышестоящего сервиса. Время обработки тела, буферизации проверок ответа, преобразования ответа и ожидания приёма данных клиентом не учитывается. Используйте этот параметр для завершения зависшего потока бэкенда без ограничения общей длительности работающего потока. Тайм-аут отключён, если поле не задано или равно нулю. Он не применяется к ответам с переключением протокола, поэтому не завершает WebSocket и туннели CONNECT.|

Срок `backendRequestTimeout` также действует при буферизации тела для обработки: проверке тела через CEL, обработке ответов MCP без SSE, ответов A2A и ответов внешней авторизации. Например, при тайм-ауте `5s` и получении заголовков через `1s` на чтение буферизуемого тела остаётся `4s`.

Для потоковых ответов ограничивайте ожидание следующего фрейма тела с помощью `responseIdleTimeout`. Он завершает зависший поток, но позволяет потоку с продолжающейся передачей данных работать дольше `backendRequestTimeout`.

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    timeout:
      requestTimeout: 1s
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
    timeout:
      requestTimeout: 30s
      responseIdleTimeout: 5s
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
    timeout:
      requestTimeout: 1s
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}

## Тайм-ауты бэкенда {#backend-timeouts}

Помимо тайм-аутов маршрута можно задавать отдельные тайм-ауты в разделе конфигурации бэкенда.

| Тайм-аут         | Описание                                                                                       |
|------------------|---------------------------------------------------------------------------------------------------|
| `requestTimeout` | Время на HTTP-запрос к этому бэкенду, включая получение заголовков и буферизуемого тела ответа. На чтение буфера используется оставшееся время; потоковые тела ответа этим сроком не ограничены. |
| `connectTimeout` | Время от начала TCP-подключения к бэкенду до установления соединения.     |

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8080
    policies:
      http:
        requestTimeout: 1s
      tcp:
        connectTimeout: 10s
```
