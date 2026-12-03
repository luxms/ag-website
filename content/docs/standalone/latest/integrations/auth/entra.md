---
title: Microsoft Entra ID
weight: 60
description: Защитите серверы MCP с помощью Microsoft Entra ID (Azure AD) в качестве сервера авторизации.
---

[Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/identity-platform/) — облачная платформа управления удостоверениями Microsoft. Agentgateway включает встроенного провайдера аутентификации MCP `entra`, позволяющего использовать Entra как сервер авторизации для серверов MCP, хотя Entra не полностью реализует поведение OAuth, предполагаемое [спецификацией авторизации MCP](https://modelcontextprotocol.io/specification/draft/basic/authorization).

В этом руководстве вы зарегистрируете приложение в Entra, защитите тестовый сервер MCP провайдером `entra` и убедитесь, что agentgateway отклоняет неаутентифицированные запросы и принимает токены, выданные Entra.

## Зачем нужен провайдер Entra {#why}

Клиенты MCP, такие как Claude, следуют спецификации авторизации MCP, которая опирается на возможности OAuth, обрабатываемые Entra иначе. Без провайдера `entra` для устранения этих различий пришлось бы запускать отдельный адаптирующий прокси перед agentgateway.

Entra отличается от спецификации MCP в трёх основных аспектах:

- **Отклоняет параметр `resource` из RFC 8707.** Клиенты MCP обязаны отправлять `resource`, но конечные точки Entra v2.0 отклоняют его вместе с областями доступа в стиле v2 с ошибкой `AADSTS9010010: invalid_target`.
- **Нет динамической регистрации клиентов (RFC 7591).** У Entra нет конечной точки регистрации клиентов.
- **Нет метаданных сервера авторизации RFC 8414.** Entra предоставляет только обнаружение OIDC (`openid-configuration`), а не метаданные `oauth-authorization-server`, которые клиенты MCP обнаруживают через шлюз.

При заданном `provider.entra` agentgateway устраняет эти различия следующим образом:

- Получает `openid-configuration` v2.0 тенанта и предоставляет его как метаданные сервера авторизации RFC 8414, добавляя `code_challenge_methods_supported: ["S256"]`, поскольку Entra поддерживает PKCE, но не указывает это в документе обнаружения.
- Сообщает проксируемые шлюзом конечные точки `authorize` и `token` и удаляет параметр `resource` перед пересылкой запросов в Entra.
- Заменяет динамическую регистрацию клиентов возвратом предварительно зарегистрированного `clientId`. Вы проверите это на [шаге 3](#verify).
- Добавляет `clientSecret` в проксируемые запросы токенов для конфиденциальных регистраций приложений (платформа Web).

Описание полей `mcpAuthentication` см. в разделе [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}}).

## Перед началом работы {#before-you-begin}

