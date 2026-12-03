---
title: Авторизация MCP
weight: 30
description: "Задавайте правила авторизации вызовов методов MCP с помощью выражений CEL."
aliases:
  - ../mcp-authz/
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}} {{< badge content="Бэкенд" path="/documentation/configuration/backends/">}} (только MCP-бэкенды)

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

Политика {{< gloss "Authorization (AuthZ)" >}}авторизации{{< /gloss >}} MCP работает аналогично [авторизации HTTP]({{< link-hextra path="/documentation/configuration/security/authorization/http-authz" >}}), но выполняется в контексте запроса MCP.

> [!NOTE]
> {{< reuse "agw-docs/snippets/mcp-policy-note.md" >}}

Политики авторизации MCP действуют на вызовы конкретных методов MCP, например `tools/list` и `tools/call`, а не на HTTP-запрос целиком.

Если инструмент или другой ресурс запрещён, шлюз автоматически исключает его из ответа `list`, скрывая от неавторизованных клиентов.

Применяйте `mcpAuthorization` на уровне маршрута или непосредственно к MCP-бэкенду. Политика бэкенда действует на все его цели MCP. Для разных правил по целям используйте одну политику маршрута с проверкой `mcp.tool.target`, как в разделе [Разные правила для целей](#different-rules-per-target). Другие политики отдельных целей см. в разделе [Политики целей MCP]({{< link-hextra path="/documentation/mcp/mcp-target-policies" >}}).

Правила авторизации MCP можно настроить через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия добавляют ту же политику `mcpAuthorization`, что и пример **Упрощённая конфигурация (MCP)** на вкладке **Файл конфигурации**.

1. Создайте конфигурацию с целью MCP без политики авторизации. Политику вы добавите через веб-интерфейс.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   mcp:
     port: 3000
     targets:
     - name: everything
       stdio:
         cmd: npx
         args: ["@modelcontextprotocol/server-everything"]
   ```
2. Запустите agentgateway с этой конфигурацией.
3. Откройте [http://localhost:15000/ui/mcp/policies](http://localhost:15000/ui/mcp/policies) (**MCP** > **Policies**) и нажмите плитку **MCP authorization**.
4. Добавьте каждое из следующих правил. Для каждого нажмите **Add rule**, оставьте действие **Allow** и замените пример выражения в редакторе.
   1. `mcp.tool.name == "echo"` разрешает всем вызывать `echo`.
   2. `jwt.sub == "test-user" && mcp.tool.name == "add"` разрешает только `test-user` вызывать `add`.
   3. `mcp.tool.name == "printEnv" && jwt.nested.key == "value"` разрешает пользователям с утверждением `nested.key == value` вызывать `printEnv`.

   {{< reuse-image src="img/ui-mcp-policy-authorization.png" srcDark="img/ui-mcp-policy-authorization-dark.png" alt="Панель авторизации MCP с тремя правилами allow для инструментов echo, add и printEnv" >}}

5. Нажмите **Save policy**.

Веб-интерфейс сохраняет правила объектами с ключом `allow`, например `- allow: mcp.tool.name == "echo"`, вместо устаревших строк на вкладке **Файл конфигурации**. Обе формы работают одинаково.

Политику авторизации MCP также можно добавить в **Route policies** маршрута в **Traffic** > **Routes**. Пример **На основе маршрутов** использует встроенный бэкенд `mcp`, который веб-интерфейс редактирует только как YAML. Для этого примера используйте вкладку **Файл конфигурации**.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    mcpAuthorization:
      rules:
      # Allow anyone to call 'echo'
      - 'mcp.tool.name == "echo"'
      # Only the test-user can call 'add'
      - 'jwt.sub == "test-user" && mcp.tool.name == "add"'
      # Any authenticated user with the claim `nested.key == value` can access 'printEnv'
      - 'mcp.tool.name == "printEnv" && jwt.nested.key == "value"'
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
    mcpAuthorization:
      rules:
      # Allow anyone to call 'echo'
      - 'mcp.tool.name == "echo"'
      # Only the test-user can call 'add'
      - 'jwt.sub == "test-user" && mcp.tool.name == "add"'
      # Any authenticated user with the claim `nested.key == value` can access 'printEnv'
      - 'mcp.tool.name == "printEnv" && jwt.nested.key == "value"'
  backends:
  - mcp:
      targets:
      - name: everything
        stdio:
          cmd: npx
          args: ["@modelcontextprotocol/server-everything"]
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

> [!NOTE]
> Проверяйте выражения CEL во встроенной [песочнице CEL]({{< link-hextra path="/reference/cel/playground/" >}}) веб-интерфейса agentgateway перед использованием в конфигурации.

## Правила allow, deny и require {#rule-types}

Каждое правило — выражение CEL с одним из трёх действий. Правило в виде обычной строки означает `allow`.

| Правило | Действие |
|------|--------|
| `allow` | Разрешает запросы, которым соответствует правило. Если в политике есть правила `allow`, запрос, не соответствующий ни одному из них, отклоняется. |
| `deny` | Отклоняет запросы, которым соответствует правило, даже если они разрешены правилом `allow`. |
| `require` | Должно быть истинным для каждого запроса. Если правило `require` ложно, запрос отклоняется независимо от правил `allow`. |

Запрещённые инструменты, промпты и ресурсы исключаются из ответов `tools/list`, `prompts/list` и `resources/list`. При обращении к запрещённому объекту шлюз отвечает так, как если бы объекта не существовало, с ошибкой JSON-RPC `-32602`.

Правила могут проверять ресурсы и инструменты. URI ресурса хранится в `mcp.resource.name`. Следующая политика разрешает все инструменты и ресурсы, кроме инструмента `get-env` и одного документа. Политика также принимает запросы только от клиентов, отправляющих заголовок `x-client: trusted`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    mcpAuthorization:
      rules:
      # Allow every tool, prompt, and resource...
      - allow: 'true'
      # ...except the get-env tool, which returns the server's environment variables
      - deny: 'mcp.tool.name == "get-env"'
      # ...and one document
      - deny: 'has(mcp.resource) && mcp.resource.name == "demo://resource/static/document/architecture.md"'
      # Every request must come from a client that sends x-client: trusted
      - require: 'request.headers["x-client"] == "trusted"'
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```

С этой политикой клиент с заголовком `x-client: trusted` видит все инструменты, кроме `get-env`, и все документы, кроме `architecture.md`. Вызов `get-env` или чтение `architecture.md` завершается ошибкой `-32602`. Клиент без заголовка получает пустой список инструментов.

Правило `deny` не отклоняет запросы, если его выражение не удаётся вычислить. Например, `mcp.tool.name` не задано в запросе ресурса, поэтому правило для `get-env` не отклоняет запросы ресурсов. Добавьте проверку `has(...)` к правилу `deny`, как в правиле для ресурса в примере, или используйте правила `allow` и `require`.

## Ролевой доступ с утверждениями JWT {#role-based-access-with-jwt-claims}

При сочетании авторизации MCP с [аутентификацией MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}}) правила могут ссылаться на утверждения JWT. Следующая конфигурация ограничивает инструменты по удостоверению и роли аутентифицированного пользователя:

