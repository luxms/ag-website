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

Все части перенаправления необязательны. Части URL запроса, для которых не задана замена, сохраняются.

| Настройка | Описание |
| --- | --- |
| `scheme` | Заменяет схему. Если задать `http` или `https` без `authority`, перенаправление убирает порт запроса. Клиент использует порт новой схемы по умолчанию. |
| `authority.full` | Заменяет хост и порт. |
| `authority.host` | Заменяет хост. Порт сохраняется, если не задано `scheme` и порт не является портом схемы по умолчанию. |
| `authority: auto` | Сохраняет хост и порт запроса даже при заданном `scheme`. Например, с `scheme: https` запрос к `http://localhost:3000/a` перенаправляется на `https://localhost:3000/a`. |
| `authority: none` | То же, что отсутствие `authority`. |
| `authority.port` | Заменяет порт. Если это порт схемы по умолчанию, например `443` для `https`, заголовок `location` не содержит порта. |
| `path.full` | Заменяет путь и сохраняет строку запроса. |
| `path.prefix` | Заменяет часть пути, совпавшую с `pathPrefix` маршрута. Остаток пути и строка запроса не меняются. Используйте это поле, только если все условия маршрута имеют тип `pathPrefix`. При условии `exact` или `regex` загрузка конфигурации завершается ошибкой `path prefix rewrite requires every match to be a path prefix match`. |
| `status` | Код ответа перенаправления. По умолчанию `302`. |

В таблице показан заголовок `location` для нескольких настроек перенаправления.

| Запрос | Условия маршрута и настройки перенаправления | Заголовок `location` |
| --- | --- | --- |
| `http://localhost:3000/old-host/a?x=1` | `authority.host: example.com` | `http://example.com:3000/old-host/a?x=1` |
| `http://localhost:3000/v1/users?x=1` | Условие `pathPrefix: /v1`, настройка `path.prefix: /v2` | `http://localhost:3000/v2/users?x=1` |
| `http://localhost:3000/secure/a` | `scheme: https` | `https://localhost/secure/a` |
