---
title: Okta
weight: 50
description: Защитите серверы MCP с помощью Okta в качестве сервера авторизации.
---

[Okta](https://www.okta.com/) — корпоративная платформа управления удостоверениями. Agentgateway включает встроенного провайдера аутентификации MCP `okta`, позволяющего использовать Okta как сервер авторизации для серверов MCP.

В этом руководстве вы создадите сервер авторизации и интеграции приложений в Okta, защитите тестовый сервер MCP провайдером `okta` и убедитесь, что agentgateway отклоняет неаутентифицированные запросы и принимает токены, выданные Okta.

## Зачем нужен провайдер Okta {#why}

Клиенты MCP следуют [спецификации авторизации MCP](https://modelcontextprotocol.io/specification/draft/basic/authorization), которая опирается на поведение OAuth, реализованное в Okta иначе.

При заданном `provider.okta` agentgateway устраняет эти различия следующим образом:

- Предоставляет метаданные сервера авторизации из документа обнаружения OpenID Connect Okta, поскольку Okta не поддерживает формат issuer с путём из [RFC 8414](https://www.rfc-editor.org/rfc/rfc8414.html).
- Добавляет первую настроенную аудиторию в конечную точку авторизации Okta как параметр запроса `audience`, поскольку Okta не поддерживает индикаторы ресурсов [RFC 8707](https://www.rfc-editor.org/rfc/rfc8707.html). Вы проверите это на [шаге 3](#verify).
- Проксирует динамическую регистрацию клиентов через шлюз, поскольку Okta не отправляет заголовки CORS на своей конечной точке регистрации. Конечная точка регистрации Okta задаётся относительно URL организации, а не issuer, поэтому agentgateway переписывает её в `https://<your-org>.okta.com/oauth2/v1/clients`.

> [!IMPORTANT]
> В отличие от других провайдеров, Okta требует явно задать `jwks`. Okta публикует ключи по адресу `{issuer}/v1/keys`, но agentgateway вычисляет `{issuer}/.well-known/jwks.json` для провайдера `okta`, а этот адрес Okta не обслуживает. Если не задать `jwks`, проверка токена завершится сбоем, поскольку agentgateway не сможет получить ключи подписи.

Описание полей `mcpAuthentication` см. в разделе [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}}).

## Перед началом работы {#before-you-begin}

1. [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}).
2. Установите [Node.js](https://nodejs.org/), чтобы `npx` мог запустить тестовый сервер MCP.
3. Убедитесь, что у вас есть доступ к [организации Okta](https://developer.okta.com/signup/) и разрешение на создание сервера авторизации и интеграций приложений в Okta Admin Console. Достаточно бесплатной организации для разработчиков.

## Шаг 1: Настройте Okta {#register}

Создайте сервер авторизации и интеграции приложений, используемые клиентами, затем соберите значения, необходимые agentgateway.

1. В Okta Admin Console перейдите в **Security > API > Authorization Servers**. Используйте встроенный сервер `default` или добавьте отдельный для сервера MCP. Запишите значение **Audience** на вкладке **Settings** сервера.

2. На вкладке **Scopes** сервера авторизации добавьте область доступа, проверяемую сервером MCP, например `agentgateway`.

3. На вкладке **Claims** сервера авторизации добавьте утверждение `groups`, чтобы принадлежность пользователя к группам отражалась в токене доступа. Вы используете его на [шаге 5](#authorization).

4. Перейдите в **Applications > Applications** и нажмите **Create App Integration**. Выберите **OIDC - OpenID Connect**, затем **Native Application** для локальных клиентов MCP или **Single-Page Application** для браузерных клиентов. Оба варианта — публичные клиенты с PKCE, что и требуется клиентам MCP. В **Grant type** выберите **Authorization Code** и **Refresh Token**. В **Sign-in redirect URIs** добавьте URL обратных вызовов клиентов MCP, которые планируете подключить. Назначьте приложение пользователям или группам, которым нужен доступ, затем нажмите **Save**.

5. Создайте вторую интеграцию приложения типа **API Services** и назначьте её группе `AI-Users`. Вы используете это приложение для запроса токена из командной строки на [шаге 4](#token), что позволяет выполнять проверки скриптами. Запишите его **Client ID** и **Client Secret**.

6. Сохраните значения для дальнейших шагов руководства.

   ```sh
   export OKTA_ORG_URL='https://your-org.okta.com'
   export OKTA_ISSUER="${OKTA_ORG_URL}/oauth2/default"
   export OKTA_AUDIENCE='api://agentgateway'
   export OKTA_CLIENT_ID='<your-api-services-client-id>'
   export OKTA_CLIENT_SECRET='<your-api-services-client-secret>'
   ```

   | Переменная | Где найти |
   | -------- | ---------------- |
   | `OKTA_ORG_URL` | URL организации Okta, включая `https://` и без завершающей косой черты. |
   | `OKTA_ISSUER` | URL сервера авторизации. Замените `default`, если создали свой сервер. |
   | `OKTA_AUDIENCE` | **Audience** на вкладке **Settings** сервера авторизации. |
   | `OKTA_CLIENT_ID` и `OKTA_CLIENT_SECRET` | Вкладка **General** приложения API Services из шага 5. |

   Agentgateway подставляет значения ссылок `${...}` при загрузке файла конфигурации, поэтому те же переменные заполнят и `config.yaml`, который вы создадите далее. Если переменная не задана, agentgateway завершается с сообщением `environment variable not found`, а не запускается с неработоспособной конфигурацией.

   > [!TIP]
   > Чтобы проверить issuer и URL JWKS сервера авторизации, откройте документ метаданных по адресу `${OKTA_ISSUER}/.well-known/openid-configuration` и проверьте поля `issuer` и `jwks_uri`.

## Шаг 2: Настройте и запустите agentgateway {#configure}

1. Создайте файл `config.yaml`, предоставляющий тестовый сервер MCP на порту 3000 и защищающий его провайдером `okta`.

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
         issuer: ${OKTA_ISSUER}
         audiences:
         - ${OKTA_AUDIENCE}
         provider:
           okta: {}
         jwks:
           url: ${OKTA_ISSUER}/v1/keys
         resourceMetadata:
           resource: http://localhost:3000/mcp
           scopesSupported:
           - agentgateway
           bearerMethodsSupported:
           - header
   ```

   {{< reuse "agw-docs/snippets/review-table.md" >}}

   | Настройка | Описание |
   | ------- | ----------- |
   | `issuer` | URL сервера авторизации без завершающей косой черты. Значение должно совпадать с утверждением `iss` в токене. |
   | `audiences` | **Audience** сервера авторизации. Первая запись — значение, которое agentgateway отправляет в Okta как параметр запроса `audience`, поэтому укажите его первым. |
   | `provider.okta` | Включает специальное поведение Okta, описанное в разделе [Зачем нужен провайдер Okta](#why). Не принимает полей. |
   | `jwks.url` | Обязательно для Okta. Задайте `{issuer}/v1/keys`, поскольку URL, вычисляемый agentgateway для провайдера `okta`, не соответствует пути, обслуживаемому Okta. |
   | `resourceMetadata` | Метаданные защищённого ресурса, предоставляемые agentgateway клиентам MCP; вы проверите их на [шаге 3](#verify). |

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
   {"resource":"http://localhost:3000/mcp","authorization_servers":["http://localhost:3000/mcp"],"mcp_protocol_version":"2025-06-18","resource_type":"mcp-server","bearer_methods_supported":["header"],"scopes_supported":["agentgateway"]}
   ```

3. Проверьте два изменения, которые провайдер `okta` вносит в метаданные сервера авторизации.

   ```sh
   curl -s http://localhost:3000/.well-known/oauth-authorization-server
   ```

   `authorization_endpoint` содержит параметр запроса `audience`, которого нет в собственном документе обнаружения Okta, а `registration_endpoint` указывает обратно на шлюз, а не на Okta.

   ```json
   ...
   "authorization_endpoint": "https://your-org.okta.com/oauth2/default/v1/authorize?audience=api://agentgateway",
   "registration_endpoint": "http://localhost:3000/.well-known/oauth-authorization-server/client-registration",
   ```

4. Зарегистрируйте клиента через эту конечную точку, чтобы убедиться в работе прокси. Agentgateway пересылает запрос в путь регистрации относительно организации, `${OKTA_ORG_URL}/oauth2/v1/clients`.

   ```sh
   curl -s -X POST http://localhost:3000/.well-known/oauth-authorization-server/client-registration \
     -H 'content-type: application/json' \
     -d '{"client_name":"mcp-inspector","redirect_uris":["http://localhost:6274/oauth/callback"],"grant_types":["authorization_code"],"response_types":["code"],"token_endpoint_auth_method":"none"}'
   ```

   Okta возвращает зарегистрированного клиента, включая сгенерированный `client_id`.

   ```json
   ...
   "client_id":"0oa1b2c3d4e5f6g7h8i9"
   ```

## Шаг 4: Вызовите сервер MCP с токеном {#token}

Клиенты MCP самостоятельно выполняют поток OAuth. Чтобы получить токен вручную, используйте поток client credentials с приложением API Services из [шага 1](#register).

1. Запросите токен у сервера авторизации.

   ```sh
   export TOKEN="$(curl -s -X POST "${OKTA_ISSUER}/v1/token" \
     -H 'content-type: application/x-www-form-urlencoded' \
     -d grant_type=client_credentials \
     -d "client_id=${OKTA_CLIENT_ID}" \
     -d "client_secret=${OKTA_CLIENT_SECRET}" \
     -d "audience=${OKTA_AUDIENCE}" \
     -d scope=agentgateway \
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

   Agentgateway получает ключи Okta по настроенному `jwks.url`, проверяет токен и возвращает ответ сервера MCP.

   ```
   HTTP/1.1 200 OK
   content-type: text/event-stream
   mcp-session-id: 0511047b-3f97-4dcf-9fec-4457b4c3c229

   event: message
   data: {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2024-11-05", ... ,"serverInfo":{"name":"mcp-servers/everything","title":"Everything Reference Server","version":"2.0.0"}}}
   ```

   > [!TIP]
   > Поток client credentials используется здесь для удобства. Настоящие клиенты MCP используют поток authorization code с PKCE, о котором шлюз сообщает через метаданные, проверенные на [шаге 3](#verify).

## Шаг 5: Ограничьте доступ по группе {#authorization}

Поскольку аутентификация MCP выполняется на уровне маршрута, вы можете использовать утверждения проверенного токена Okta в политике [авторизации]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}}). Okta включает принадлежность пользователя к группам в утверждение `groups`, если вы добавили утверждение групп в сервер авторизации, как на [шаге 1](#register).

1. Добавьте в `config.yaml` политику `authorization` рядом с `mcpAuthentication`, требующую членство в группе `AI-Users`.

   ```yaml
     policies:
       mcpAuthentication:
         mode: strict
         issuer: ${OKTA_ISSUER}
         audiences:
         - ${OKTA_AUDIENCE}
         provider:
           okta: {}
         jwks:
           url: ${OKTA_ISSUER}/v1/keys
         resourceMetadata:
           resource: http://localhost:3000/mcp
           scopesSupported:
           - agentgateway
           bearerMethodsSupported:
           - header
       authorization:
         rules:
         # Check for Okta group membership
         - '"AI-Users" in jwt.groups'
   ```

2. Перезапустите agentgateway для применения политики. Поскольку приложение API Services назначено группе `AI-Users`, запрос из [шага 4](#token) по-прежнему проходит успешно.

   ```sh
   agentgateway -f config.yaml
   ```

3. Чтобы убедиться в применении правила, создайте ещё одно приложение **API Services**, не назначенное группе `AI-Users`. Сохраните его учётные данные.

   ```sh
   export OKTA_UNAUTHORIZED_CLIENT_ID='<second-api-services-client-id>'
   export OKTA_UNAUTHORIZED_CLIENT_SECRET='<second-api-services-client-secret>'
   ```

4. Запросите токен с помощью этого приложения и повторите запрос.

   ```sh
   export NO_GROUP_TOKEN="$(curl -s -X POST "${OKTA_ISSUER}/v1/token" \
     -H 'content-type: application/x-www-form-urlencoded' \
     -d grant_type=client_credentials \
     -d "client_id=${OKTA_UNAUTHORIZED_CLIENT_ID}" \
     -d "client_secret=${OKTA_UNAUTHORIZED_CLIENT_SECRET}" \
     -d "audience=${OKTA_AUDIENCE}" \
     -d scope=agentgateway \
     | jq -r .access_token)"

   curl -s -o /dev/null -w '%{http_code}\n' -X POST http://localhost:3000/mcp \
     -H "authorization: Bearer ${NO_GROUP_TOKEN}" \
     -H 'content-type: application/json' \
     -H 'accept: application/json, text/event-stream' \
     -d '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}},"id":1}'
   ```

   Токен действителен, поэтому аутентификация проходит успешно, но правило авторизации отклоняет запрос с кодом `403`.

   ```
   403
   ```

## Подключение клиента MCP {#connect}

Направьте клиент MCP на конечную точку MCP шлюза, `http://localhost:3000/mcp`. Клиент обнаружит сервер авторизации через шлюз, зарегистрируется через проксируемую шлюзом конечную точку регистрации, проверенную на [шаге 3](#verify), и перенаправит пользователя в Okta для входа и предоставления согласия.

## Дополнительные сведения {#learn-more}

- [Документация Okta для разработчиков](https://developer.okta.com/)
- [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}})
- [Авторизация MCP]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}})