- Политика аутентификации MCP проверяет JWT через локальный сервер авторизации на порту 9000.
- Любой аутентифицированный пользователь может вызвать `echo`.
- Только `test-user` может вызвать `add`.
- Только пользователи с вложенным утверждением `nested.key == "value"` могут вызвать `printEnv`.

{{< tabs >}}
{{% tab name="UI" %}}
1. Запустите agentgateway с конфигурацией цели MCP без политик. Политики вы добавите через веб-интерфейс.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   mcp:
     port: 3000
     targets:
     - name: everything
       stdio:
         cmd: npx
         args: ["@modelcontextprotocol/server-everything"]
   ```
2. Откройте [http://localhost:15000/ui/mcp/policies](http://localhost:15000/ui/mcp/policies) (**MCP** > **Policies**) и нажмите плитку **MCP authentication**.
   1. В разделе **Signing keys** выберите **Remote URL** и введите `http://localhost:9000/.well-known/jwks.json` в **JWKS URL**.
   2. Введите `http://localhost:9000` в **Issuer**.
   3. В **Audiences** введите `http://localhost:3000/mcp` и нажмите **Add**.
   4. В **Resource metadata YAML** введите следующий YAML.
      ```yaml
      resource: http://localhost:3000/mcp
      scopesSupported:
      - read:all
      bearerMethodsSupported:
      - header
      ```
   5. Нажмите **Save policy**. Сервер авторизации должен работать: agentgateway загружает JWKS при загрузке политики.
