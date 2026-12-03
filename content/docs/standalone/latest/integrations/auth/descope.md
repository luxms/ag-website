---
title: Descope
weight: 40
description: Защитите серверы MCP с помощью Descope в качестве сервера авторизации.
---

[Descope](https://www.descope.com/) — платформа аутентификации и управления пользователями. Agentgateway включает встроенного провайдера аутентификации MCP `descope`, позволяющего использовать [MCP Server](https://docs.descope.com/agentic-identity-hub/core-components/mcp-servers) Descope как сервер авторизации для серверов MCP.

В этом руководстве вы создадите проект и MCP Server в Descope, защитите тестовый сервер MCP провайдером `descope` и убедитесь, что agentgateway отклоняет неаутентифицированные запросы и принимает токены, выданные Descope.

## Зачем нужен провайдер Descope {#why}

Descope публикует ключи подписи на уровне проекта, а не под issuer для агентов, который предоставляет ваш MCP Server, и его конечная точка динамической регистрации клиентов (DCR) находится по отдельному пути управления.

При заданном `provider.descope` agentgateway устраняет эти различия следующим образом:

- Преобразует issuer для агентов вида `https://api.descope.com/v1/apps/agentic/<project-id>/<server-id>` в URL JWKS уровня проекта `https://api.descope.com/<project-id>/.well-known/jwks.json`.
- Предоставляет метаданные сервера авторизации из документа обнаружения OpenID Connect Descope, поскольку Descope не поддерживает формат issuer с путём из [RFC 8414](https://www.rfc-editor.org/rfc/rfc8414.html).
- Проксирует динамическую регистрацию клиентов через шлюз, вычисляя конечную точку управления из issuer для агентов. Вы проверите это на [шаге 3](#verify).

Descope поддерживает индикаторы ресурсов [RFC 8707](https://www.rfc-editor.org/rfc/rfc8707.html), поэтому обходное решение для аудитории не требуется.

Описание полей `mcpAuthentication` см. в разделе [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}}).

## Перед началом работы {#before-you-begin}

1. [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}).
2. Установите [Node.js](https://nodejs.org/), чтобы `npx` мог запустить тестовый сервер MCP.
3. Убедитесь, что у вас есть доступ к [Descope Console](https://app.descope.com/) и разрешение на создание MCP Server и Client.

## Шаг 1: Настройте Descope {#register}

Создайте проект и MCP Server в Descope, затем соберите значения, необходимые agentgateway.

1. Создайте проект в [Descope Console](https://app.descope.com/) и запишите **Project ID** из **Project Settings**. Идентификатор проекта присутствует и в URL issuer, и в URL JWKS.

2. Создайте [MCP Server](https://docs.descope.com/agentic-identity-hub/core-components/mcp-servers), представляющий ваш шлюз MCP. Задайте **MCP Server URL** равным публичному URL, предоставляемому agentgateway, обычно оканчивающемуся на `/mcp`. В этом руководстве используйте `http://localhost:3000/mcp`. Определите области доступа, проверяемые сервером, например `read:all`.

   MCP Server включает встроенный [User Consent Flow](https://docs.descope.com/agentic-identity-hub/core-components/mcp-servers/settings#user-consent-flow) для интерактивного доступа, делегированного пользователем. Настройте его в **Server Settings**, если нужен другой процесс входа или предоставления согласия.

3. Скопируйте **Issuer URL** и **Token Endpoint** из раздела **Connection Information** MCP Server.

4. Создайте [Client](https://docs.descope.com/agentic-identity-hub/core-components/clients#creating-a-client) и запишите сгенерированный **Client ID**. Включите для него [тип предоставления **Client Credentials**](https://docs.descope.com/agentic-identity-hub/core-components/clients#client-credentials) и запишите **Client Secret**. Вы используете этот Client для запроса токена из командной строки на [шаге 4](#token), что позволяет выполнять проверки скриптами.

5. Назначьте Client роль `Tenant Admin`. Вы используете её на [шаге 5](#authorization).

6. Сохраните значения для дальнейших шагов руководства.

   ```sh
   export DESCOPE_PROJECT_ID='<your-project-id>'
   export DESCOPE_SERVER_ID='<your-mcp-server-id>'
   export DESCOPE_ISSUER="https://api.descope.com/v1/apps/agentic/${DESCOPE_PROJECT_ID}/${DESCOPE_SERVER_ID}"
   export DESCOPE_TOKEN_ENDPOINT='<your-token-endpoint>'
   export DESCOPE_CLIENT_ID='<your-client-id>'
   export DESCOPE_CLIENT_SECRET='<your-client-secret>'
   export DESCOPE_MCP_URL='http://localhost:3000/mcp'
   ```

   | Переменная | Где найти |
   | -------- | ---------------- |
   | `DESCOPE_PROJECT_ID` | **Project Settings** в Descope Console. |
   | `DESCOPE_SERVER_ID` | Последний сегмент пути **Issuer URL** в **Connection Information**. |
   | `DESCOPE_ISSUER` | Выводится из двух идентификаторов. Должен совпадать с **Issuer URL** в **Connection Information**. |
   | `DESCOPE_TOKEN_ENDPOINT` | **Connection Information** вашего MCP Server. |
   | `DESCOPE_CLIENT_ID` и `DESCOPE_CLIENT_SECRET` | Client, созданный на шаге 4. |
   | `DESCOPE_MCP_URL` | URL вашего MCP Server. Токены содержат его в утверждении `aud`, поэтому он должен совпадать со значением, заданным на шаге 2. |

   Agentgateway подставляет значения ссылок `${...}` при загрузке файла конфигурации, поэтому те же переменные заполнят и `config.yaml`, который вы создадите далее. Если переменная не задана, agentgateway завершается с сообщением `environment variable not found`, а не запускается с неработоспособной конфигурацией.

## Шаг 2: Настройте и запустите agentgateway {#configure}

1. Создайте файл `config.yaml`, предоставляющий тестовый сервер MCP на порту 3000 и защищающий его провайдером `descope`.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   mcp:
     port: 3000
     policies:
       cors:
         allowOrigins: ["*"]
         allowHeaders: ["*"]
         exposeHeaders: ["Mcp-Session-Id"]
       mcpAuthentication:
         mode: strict
         issuer: ${DESCOPE_ISSUER}
         audiences:
         - ${DESCOPE_MCP_URL}
         provider:
           descope: {}
         clientId: ${DESCOPE_CLIENT_ID}
         resourceMetadata:
           resource: ${DESCOPE_MCP_URL}
           scopesSupported:
             - read:all
           bearerMethodsSupported:
             - header
     targets:
       - name: everything
         stdio:
           cmd: npx
           args: ["@modelcontextprotocol/server-everything"]
   ```

   {{< reuse "agw-docs/snippets/review-table.md" >}}

   | Настройка | Описание |
   | ------- | ----------- |
   | `issuer` | Полный URL issuer из раздела **Connection Information** вашего MCP Server. Issuer для агентов Descope имеет вид `https://api.descope.com/v1/apps/agentic/<project-id>/<server-id>`. |
   | `audiences` | Публичный URL сервера MCP. Значение должно совпадать с утверждением `aud` в токенах Descope, равным URL ресурса сервера MCP. |
   | `provider.descope` | Включает специальное поведение Descope, описанное в разделе [Зачем нужен провайдер Descope](#why). Не принимает полей. |
   | `clientId` | Идентификатор предварительно зарегистрированного [Client](https://docs.descope.com/agentic-identity-hub/core-components/clients). Конечная точка динамической регистрации Descope требует ключ управления, которого нет у клиентов MCP, поэтому agentgateway отвечает на запросы регистрации данными этого предварительно зарегистрированного клиента. Чтобы клиенты могли регистрироваться динамически через Descope, не задавайте `clientId` и вместо этого используйте [CIMD](https://docs.descope.com/agentic-identity-hub/core-components/mcp-servers/registration-methods#client-id-metadata-documents-cimd). |
   | `resourceMetadata` | Метаданные защищённого ресурса, предоставляемые agentgateway клиентам MCP; вы проверите их на [шаге 3](#verify). |
   | `jwks` | Необязательно. Поскольку задан `provider.descope`, agentgateway преобразует issuer для агентов в URL JWKS уровня проекта. Для получения ключей из другого места задайте `jwks` явно, переопределив вычисленный URL. |

2. Запустите agentgateway.

   ```sh
   agentgateway -f config.yaml
   ```

   Пример вывода:

   ```
   info  state_manager  loaded config from File("config.yaml")
   info  app            serving UI at http://localhost:15000/ui
   info  proxy::gateway started bind  bind="bind/3000"
   ```

## Шаг 3: Проверьте отклонение неаутентифицированных запросов {#verify}

Agentgateway работает на переднем плане, поэтому выполните следующие команды в другом терминале.

1. Отправьте запрос MCP `initialize` без токена.

   ```sh
   curl -i -X POST http://localhost:3000/mcp \
     -H 'content-type: application/json' \
     -H 'accept: application/json, text/event-stream' \
     -d '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}},"id":1}'
   ```

   Agentgateway возвращает `401` с заголовком `WWW-Authenticate`, который указывает клиентам MCP на метаданные защищённого ресурса.

   ```
   HTTP/1.1 401 Unauthorized
   www-authenticate: Bearer resource_metadata="http://localhost:3000/.well-known/oauth-protected-resource/mcp"

   {"error":"unauthorized","error_description":"JWT token required"}
   ```

2. Перейдите по этому указателю, чтобы увидеть метаданные, предоставляемые шлюзом.

   ```sh
   curl -s http://localhost:3000/.well-known/oauth-protected-resource/mcp
   ```

   Пример вывода:

   ```json
   {"resource":"http://localhost:3000/mcp","authorization_servers":["http://localhost:3000/mcp"],"mcp_protocol_version":"2025-06-18","resource_type":"mcp-server","bearer_methods_supported":["header"],"scopes_supported":["read:all"]}
   ```

3. Убедитесь, что agentgateway сообщает собственную конечную точку регистрации вместо пути управления Descope.

   ```sh
   curl -s http://localhost:3000/.well-known/oauth-authorization-server
   ```

   `registration_endpoint` указывает обратно на шлюз, а остальные конечные точки — на Descope.

   ```json
   ...
   "registration_endpoint": "http://localhost:3000/.well-known/oauth-authorization-server/client-registration",
   "token_endpoint": "https://api.descope.com/oauth2/v1/apps/token",
   ```

4. Зарегистрируйте клиента через эту конечную точку. Поскольку задан `clientId`, agentgateway отвечает данными предварительно зарегистрированного Client вместо вызова API управления Descope, для которого требовался бы ключ управления, отсутствующий у клиентов MCP.

   ```sh
   curl -s -X POST http://localhost:3000/.well-known/oauth-authorization-server/client-registration \
     -H 'content-type: application/json' \
     -d '{"client_name":"mcp-inspector","redirect_uris":["http://localhost:6274/oauth/callback"],"grant_types":["authorization_code"],"response_types":["code"],"token_endpoint_auth_method":"none"}'
   ```

   Ответ содержит `clientId` из вашей конфигурации.

   ```json
   ...
   "client_id":"<your-client-id>","token_endpoint_auth_method":"none"
   ```

## Шаг 4: Вызовите сервер MCP с токеном {#token}

Способ получения токена клиентом зависит от того, действует ли он от имени пользователя или от собственного имени.

Интерактивные клиенты MCP, такие как Claude или Cursor, выполняют это автоматически с помощью потока authorization code OAuth 2.1 и PKCE. Клиент обнаруживает конечные точки OAuth вашего MCP Server, регистрируется через CIMD или DCR и перенаправляет пользователя в User Consent Flow Descope для подтверждения областей доступа. Ручной запрос токена не требуется.

Для серверных агентов, скриптов или проверки без интерактивного клиента обменяйте учётные данные Client напрямую на токен с помощью [потока client credentials](https://docs.descope.com/agentic-identity-hub/auth-patterns#autonomous-access).

1. Запросите токен. Параметр `resource` — индикатор ресурса [RFC 8707](https://www.rfc-editor.org/rfc/rfc8707.html) в Descope, который задаёт сервер MCP в утверждении `aud` токена.

   ```sh
   export TOKEN="$(curl -s -X POST "${DESCOPE_TOKEN_ENDPOINT}" \
     -H 'content-type: application/x-www-form-urlencoded' \
     -d grant_type=client_credentials \
     -d "client_id=${DESCOPE_CLIENT_ID}" \
     -d "client_secret=${DESCOPE_CLIENT_SECRET}" \
     -d "scope=openid read:all" \
     -d "resource=${DESCOPE_MCP_URL}" \
     | jq -r .access_token)"
   ```

2. Отправьте токен как токен Bearer.

   ```sh
   curl -i -X POST http://localhost:3000/mcp \
     -H "authorization: Bearer ${TOKEN}" \
     -H 'content-type: application/json' \
     -H 'accept: application/json, text/event-stream' \
     -d '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}},"id":1}'
   ```

   Agentgateway определяет URL JWKS уровня проекта по issuer для агентов, проверяет токен и возвращает ответ сервера MCP.

   ```
   HTTP/1.1 200 OK
   content-type: text/event-stream
   mcp-session-id: 0511047b-3f97-4dcf-9fec-4457b4c3c229

   event: message
   data: {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2024-11-05", ... ,"serverInfo":{"name":"mcp-servers/everything","title":"Everything Reference Server","version":"2.0.0"}}}
   ```

## Шаг 5: Ограничьте доступ по роли {#authorization}

Поскольку аутентификация MCP выполняется на уровне маршрута, вы можете использовать утверждения проверенного токена Descope в политике [авторизации]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}}).

1. Добавьте в `config.yaml` политику `authorization` рядом с `mcpAuthentication`, требующую роль `Tenant Admin`.

   ```yaml
     policies:
       mcpAuthentication:
         mode: strict
         issuer: ${DESCOPE_ISSUER}
         audiences:
         - ${DESCOPE_MCP_URL}
         provider:
           descope: {}
         clientId: ${DESCOPE_CLIENT_ID}
         resourceMetadata:
           resource: ${DESCOPE_MCP_URL}
           scopesSupported:
             - read:all
           bearerMethodsSupported:
             - header
       authorization:
         rules:
         # Check for a specific Descope role
         - '"Tenant Admin" in jwt.roles'
   ```

   > [!NOTE]
   > Расположение утверждения ролей зависит от [Authorization Claims Configuration](https://docs.descope.com/management/token/jwt-templates#authorization-claims-configuration). В стандартном JWT Descope роли находятся в `jwt.tenants["<YOUR TENANT ID>"].roles`. В формате утверждений No Tenant Reference роли находятся в `jwt.roles`, что и использует это правило.

2. Перезапустите agentgateway для применения политики. Поскольку Client имеет роль `Tenant Admin`, запрос из [шага 4](#token) по-прежнему проходит успешно.

   ```sh
   agentgateway -f config.yaml
   ```

3. Чтобы убедиться в применении правила, создайте ещё один Client в Descope без роли `Tenant Admin`. Сохраните его учётные данные.

   ```sh
   export DESCOPE_UNAUTHORIZED_CLIENT_ID='<second-client-id>'
   export DESCOPE_UNAUTHORIZED_CLIENT_SECRET='<second-client-secret>'
   ```

4. Запросите токен с помощью этого Client и повторите запрос.

   ```sh
   export NO_ROLE_TOKEN="$(curl -s -X POST "${DESCOPE_TOKEN_ENDPOINT}" \
     -H 'content-type: application/x-www-form-urlencoded' \
     -d grant_type=client_credentials \
     -d "client_id=${DESCOPE_UNAUTHORIZED_CLIENT_ID}" \
     -d "client_secret=${DESCOPE_UNAUTHORIZED_CLIENT_SECRET}" \
     -d "scope=openid read:all" \
     -d "resource=${DESCOPE_MCP_URL}" \
     | jq -r .access_token)"

   curl -s -o /dev/null -w '%{http_code}\n' -X POST http://localhost:3000/mcp \
     -H "authorization: Bearer ${NO_ROLE_TOKEN}" \
     -H 'content-type: application/json' \
     -H 'accept: application/json, text/event-stream' \
     -d '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}},"id":1}'
   ```

   Токен действителен, поэтому аутентификация проходит успешно, но правило авторизации отклоняет запрос с кодом `403`.

   ```
   403
   ```

## Подключение клиента MCP {#connect}

Направьте клиент MCP на конечную точку MCP шлюза, `http://localhost:3000/mcp`. Клиент обнаружит сервер авторизации через шлюз, зарегистрируется с предварительно зарегистрированным клиентом из `clientId`, как вы проверили на [шаге 3](#verify), и перенаправит пользователя в Descope для входа и предоставления согласия.

## Дополнительные сведения {#learn-more}

- [Серверы MCP Descope](https://docs.descope.com/agentic-identity-hub/core-components/mcp-servers)
- [Клиенты Descope](https://docs.descope.com/agentic-identity-hub/core-components/clients)
- [Авторизация MCP в Descope](https://docs.descope.com/mcp)
- [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}})
- [Авторизация MCP]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}})
