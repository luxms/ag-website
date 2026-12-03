---
title: Auth0
weight: 30
description: Защитите серверы MCP с помощью Auth0 в качестве сервера авторизации.
---

[Auth0](https://auth0.com/) — платформа управления удостоверениями, предоставляющая службы аутентификации и авторизации. Agentgateway включает встроенного провайдера аутентификации MCP `auth0`, позволяющего использовать Auth0 как сервер авторизации для серверов MCP.

В этом руководстве вы создадите API и приложения в Auth0, защитите тестовый сервер MCP провайдером `auth0` и убедитесь, что agentgateway отклоняет неаутентифицированные запросы и принимает токены, выданные Auth0.

## Зачем нужен провайдер Auth0 {#why}

Клиенты MCP следуют [спецификации авторизации MCP](https://modelcontextprotocol.io/specification/draft/basic/authorization), которая опирается на поведение OAuth, реализованное в Auth0 иначе. Auth0 не поддерживает индикаторы ресурсов [RFC 8707](https://www.rfc-editor.org/rfc/rfc8707.html), с помощью которых клиенты MCP запрашивают токен для определённого ресурса. Вместо этого Auth0 ожидает собственный [параметр `audience`](https://auth0.com/docs/secure/tokens/access-tokens/get-access-tokens). Без обходного решения Auth0 выдаёт непрозрачный токен доступа, который agentgateway не может проверить как JWT.

При заданном `provider.auth0` agentgateway устраняет это различие следующим образом:

- Добавляет первую настроенную аудиторию в конечную точку авторизации Auth0 как параметр запроса `audience`, чтобы Auth0 выдавал JWT для вашего API, а не непрозрачный токен. Вы проверите это на [шаге 3](#verify).
- Получает ключи из `{issuer}/.well-known/jwks.json`, предварительно удалив завершающую косую черту из значения issuer.

Описание полей `mcpAuthentication` см. в разделе [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}}).

## Перед началом работы {#before-you-begin}

1. [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}).
2. Установите [Node.js](https://nodejs.org/), чтобы `npx` мог запустить тестовый сервер MCP.
3. Убедитесь, что у вас есть доступ к [тенанту Auth0](https://auth0.com/docs/get-started/auth0-overview/create-tenants) и разрешение на создание в нём API и приложений. Достаточно бесплатного тенанта.

## Шаг 1: Настройте Auth0 {#register}

Создайте API и приложения, используемые клиентами, затем соберите значения, необходимые agentgateway.

1. В Auth0 Dashboard перейдите в **Applications > APIs** и нажмите **Create API**. Введите имя, например `agentgateway API`, и задайте **Identifier** равным URL ресурса, запрашиваемого клиентами MCP, например `https://api.example.com`. Этот идентификатор становится утверждением `aud` в токенах, выдаваемых Auth0.

2. На вкладке **Settings** API включите **Add Permissions in the Access Token**. Затем на вкладке **Permissions** определите разрешения, проверяемые сервером MCP, например `read:tools`. Вы используете это разрешение на [шаге 5](#authorization).

3. Перейдите в **Applications > Applications** и нажмите **Create Application**. Выберите **Native** для локальных клиентов MCP или **Single Page Application** для браузерных клиентов. Оба варианта — публичные клиенты с PKCE, что и требуется клиентам MCP. На вкладке **Settings** приложения в разделе **Application URIs** добавьте URL обратных вызовов клиентов MCP, которые планируете подключить.

4. Создайте второе приложение типа **Machine to Machine**, разрешите ему доступ к созданному API и предоставьте разрешение `read:tools`. Вы используете это приложение для запроса токена из командной строки на [шаге 4](#token), что позволяет выполнять проверки скриптами. Запишите его **Client ID** и **Client Secret**.

5. Сохраните значения для дальнейших шагов руководства.

   ```sh
   export AUTH0_TENANT_URL='https://your-tenant.us.auth0.com'
   export AUTH0_ISSUER="${AUTH0_TENANT_URL}/"
   export AUTH0_AUDIENCE='https://api.example.com'
   export AUTH0_CLIENT_ID='<your-m2m-client-id>'
   export AUTH0_CLIENT_SECRET='<your-m2m-client-secret>'
   ```

   | Переменная | Где найти |
   | -------- | ---------------- |
   | `AUTH0_TENANT_URL` | URL тенанта, включая `https://` и без завершающей косой черты. Это **Domain** на вкладке **Settings** любого приложения с префиксом `https://`. |
   | `AUTH0_ISSUER` | Выводится из URL тенанта. Auth0 создаёт утверждение `iss` с завершающей косой чертой, поэтому это значение сохраняет её. |
   | `AUTH0_AUDIENCE` | **Identifier** API, созданного на шаге 1. |
   | `AUTH0_CLIENT_ID` и `AUTH0_CLIENT_SECRET` | Вкладка **Settings** приложения machine-to-machine из шага 4. |

   Agentgateway подставляет значения ссылок `${...}` при загрузке файла конфигурации, поэтому те же переменные заполнят и `config.yaml`, который вы создадите далее. Если переменная не задана, agentgateway завершается с сообщением `environment variable not found`, а не запускается с неработоспособной конфигурацией.

## Шаг 2: Настройте и запустите agentgateway {#configure}

1. Создайте файл `config.yaml`, предоставляющий тестовый сервер MCP на порту 3000 и защищающий его провайдером `auth0`.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
   routes:
   - backends:
     - mcp:
         targets:
         - name: everything
           stdio:
             cmd: npx
             args: ["@modelcontextprotocol/server-everything"]
     policies:
       mcpAuthentication:
         mode: strict
         issuer: ${AUTH0_ISSUER}
         audiences:
         - ${AUTH0_AUDIENCE}
         provider:
           auth0: {}
         resourceMetadata:
           resource: http://localhost:3000/mcp
           scopesSupported:
           - read:tools
           bearerMethodsSupported:
           - header
   ```

   {{< reuse "agw-docs/snippets/review-table.md" >}}

   | Настройка | Описание |
   | ------- | ----------- |
   | `issuer` | Домен тенанта Auth0, включая завершающую косую черту. Auth0 создаёт утверждение `iss` с завершающей косой чертой, и это значение должно ему соответствовать. |
   | `audiences` | **Identifier** вашего API Auth0. Первая запись — значение, которое agentgateway отправляет в Auth0 как параметр запроса `audience`, поэтому укажите идентификатор своего API первым. |
   | `provider.auth0` | Включает специальное поведение Auth0, описанное в разделе [Зачем нужен провайдер Auth0](#why). Не принимает полей. |
   | `resourceMetadata` | Метаданные защищённого ресурса, предоставляемые agentgateway клиентам MCP; вы проверите их на [шаге 3](#verify). |
   | `jwks` | Необязательно. Поскольку задан `provider.auth0`, вычисленный URL JWKS использует значение issuer без завершающей косой черты. Для получения ключей из другого места, например локального файла или внутреннего зеркала, задайте `jwks` явно, переопределив вычисленный URL. |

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
   {"resource":"http://localhost:3000/mcp","authorization_servers":["http://localhost:3000/mcp"],"mcp_protocol_version":"2025-06-18","resource_type":"mcp-server","bearer_methods_supported":["header"],"scopes_supported":["read:tools"]}
   ```

3. Убедитесь, что agentgateway добавляет вашу аудиторию в конечную точку авторизации Auth0.

   ```sh
   curl -s http://localhost:3000/.well-known/oauth-authorization-server
   ```

   `authorization_endpoint` содержит параметр запроса `audience`, которого нет в собственном документе обнаружения Auth0.

   ```json
   ...
   "authorization_endpoint": "https://your-tenant.us.auth0.com/authorize?audience=https://api.example.com",
   "token_endpoint": "https://your-tenant.us.auth0.com/oauth/token",
   ```

## Шаг 4: Вызовите сервер MCP с токеном {#token}

Клиенты MCP самостоятельно выполняют поток OAuth. Чтобы получить токен вручную, используйте поток client credentials с приложением machine-to-machine из [шага 1](#register).

1. Запросите токен у своего тенанта. Именно параметр `audience` заставляет Auth0 вернуть JWT для вашего API вместо непрозрачного токена.

   ```sh
   export TOKEN="$(curl -s -X POST "${AUTH0_TENANT_URL}/oauth/token" \
     -d grant_type=client_credentials \
     -d "client_id=${AUTH0_CLIENT_ID}" \
     -d "client_secret=${AUTH0_CLIENT_SECRET}" \
     -d "audience=${AUTH0_AUDIENCE}" \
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

   Agentgateway получает ключи Auth0 по вычисленному URL JWKS, проверяет токен и возвращает ответ сервера MCP.

   ```
   HTTP/1.1 200 OK
   content-type: text/event-stream
   mcp-session-id: 0511047b-3f97-4dcf-9fec-4457b4c3c229

   event: message
   data: {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2024-11-05", ... ,"serverInfo":{"name":"mcp-servers/everything","title":"Everything Reference Server","version":"2.0.0"}}}
   ```

   > [!TIP]
   > Поток client credentials используется здесь для удобства. Настоящие клиенты MCP используют поток authorization code с PKCE, о котором шлюз сообщает через метаданные, проверенные на [шаге 3](#verify).

## Шаг 5: Ограничьте доступ по разрешению {#authorization}

Поскольку аутентификация MCP выполняется на уровне маршрута, вы можете использовать утверждения проверенного токена Auth0 в политике [авторизации]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}}). Auth0 помещает разрешения, предоставленные приложению, в утверждение `permissions`, когда для API включён **Add Permissions in the Access Token**, как вы сделали на [шаге 1](#register).

1. Добавьте в `config.yaml` политику `authorization` рядом с `mcpAuthentication`, требующую разрешение `read:tools`.

   ```yaml
     policies:
       mcpAuthentication:
         mode: strict
         issuer: ${AUTH0_ISSUER}
         audiences:
         - ${AUTH0_AUDIENCE}
         provider:
           auth0: {}
         resourceMetadata:
           resource: http://localhost:3000/mcp
           scopesSupported:
           - read:tools
           bearerMethodsSupported:
           - header
       authorization:
         rules:
         # Check for the read:tools permission in the token
         - '"read:tools" in jwt.permissions'
   ```

2. Перезапустите agentgateway для применения политики. Поскольку приложению machine-to-machine предоставлено `read:tools`, запрос из [шага 4](#token) по-прежнему проходит успешно.

   ```sh
   agentgateway -f config.yaml
   ```

3. Чтобы убедиться в применении правила, создайте в Auth0 ещё одно приложение **Machine to Machine**, разрешите ему доступ к своему API, но не предоставляйте разрешение `read:tools`. Сохраните его учётные данные.

   ```sh
   export AUTH0_UNAUTHORIZED_CLIENT_ID='<second-m2m-client-id>'
   export AUTH0_UNAUTHORIZED_CLIENT_SECRET='<second-m2m-client-secret>'
   ```

4. Запросите токен с помощью этого приложения и повторите запрос.

   ```sh
   export NO_PERM_TOKEN="$(curl -s -X POST "${AUTH0_TENANT_URL}/oauth/token" \
     -d grant_type=client_credentials \
     -d "client_id=${AUTH0_UNAUTHORIZED_CLIENT_ID}" \
     -d "client_secret=${AUTH0_UNAUTHORIZED_CLIENT_SECRET}" \
     -d "audience=${AUTH0_AUDIENCE}" \
     | jq -r .access_token)"

   curl -s -o /dev/null -w '%{http_code}\n' -X POST http://localhost:3000/mcp \
     -H "authorization: Bearer ${NO_PERM_TOKEN}" \
     -H 'content-type: application/json' \
     -H 'accept: application/json, text/event-stream' \
     -d '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}},"id":1}'
   ```

   Токен действителен, поэтому аутентификация проходит успешно, но правило авторизации отклоняет запрос с кодом `403`.

   ```
   403
   ```

## Подключение клиента MCP {#connect}

Направьте клиент MCP на конечную точку MCP шлюза, `http://localhost:3000/mcp`. Клиент обнаружит сервер авторизации через шлюз и перенаправит пользователя в Auth0 для входа и предоставления согласия.

## Дополнительные сведения {#learn-more}

- [Документация Auth0](https://auth0.com/docs)
- [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}})
- [Авторизация MCP]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}})