3. Нажмите плитку **MCP authorization** и добавьте следующие правила. Для каждого нажмите **Add rule**, оставьте **Allow** и замените пример выражения в редакторе.
   1. `mcp.tool.name == "echo"`
   2. `jwt.sub == "test-user" && mcp.tool.name == "add"`
   3. `mcp.tool.name == "printEnv" && jwt.nested.key == "value"`
4. Нажмите **Save policy**.

Подробнее о форме аутентификации см. [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    mcpAuthentication:
      issuer: http://localhost:9000
      audiences:
      - http://localhost:3000/mcp
      jwks:
        url: http://localhost:9000/.well-known/jwks.json
      resourceMetadata:
        resource: http://localhost:3000/mcp
        scopesSupported:
        - read:all
        bearerMethodsSupported:
        - header
    mcpAuthorization:
      rules:
      # Any authenticated user can call 'echo'
      - 'mcp.tool.name == "echo"'
      # Only the test-user can call 'add'
      - 'jwt.sub == "test-user" && mcp.tool.name == "add"'
      # Claim-based access for 'printEnv'
      - 'mcp.tool.name == "printEnv" && jwt.nested.key == "value"'
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{% /tab %}}
{{< /tabs >}}

## Разные правила для целей {#different-rules-per-target}

При объединении нескольких MCP-серверов за одним слушателем agentgateway задавайте отдельные правила для каждой цели через `mcp.tool.target` в одной политике. В следующей конфигурации:

- Любой пользователь может обращаться к инструментам цели `public-tools`.
- Только пользователи с `admin` в утверждении JWT `roles` могут обращаться к инструментам цели `admin-tools`.
- JWT проверяется через локальный сервер авторизации на порту 9000.

> [!NOTE]
> Правила целей фильтруют инструменты после ответа каждой цели. Agentgateway всё ещё инициализирует `admin-tools` и получает её список для клиентов без роли администратора. Добавьте [условие цели]({{< link-hextra path="/integrations/mcp/servers/virtual/#target-conditions" >}}) для её исключения для этих клиентов. Сравнение вариантов см. в разделе [О защитных правилах MCP]({{< link-hextra path="/documentation/mcp/guardrails/about" >}}).

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    cors:
      allowOrigins: ["*"]
      allowHeaders:
      - mcp-protocol-version
      - content-type
      - cache-control
    mcpAuthentication:
      mode: optional
      issuer: http://localhost:9000
      audiences:
      - http://localhost:3000/mcp
      jwks:
        url: http://localhost:9000/.well-known/jwks.json
      resourceMetadata:
        resource: http://localhost:3000/mcp
        scopesSupported:
        - read:all
        bearerMethodsSupported:
        - header
    mcpAuthorization:
      rules:
      # Allow anyone to access tools on the public-tools target
      - 'mcp.tool.target == "public-tools"'
      # Only authenticated admins can access tools on the admin-tools target
      - 'mcp.tool.target == "admin-tools" && has(jwt.sub) && "admin" in jwt.roles'
  targets:
  - name: public-tools
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
  - name: admin-tools
    stdio:
      cmd: npx
      args: ["@mycompany/admin-server"]