1. [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}).
2. Установите [Node.js](https://nodejs.org/), чтобы `npx` мог запустить тестовый сервер MCP.
3. Убедитесь, что у вас есть доступ к [тенанту Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/identity-platform/quickstart-create-new-tenant) и разрешение на регистрацию приложения в центре администрирования Microsoft Entra. Для разработки достаточно бесплатного тенанта.

## Шаг 1: Зарегистрируйте приложение в Entra ID {#register}

Зарегистрируйте приложение в Microsoft Entra ID и соберите значения, необходимые agentgateway.

1. [Зарегистрируйте приложение](https://learn.microsoft.com/en-us/entra/identity-platform/quickstart-register-app) в центре администрирования Microsoft Entra. При регистрации:
   - Для **Supported account types** выберите вариант, подходящий вашей организации. Для проверки достаточно **Accounts in this organizational directory only**.
   - В **Redirect URI** добавьте URL обратных вызовов клиентов MCP, которые планируете подключить. Выберите платформу по типу клиента:
     - **Mobile and desktop applications** для публичных клиентов с PKCE, например локальных клиентов MCP. Публичным клиентам не требуется секрет клиента.
     - **Web** для конфиденциальных клиентов. Для приложений платформы Web Entra требует секрет клиента на конечной точке токенов.

     > [!WARNING]
     > Не используйте платформу **Single-page application (SPA)**. Entra обменивает коды авторизации, выданные SPA, только через междоменные запросы браузера (`AADSTS9002327`), что не работает за прокси токенов шлюза.

2. Предоставьте API, чтобы для этого приложения могли выдаваться токены.
   1. Перейдите к регистрации приложения и выберите **Expose an API**.
   2. Рядом с **Application ID URI** нажмите **Set** и примите стандартное значение `api://<client-id>`.
   3. Нажмите **Add a scope**. Введите имя области доступа, например `mcp_access`, задайте **Who can consent** равным **Admins and users**, заполните отображаемое имя и описание и нажмите **Add scope**. Эта область указывается в поле `resourceMetadata.scopesSupported` конфигурации agentgateway.

3. В **App roles** добавьте роль приложения `mcp.admin` и назначьте её пользователям или группам, которым нужен доступ. Вы используете эту роль на [шаге 5](#authorization).

4. Сохраните значения для дальнейших шагов руководства.

   ```sh
   export ENTRA_TENANT_ID='<your-tenant-id>'
   export ENTRA_CLIENT_ID='<your-application-client-id>'
   export ENTRA_CLIENT_SECRET='<your-client-secret-value>'
   export ENTRA_ISSUER="https://login.microsoftonline.com/${ENTRA_TENANT_ID}/v2.0"
   export ENTRA_TOKEN_ENDPOINT="https://login.microsoftonline.com/${ENTRA_TENANT_ID}/oauth2/v2.0/token"
   ```

   | Переменная | Где найти |
   | -------- | ---------------- |
   | `ENTRA_TENANT_ID` | **Overview** > **Directory (tenant) ID**. Agentgateway вычисляет конечные точки Entra из этого значения. |
   | `ENTRA_CLIENT_ID` | **Overview** > **Application (client) ID**. Токены, выданные для этого приложения, содержат идентификатор в утверждении аудитории (`aud`) в формате `api://<client-id>` или просто `<client-id>`. |
   | `ENTRA_CLIENT_SECRET` | **Certificates & secrets** > **Client secrets** > **New client secret**. Сохраните **Value** секрета, а не Secret ID; позднее получить его нельзя. Он нужен для запроса client credentials на [шаге 4](#token), а конфиденциальным регистрациям приложений также нужен в конфигурации. См. [Публичные и конфиденциальные клиенты](#client-secret). |
   | `ENTRA_ISSUER` | Форма issuer v2. Также поддерживается форма v1 `https://sts.windows.net/<tenant-id>/`; используйте её, если регистрация приложения выдаёт токены доступа v1. |
   | `ENTRA_TOKEN_ENDPOINT` | Выводится из идентификатора тенанта. Используется для ручного запроса токена на [шаге 4](#token). |

   Agentgateway подставляет значения ссылок `${...}` при загрузке файла конфигурации, поэтому те же переменные заполнят и `config.yaml`, который вы создадите далее. Если переменная не задана, agentgateway завершается с сообщением `environment variable not found`, а не запускается с неработоспособной конфигурацией.

## Шаг 2: Настройте и запустите agentgateway {#configure}

1. Создайте файл `config.yaml`, предоставляющий тестовый сервер MCP на порту 3000 и защищающий его провайдером `entra`.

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
         issuer: ${ENTRA_ISSUER}
         audiences:
         - api://${ENTRA_CLIENT_ID}
         - ${ENTRA_CLIENT_ID}
         provider:
           entra: {}
         clientId: ${ENTRA_CLIENT_ID}
         resourceMetadata:
           resource: http://localhost:3000/mcp
           scopesSupported:
           - api://${ENTRA_CLIENT_ID}/mcp_access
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
   | `issuer` | Issuer v2 вашего тенанта. Значение должно совпадать с утверждением `iss` в токене. Используйте форму v1 `https://sts.windows.net/<tenant-id>/`, если регистрация приложения выдаёт токены доступа v1. |
   | `audiences` | Оба формата: `api://<client-id>` и просто `<client-id>`, чтобы утверждение `aud` совпадало при выдаче Entra токена v1 или v2. |
   | `provider.entra` | Включает специальное поведение Entra, описанное в разделе [Зачем нужен провайдер Entra](#why). Не принимает полей. |
   | `clientId` | Application (client) ID регистрации приложения. В Entra нет динамической регистрации клиентов, поэтому agentgateway отвечает на запросы регистрации этим идентификатором. |
   | `clientSecret` | Требуется только для конфиденциальных регистраций приложений (платформа Web). См. [Публичные и конфиденциальные клиенты](#client-secret). |
   | `resourceMetadata` | Метаданные защищённого ресурса, предоставляемые agentgateway клиентам MCP; вы проверите их на [шаге 3](#verify). |
   | `jwks` | Необязательно. Если не задан, agentgateway по умолчанию использует `https://login.microsoftonline.com/<tenant-id>/discovery/v2.0/keys`. |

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
   {"resource":"http://localhost:3000/mcp","authorization_servers":["http://localhost:3000/mcp"],"mcp_protocol_version":"2025-06-18","resource_type":"mcp-server","bearer_methods_supported":["header"],"scopes_supported":["api://<client-id>/mcp_access"]}
   ```

3. Зарегистрируйте клиента через шлюз. У Entra вообще нет конечной точки регистрации, поэтому agentgateway отвечает предварительно зарегистрированным `clientId`, а не пересылает запрос.

   ```sh
   curl -s -X POST http://localhost:3000/.well-known/oauth-authorization-server/client-registration \
     -H 'content-type: application/json' \
     -d '{"client_name":"mcp-inspector","redirect_uris":["http://localhost:6274/oauth/callback"],"grant_types":["authorization_code"],"response_types":["code"],"token_endpoint_auth_method":"none"}'
   ```

   Ответ содержит `clientId` из вашей конфигурации. Agentgateway сообщает `token_endpoint_auth_method: none`, чтобы клиенты MCP оставались публичными клиентами с PKCE, даже если регистрация приложения конфиденциальная.

   ```json
   ...
   "client_id":"<your-application-client-id>","token_endpoint_auth_method":"none"
   ```

## Шаг 4: Вызовите сервер MCP с токеном {#token}

Клиенты MCP самостоятельно выполняют поток OAuth. Чтобы получить токен вручную, используйте поток client credentials со своей регистрацией приложения.

1. Запросите токен для собственного API. В `scope` используется суффикс `.default`, с помощью которого Entra запрашивает все статически настроенные разрешения приложения.

   ```sh
   export TOKEN="$(curl -s -X POST "${ENTRA_TOKEN_ENDPOINT}" \
     -H 'content-type: application/x-www-form-urlencoded' \
     -d grant_type=client_credentials \
     -d "client_id=${ENTRA_CLIENT_ID}" \
     -d "client_secret=${ENTRA_CLIENT_SECRET}" \
     -d "audience=api://${ENTRA_CLIENT_ID}" \
     -d "scope=api://${ENTRA_CLIENT_ID}/.default" \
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

   Agentgateway проверяет токен по ключам тенанта и возвращает ответ сервера MCP.

   ```
   HTTP/1.1 200 OK
   content-type: text/event-stream
   mcp-session-id: 0511047b-3f97-4dcf-9fec-4457b4c3c229

   event: message
   data: {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2024-11-05", ... ,"serverInfo":{"name":"mcp-servers/everything","title":"Everything Reference Server","version":"2.0.0"}}}
   ```

   > [!TIP]
   > Поток client credentials используется здесь для удобства. Настоящие клиенты MCP используют поток authorization code с PKCE через проксируемые шлюзом конечные точки `authorize` и `token`.

## Шаг 5: Ограничьте доступ по роли приложения {#authorization}

Поскольку аутентификация MCP выполняется на уровне маршрута, вы можете использовать утверждения проверенного токена Entra в политике [авторизации]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}}). Entra помещает назначенные роли приложения в утверждение `roles`.

1. Добавьте в `config.yaml` политику `authorization` рядом с `mcpAuthentication`, требующую роль приложения `mcp.admin`.

   ```yaml
       mcpAuthentication:
         mode: strict
         issuer: ${ENTRA_ISSUER}
         audiences:
         - api://${ENTRA_CLIENT_ID}
         - ${ENTRA_CLIENT_ID}
         provider:
           entra: {}
         clientId: ${ENTRA_CLIENT_ID}
         resourceMetadata:
           resource: http://localhost:3000/mcp
           scopesSupported:
           - api://${ENTRA_CLIENT_ID}/mcp_access
           bearerMethodsSupported:
           - header
       authorization:
         rules:
         # Check for an app role assigned in Entra ID
         - '"mcp.admin" in jwt.roles'
   ```

2. Перезапустите agentgateway для применения политики. Поскольку регистрация приложения имеет роль `mcp.admin`, запрос из [шага 4](#token) по-прежнему проходит успешно.

   ```sh
   agentgateway -f config.yaml
   ```

3. Чтобы убедиться в применении правила, зарегистрируйте второе приложение в Entra без назначения роли `mcp.admin`. Сохраните его учётные данные.

   ```sh
   export ENTRA_UNAUTHORIZED_CLIENT_ID='<second-application-client-id>'
   export ENTRA_UNAUTHORIZED_CLIENT_SECRET='<second-client-secret-value>'
   ```

4. Запросите токен с помощью этого приложения и повторите запрос.

   ```sh
   export NO_ROLE_TOKEN="$(curl -s -X POST "${ENTRA_TOKEN_ENDPOINT}" \
     -H 'content-type: application/x-www-form-urlencoded' \
     -d grant_type=client_credentials \
     -d "client_id=${ENTRA_UNAUTHORIZED_CLIENT_ID}" \
     -d "client_secret=${ENTRA_UNAUTHORIZED_CLIENT_SECRET}" \
     -d "audience=api://${ENTRA_CLIENT_ID}" \
     -d "scope=api://${ENTRA_CLIENT_ID}/.default" \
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

## Публичные и конфиденциальные клиенты {#client-secret}

Необходимость `clientSecret` зависит от платформы регистрации приложения Entra:

- **Публичные клиенты** (платформа **Mobile and desktop applications** с включёнными потоками публичного клиента) аутентифицируются только с PKCE. Не задавайте `clientSecret`, как в конфигурации из [шага 2](#configure). Весь поток использует только PKCE.
- **Конфиденциальные клиенты** (платформа **Web**) требуют аутентификации клиента на конечной точке токенов дополнительно к PKCE (иначе возникает `AADSTS7000218`). Добавьте в конфигурацию `ENTRA_CLIENT_SECRET`, сохранённый на [шаге 1](#register).

  ```yaml
       mcpAuthentication:
         mode: strict
         issuer: ${ENTRA_ISSUER}
         provider:
           entra: {}
         clientId: ${ENTRA_CLIENT_ID}
         clientSecret: ${ENTRA_CLIENT_SECRET}
  ```

  Agentgateway добавляет секрет на стороне сервера только в запросы `authorization_code` и `refresh_token` для настроенного `clientId`.

> [!NOTE]
> `clientSecret` — учётные данные вашей регистрации приложения, а не данные, предоставляемые клиентами MCP. Клиенты MCP всегда остаются публичными клиентами с PKCE: шлюз сообщает `token_endpoint_auth_method: none` в ответе регистрации, как вы видели на [шаге 3](#verify).

## Подключение клиента MCP {#connect}

Направьте клиент MCP на конечную точку MCP шлюза, `http://localhost:3000/mcp`. Клиент обнаружит адаптированные метаданные сервера авторизации, зарегистрируется с предварительно настроенным `clientId` и выполнит поток authorization code OAuth 2.1 с PKCE через Entra. После входа пользователя agentgateway проверяет выданный Entra токен при каждом запросе и применяет дополнительные политики маршрута.

## Дополнительные сведения {#learn-more}

- [Документация платформы удостоверений Microsoft](https://learn.microsoft.com/en-us/entra/identity-platform/)
- [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}})
- [Авторизация MCP]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}})
