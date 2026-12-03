---
title: Базовая аутентификация
weight: 10
description: "Настройте простую аутентификацию по имени пользователя и паролю для маршрутов."
aliases:
  - ../basic-authn/
---

Применяется к: {{< badge content="Слушатель" path="/documentation/configuration/listeners/">}} {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

[Базовая аутентификация](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Authentication#basic_authentication_scheme) предоставляет простой механизм аутентификации по имени пользователя и паролю.

> [!WARNING]
> Базовая аутентификация обычно не рекомендуется для промышленной эксплуатации.
> Как минимум используйте базовую аутентификацию вместе с шифрованием TLS.

Поле **htpasswd** задаёт пары имён пользователей и паролей. См. документацию [htpasswd](https://httpd.apache.org/docs/current/programs/htpasswd.html). Если указать `{file: <path>}`, agentgateway отслеживает файл и перечитывает конфигурацию при изменениях, поэтому пользователей можно добавлять и менять пароли без перезапуска. Для хешей bcrypt используйте стоимость вычисления `14` или ниже. Хеши с большей стоимостью игнорируются.
Необязательное поле **realm** задаёт [имя области аутентификации](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Authentication#www-authenticate_and_proxy-authenticate_headers), которое возвращается при ошибке. Значение по умолчанию — `Restricted`. Если запрос не проходит аутентификацию, ответ `401 Unauthorized` содержит заголовок `WWW-Authenticate: Basic realm="<realm>"`, по которому браузер запрашивает учётные данные.

Записи htpasswd поддерживают следующие форматы хешей. Пароли открытым текстом не поддерживаются.

| Формат хеша | Параметр `htpasswd` | Префикс хеша |
| --- | --- | --- |
| bcrypt | `-B` | `$2y$`, `$2a$` или `$2b$` |
| Apache MD5 | `-m` | `$apr1$` |
| SHA-1 | `-s` | `{SHA}` |
| crypt | `-d` | Нет |

Аутентификация также поддерживает два режима:
* **Strict**: запрос должен содержать действительную пару имени пользователя и пароля.
* **Optional** (по умолчанию): если пара имени пользователя и пароля присутствует, она проверяется.
  *Внимание*: этот режим разрешает запросы без имени пользователя и пароля!

> [!WARNING]
> Agentgateway подставляет переменные окружения во всём файле конфигурации перед его разбором, в том числе в комментариях. В значении `htpasswd`, заданном прямо в файле, пишите каждый символ `$` хеша как `$$`, как в следующих примерах. С одиночным `$` загрузка конфигурации завершается ошибкой отсутствующей переменной окружения. Файл из `htpasswd.file` читается как есть, поэтому экранировать символы `$` в нём не нужно.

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
