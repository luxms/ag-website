---
title: Базовая аутентификация
weight: 16
description: "Настройте простую аутентификацию по имени пользователя и паролю для маршрутов."
---

Применяется к: {{< badge content="Слушатель" path="/documentation/configuration/listeners/">}} {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

[Базовая аутентификация](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Authentication#basic_authentication_scheme) предоставляет простой механизм аутентификации по имени пользователя и паролю.

> [!WARNING]
> Базовая аутентификация обычно не рекомендуется для промышленной эксплуатации.
> Как минимум используйте базовую аутентификацию вместе с шифрованием TLS.

Поле **htpasswd** задаёт пары имени пользователя и пароля. См. документацию [htpasswd](https://httpd.apache.org/docs/current/programs/htpasswd.html). Если задать `{file: <path>}`, agentgateway отслеживает файл и перечитывает конфигурацию при его изменении. Это позволяет добавлять пользователей и менять пароли без перезапуска.
Необязательное поле **realm** задаёт [имя области аутентификации](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Authentication#www-authenticate_and_proxy-authenticate_headers) в ответах об ошибках.

Аутентификация также поддерживает два режима:
* **Strict**: запрос должен содержать действительную пару имени пользователя и пароля.
* **Optional** (по умолчанию): если пара имени пользователя и пароля присутствует, она проверяется.
  *Внимание*: этот режим разрешает запросы без имени пользователя и пароля!

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    basicAuth:
      mode: strict
      # Generated with `htpasswd -nb -B user1 agentgateway`
      # You can also use:
      # htpasswd:
      #   file: /path/to/htpasswd
      # With inline configuration, $ must be escaped to $$.
      htpasswd: |
        user1:$$2y$$05$$LMZ.8WGNqvagmtJz2Gw6VuiE6khXc2zc0FDTHrfWJyLT66HM8BMAa
      realm: example.com
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```
{{< /tab >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    basicAuth:
      mode: strict
      # Generated with `htpasswd -nb -B user1 agentgateway`
      # You can also use:
      # htpasswd:
      #   file: /path/to/htpasswd
      # With inline configuration, $ must be escaped to $$.
      htpasswd: |
        user1:$$2y$$05$$LMZ.8WGNqvagmtJz2Gw6VuiE6khXc2zc0FDTHrfWJyLT66HM8BMAa
      realm: example.com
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
    basicAuth:
      mode: strict
      # Generated with `htpasswd -nb -B user1 agentgateway`
      # You can also use:
      # htpasswd:
      #   file: /path/to/htpasswd
      # With inline configuration, $ must be escaped to $$.
      htpasswd: |
        user1:$$2y$$05$$LMZ.8WGNqvagmtJz2Gw6VuiE6khXc2zc0FDTHrfWJyLT66HM8BMAa
      realm: example.com
routes:
- backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}

Теперь добавляйте имя пользователя и пароль при отправке запросов.

```shell
curl http://user1:agentgateway@localhost:3000
```