```

## Переменные CEL {#cel-variables}

В правилах авторизации доступны следующие переменные CEL для MCP:

| Переменная | Тип | Доступность | Описание |
|----------|------|-------------|-------------|
| `mcp.tool.name` | `string` | Во время запроса | Имя вызываемого инструмента. |
| `mcp.tool.target` | `string` | Во время запроса | Целевой бэкенд, обрабатывающий вызов инструмента. |
| `mcp.tool.arguments` | `map` | После запроса | Аргументы JSON вызова инструмента (не заданы в правилах `mcpAuthorization`). |
| `mcp.tool.result` | `any` | После запроса | Данные результата вызова инструмента (только журналы доступа). |
| `mcp.tool.error` | `any` | После запроса | Данные ошибки вызова инструмента (только журналы доступа). |
| `mcp.prompt.name` | `string` | Во время запроса | Имя запрашиваемого промпта. |
| `mcp.resource.name` | `string` | При обработке запроса | URI запрашиваемого ресурса, например `demo://resource/static/document/features.md`. На бэкенде с несколькими целями используется URI, указанный целью, без префикса цели. |
| `mcp.methodName` | `string` | Во время запроса | Имя метода MCP JSON-RPC, например `tools/call` или `tools/list`. |
| `mcp.sessionId` | `string` | После запроса | Идентификатор сеанса MCP. |

Переменные времени запроса доступны при авторизации и в правилах `mcpAuthorization`. Переменные после запроса доступны выражениям CEL журналов доступа. Политики HTTP маршрута, например `authorization` и `localRateLimit`, также могут читать `mcp.sessionId` и `mcp.tool.arguments` при поступлении запроса. Подробнее см. [Справочник переменных CEL]({{< link-hextra path="/reference/cel/variables" >}}).

Если также настроена [аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}}), правилам доступны утверждения проверенного JWT:

| Переменная | Тип | Доступность | Описание |
|----------|------|-------------|-------------|
| `jwt.sub` | `string` | Во время запроса | Утверждение `sub` (субъект) JWT. |
| `jwt.<claim>` | `any` | Во время запроса | Любое верхнеуровневое или вложенное утверждение JWT, например `jwt.roles` или `jwt.nested.key`. |
| `has(jwt.<claim>)` | `bool` | Во время запроса | Наличие утверждения JWT. |

### Аргументы инструментов недоступны при авторизации {#tool-arguments-are-not-available-during-authorization}

При выполнении правил `mcpAuthorization` значение `mcp.tool.arguments` не задано, поэтому правила не могут к нему обращаться. Принимайте решения об авторизации по `mcp.tool.name` и `mcp.tool.target`. Чтобы разрешить или отклонить вызов по его аргументам, используйте один из следующих вариантов.

* **Рекомендуется:** используйте обработчик `mcpGuardrails` с `kind: expression`. Условие читает `mcp.params.arguments`. При отклонении возвращается результат инструмента MCP с `isError: true`, поэтому клиент MCP показывает ошибку инструмента. См. [«Настройка защитных проверок CEL»]({{< link-hextra path="/documentation/mcp/guardrails/cel" >}}).
* Используйте политику маршрута `authorization`, которая может читать `mcp.tool.arguments`. При отклонении возвращается ответ HTTP `403` вместо результата инструмента MCP.

Для просмотра аргументов используйте политику журналов доступа, вычисляемую после запроса:

```yaml
frontendPolicies:
  accessLog:
    add:
      tool_args: 'mcp.tool.arguments'
```

Полный пример см. в разделе [Наблюдаемость MCP]({{< link-hextra path="/documentation/mcp/mcp-observability" >}}), а дополнительные переменные — в [справочнике CEL]({{< link-hextra path="/reference/cel/" >}}).
