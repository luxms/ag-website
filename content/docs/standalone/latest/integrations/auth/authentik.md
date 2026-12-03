---
title: authentik
weight: 55
description: Интеграция agentgateway с authentik для управления удостоверениями
---

[authentik](https://goauthentik.io/) — провайдер удостоверений с открытым исходным кодом. Agentgateway включает встроенного провайдера аутентификации MCP `authentik`, позволяющего использовать authentik как сервер авторизации для серверов MCP.

В этом руководстве вы запустите authentik локально, создадите провайдер OAuth и приложение для клиентов MCP, защитите тестовый сервер MCP провайдером `authentik` и убедитесь, что agentgateway отклоняет неаутентифицированные запросы и принимает токены, выданные authentik.

## Зачем нужен провайдер authentik {#why}

Клиенты MCP следуют [спецификации авторизации MCP](https://modelcontextprotocol.io/specification/draft/basic/authorization), которая опирается на возможности OAuth, обрабатываемые authentik иначе. При заданном `provider.authentik` agentgateway устраняет эти различия следующим образом:

- **Нестандартный путь JWKS.** authentik предоставляет ключи подписи по адресу `{issuer}/jwks/` вместо `{issuer}/.well-known/jwks.json`. Agentgateway вычисляет правильный URL из issuer.
- **Обнаружение метаданных.** Agentgateway получает документ обнаружения OpenID Connect authentik по адресу `{issuer}/.well-known/openid-configuration` и предоставляет его клиентам MCP как метаданные сервера авторизации.
- **Нет динамической регистрации клиентов в открытой версии authentik.** authentik не реализует [RFC 7591](https://www.rfc-editor.org/rfc/rfc7591.html) в сборках с открытым исходным кодом, поэтому документ обнаружения сообщает `registration_endpoint: null`. Agentgateway добавляет конечную точку, указывающую обратно на шлюз, и отвечает на запросы регистрации клиентом, предварительно зарегистрированным в `clientId`. authentik 2026.8.0 добавляет конечную точку регистрации ([authentik#8751](https://github.com/goauthentik/authentik/issues/8751)), но только как корпоративную возможность, поэтому `clientId` остаётся способом работы для открытых развёртываний.

> [!IMPORTANT]
> Для открытой версии authentik обязательно задать `clientId`. Поскольку эти сборки не поддерживают динамическую регистрацию клиентов, предварительно зарегистрированный клиент в `clientId` — единственный способ завершить регистрацию для клиентов MCP. Если его не задать, запросы регистрации завершатся сбоем.

Описание полей `mcpAuthentication` см. в разделе [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}}).

## Перед началом работы {#before-you-begin}

1. [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}).
2. Установите [Docker](https://docs.docker.com/get-docker/), чтобы запустить authentik локально.
3. Установите [Node.js](https://nodejs.org/), чтобы `npx` мог запустить тестовый сервер MCP.
4. Установите [jq](https://jqlang.org/) для чтения значений из ответов API authentik.

В шагах используется локальный экземпляр authentik, чтобы вы могли пройти руководство целиком. Для использования существующего экземпляра перейдите к [шагу 2](#register) и везде замените `http://localhost:9000` URL своего authentik.

## Шаг 1: Запустите authentik {#install}

Помимо сервера и рабочего процесса authentik нужны PostgreSQL и Redis, поэтому запустите стек с помощью Docker Compose.

1. Создайте `docker-compose.yaml`. Значения `AUTHENTIK_BOOTSTRAP_*` создают учётную запись администратора и токен API при первом запуске, что позволяет полностью настроить authentik через API.

   ```yaml
   services:
     postgresql:
       image: docker.io/library/postgres:19-alpine
       container_name: authentik-postgresql
       environment:
         POSTGRES_USER: authentik
         POSTGRES_DB: authentik
         POSTGRES_PASSWORD: authentik-docs-pg
       healthcheck:
         test: ["CMD-SHELL", "pg_isready -d authentik -U authentik"]
         interval: 5s
         timeout: 5s
         retries: 10

     redis:
       image: docker.io/library/redis:alpine
       container_name: authentik-redis

     server:
       image: ghcr.io/goauthentik/server:2026.8.7
       container_name: authentik-server
       command: server
       environment: &ak-env
         AUTHENTIK_POSTGRESQL__HOST: postgresql
         AUTHENTIK_POSTGRESQL__USER: authentik
         AUTHENTIK_POSTGRESQL__NAME: authentik
         AUTHENTIK_POSTGRESQL__PASSWORD: authentik-docs-pg
         AUTHENTIK_REDIS__HOST: redis
         AUTHENTIK_SECRET_KEY: docs-only-secret-key-not-for-production
         AUTHENTIK_BOOTSTRAP_PASSWORD: Admin123!docs
         AUTHENTIK_BOOTSTRAP_TOKEN: docs-bootstrap-token-0123456789
         AUTHENTIK_BOOTSTRAP_EMAIL: admin@example.com
         AUTHENTIK_ERROR_REPORTING__ENABLED: "false"
       ports:
         - "9000:9000"
       depends_on:
         postgresql:
           condition: service_healthy
         redis:
           condition: service_started

     worker:
       image: ghcr.io/goauthentik/server:2026.8.7
       container_name: authentik-worker
       command: worker
       environment: *ak-env
       depends_on:
         postgresql:
           condition: service_healthy
         redis:
           condition: service_started
   ```

   > [!WARNING]
   > Эти учётные данные фиксированы, чтобы руководство было воспроизводимым. Для любых целей, кроме локальной проверки, генерируйте стойкие значения и храните их в менеджере секретов.

2. Запустите стек.

   ```sh
   docker compose up -d
   ```

3. Дождитесь, пока authentik начнёт отвечать на запросы API. При первом запуске сервер выполняет миграцию базы данных, поэтому это занимает больше времени, чем запуск контейнеров.

   ```sh
   for i in $(seq 1 90); do
     if [ "$(curl -s -o /dev/null -w '%{http_code}' http://localhost:9000/-/health/ready/)" = "200" ]; then
       echo "authentik is ready"
       break
     fi
     sleep 4
   done
   ```

## Шаг 2: Создайте провайдер OAuth и приложение {#register}

Создайте провайдер OAuth2 и приложение в authentik и сохраните идентификатор клиента, который будет использовать agentgateway. Следующие шаги используют API, чтобы каждое необходимое значение попадало в переменную оболочки.

1. Задайте базовый URL API и начальный токен в качестве заголовка авторизации.

   ```sh
   export AUTHENTIK_API=http://localhost:9000/api/v3
   export AK_AUTH_HEADER="Authorization: Bearer docs-bootstrap-token-0123456789"
   ```

2. Найдите идентификаторы потока, ключа подписи и областей доступа, необходимые провайдеру. authentik ссылается на эти объекты по первичному ключу, а не имени, и рабочий процесс создаёт их вскоре после начала обработки запросов сервером, поэтому повторяйте попытки, пока все четыре поиска не вернут значение.

   ```sh
   for i in $(seq 1 90); do
     export AK_FLOW=$(curl -s -H "${AK_AUTH_HEADER}" \
       "${AUTHENTIK_API}/flows/instances/?slug=default-provider-authorization-implicit-consent" \
       | jq -r '.results[0].pk // empty')

     export AK_INVALIDATION_FLOW=$(curl -s -H "${AK_AUTH_HEADER}" \
       "${AUTHENTIK_API}/flows/instances/?slug=default-invalidation-flow" \
       | jq -r '.results[0].pk // empty')

     export AK_SIGNING_KEY=$(curl -s -H "${AK_AUTH_HEADER}" \
       "${AUTHENTIK_API}/crypto/certificatekeypairs/?has_key=true" \
       | jq -r '.results[0].pk // empty')

     export AK_SCOPES=$(curl -s -H "${AK_AUTH_HEADER}" \
       "${AUTHENTIK_API}/propertymappings/provider/scope/" \
       | jq -c '[.results[] | select(.scope_name=="openid" or .scope_name=="profile" or .scope_name=="email") | .pk]')

     if [ -n "${AK_FLOW}" ] && [ -n "${AK_INVALIDATION_FLOW}" ] \
       && [ -n "${AK_SIGNING_KEY}" ] && [ "$(echo "${AK_SCOPES}" | jq 'length')" -eq 3 ]; then
       echo "authentik finished bootstrapping"
       break
     fi
     sleep 2
   done
   ```

   > [!IMPORTANT]
   > Не заменяйте этот цикл единственным проходом. `/-/health/ready/` начинает возвращать `200` за несколько секунд до завершения создания стандартных потоков и сопоставлений областей доступа рабочим процессом. Если выполнить поиск слишком рано, один из результатов будет пустым, проверка провайдера на следующем шаге завершится сбоем, а `Client ID` выведется как `null`.

3. Создайте публичного провайдера OAuth2. Клиенты MCP — публичные клиенты с PKCE, поскольку они не могут хранить секрет клиента.

   ```sh
   export AUTHENTIK_CLIENT_ID=$(curl -s -X POST -H "${AK_AUTH_HEADER}" \
     -H "Content-Type: application/json" "${AUTHENTIK_API}/providers/oauth2/" -d "{
       \"name\": \"agentgateway-mcp\",
       \"authorization_flow\": \"${AK_FLOW}\",
       \"invalidation_flow\": \"${AK_INVALIDATION_FLOW}\",
       \"client_type\": \"public\",
       \"signing_key\": \"${AK_SIGNING_KEY}\",
       \"property_mappings\": ${AK_SCOPES},
       \"grant_types\": [\"authorization_code\", \"refresh_token\", \"client_credentials\"],
       \"redirect_uris\": [{\"matching_mode\": \"regex\", \"url\": \".*\"}],
       \"sub_mode\": \"user_username\",
       \"include_claims_in_id_token\": true
     }" | jq -r '.client_id')

   echo "Client ID: ${AUTHENTIK_CLIENT_ID}"
   ```

   Если идентификатор клиента выводится как `null`, провайдер не создан. Повторите запрос без фильтра `| jq -r '.client_id'`, чтобы увидеть ошибку проверки, возвращённую authentik.

   В следующей таблице описаны настройки, важные для MCP.

   | Настройка | Описание |
   | ------- | ----------- |
   | `client_type` | Должно быть `public`. Клиенты MCP не могут хранить секрет клиента, поэтому вместо этого аутентифицируются с помощью PKCE. |
   | `grant_types` | authentik отклоняет любой не перечисленный здесь тип предоставления с `invalid_grant`. `client_credentials` позволяет получить токен из командной строки на [шаге 3](#service-account); сами клиенты MCP используют `authorization_code`. |
   | `property_mappings` | Области доступа, которые провайдер может выдавать. Именно область `profile` помещает в токен утверждение `groups`, которое читает правило на [шаге 7](#authorization). |
   | `sub_mode` | Задаёт утверждение `sub` равным имени пользователя, что упрощает чтение токенов при проверке. |

   > [!WARNING]
   > Шаблон URI перенаправления `.*` принимает **любой** URL обратного вызова, позволяя подключать разные клиенты MCP при проверке. Не используйте его вне тестового окружения. Сервер авторизации, принимающий любой URI перенаправления, позволяет злоумышленнику перехватить коды авторизации, направив жертву через специально подготовленный обратный вызов. В рабочей среде перечисляйте только URL обратных вызовов разрешённых клиентов MCP.

4. Создайте приложение, использующее провайдер. Краткое имя приложения входит в URL issuer.

   ```sh
   export AK_PROVIDER_PK=$(curl -s -H "${AK_AUTH_HEADER}" \
     "${AUTHENTIK_API}/providers/oauth2/?name=agentgateway-mcp" | jq -r '.results[0].pk')

   curl -s -X POST -H "${AK_AUTH_HEADER}" -H "Content-Type: application/json" \
     "${AUTHENTIK_API}/core/applications/" -d "{
       \"name\": \"agentgateway MCP\",
       \"slug\": \"agentgateway-mcp\",
       \"provider\": ${AK_PROVIDER_PK}
     }" | jq -r '.slug'
   ```

5. Проверьте issuer, который теперь предоставляет authentik. Обратите внимание на завершающую косую черту: она также присутствует в утверждении `iss`.

   ```sh
   curl -s http://localhost:9000/application/o/agentgateway-mcp/.well-known/openid-configuration \
     | jq '{issuer, jwks_uri, registration_endpoint}'
   ```

   Пример вывода. `registration_endpoint` равен `null`, поскольку authentik не публикует конечную точку динамической регистрации клиентов; agentgateway добавит её на [шаге 5](#verify).

   ```json
   {
     "issuer": "http://localhost:9000/application/o/agentgateway-mcp/",
     "jwks_uri": "http://localhost:9000/application/o/agentgateway-mcp/jwks/",
     "registration_endpoint": null
   }
   ```

## Шаг 3: Создайте сервисную учётную запись для проверки {#service-account}

Настоящие клиенты MCP получают токен, направляя пользователя на вход в браузере. Чтобы проверки в этом руководстве можно было выполнять скриптами, создайте сервисную учётную запись и используйте вместо этого предоставление `client_credentials`.

1. Создайте сервисную учётную запись. Настройка `create_group` помещает её в группу с тем же именем, используемую для авторизации на [шаге 7](#authorization).

   ```sh
   export AK_SERVICE_ACCOUNT=$(curl -s -X POST -H "${AK_AUTH_HEADER}" \
     -H "Content-Type: application/json" "${AUTHENTIK_API}/core/users/service_account/" \
     -d '{"name": "mcp-agent", "create_group": true, "expiring": false}')

   export AK_SA_USERNAME=$(echo "${AK_SERVICE_ACCOUNT}" | jq -r '.username')
   export AK_SA_PASSWORD=$(echo "${AK_SERVICE_ACCOUNT}" | jq -r '.token')

   echo "Service account: ${AK_SA_USERNAME}"
   ```

   > [!NOTE]
   > authentik возвращает токен сервисной учётной записи только в этом ответе. Если вы потеряете его, выдайте новый пароль приложения в **Directory > Tokens**: прочитать старый повторно нельзя.

## Шаг 4: Настройте и запустите agentgateway {#configure}

1. Создайте `config.yaml`, предоставляющий тестовый сервер MCP на порту 3000 и защищающий его провайдером `authentik`. Подставьте идентификатор клиента из [шага 2](#register) вместо `<YOUR_CLIENT_ID>`.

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
         issuer: http://localhost:9000/application/o/agentgateway-mcp/
         audiences:
         - <YOUR_CLIENT_ID>
         provider:
           authentik: {}
         clientId: <YOUR_CLIENT_ID>
         resourceMetadata:
           resource: http://localhost:3000/mcp
           scopesSupported:
           - openid
           - profile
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
   | `issuer` | URL issuer authentik, включая завершающую косую черту. Сохраните её, поскольку значение должно совпадать с утверждением `iss` в токене, а authentik создаёт это утверждение с косой чертой. Agentgateway вычисляет URL JWKS как `{issuer}/jwks/`, предварительно нормализуя завершающую косую черту, поэтому задавать `jwks` не нужно. |
   | `audiences` | Идентификатор клиента OAuth. authentik задаёт утверждение `aud` своих токенов равным идентификатору клиента, а не отдельному идентификатору API, поэтому значение должно совпадать с `clientId`. |
   | `clientId` | Идентификатор публичного клиента, созданного в authentik. Agentgateway возвращает этого клиента клиентам MCP, пытающимся выполнить динамическую регистрацию. |

   > [!NOTE]
   > authentik не поддерживает индикаторы ресурсов [RFC 8707](https://www.rfc-editor.org/rfc/rfc8707.html) и, в отличие от Auth0 и Okta, не имеет обходного решения с параметром запроса `audience`. Поэтому `audiences` должен быть равен идентификатору клиента, который authentik помещает в утверждение `aud`.

2. Запустите agentgateway.

   ```sh
   agentgateway -f config.yaml
   ```

## Шаг 5: Проверьте отклонение неаутентифицированных запросов {#verify}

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
   ```

2. Изучите метаданные сервера авторизации, предоставляемые шлюзом.

   ```sh
   curl -s http://localhost:3000/.well-known/oauth-authorization-server \
     | jq '{issuer, jwks_uri, registration_endpoint}'
   ```

   Здесь видны два из трёх изменений, описанных в разделе [Зачем нужен провайдер authentik](#why). `jwks_uri` — вычисленный путь `{issuer}/jwks/`, а `registration_endpoint` теперь указывает на шлюз, хотя на [шаге 2](#register) authentik сообщал для него `null`.

   ```json
   {
     "issuer": "http://localhost:9000/application/o/agentgateway-mcp/",
     "jwks_uri": "http://localhost:9000/application/o/agentgateway-mcp/jwks/",
     "registration_endpoint": "http://localhost:3000/.well-known/oauth-authorization-server/client-registration"
   }
   ```

3. Зарегистрируйте клиента через эту добавленную конечную точку.

   ```sh
   curl -s -X POST http://localhost:3000/.well-known/oauth-authorization-server/client-registration \
     -H 'content-type: application/json' \
     -d '{"client_name":"mcp-inspector","redirect_uris":["http://localhost:6274/oauth/callback"],"grant_types":["authorization_code"],"response_types":["code"],"token_endpoint_auth_method":"none"}' \
     | jq '{client_id, token_endpoint_auth_method}'
   ```

   Шлюз отвечает клиентом, настроенным в `clientId`, а не создаёт нового в authentik. Именно это позволяет клиентам MCP, требующим самостоятельной регистрации, завершить поток.

## Шаг 6: Вызовите сервер MCP с токеном {#token}

1. Запросите токен для сервисной учётной записи. Включите область `profile`, чтобы authentik добавил утверждение `groups`, необходимое на [шаге 7](#authorization).

   ```sh
   export TOKEN="$(curl -s -X POST http://localhost:9000/application/o/token/ \
     -d grant_type=client_credentials \
     -d "client_id=${AUTHENTIK_CLIENT_ID}" \
     -d "username=${AK_SA_USERNAME}" \
     -d "password=${AK_SA_PASSWORD}" \
     --data-urlencode 'scope=openid profile' | jq -r .access_token)"
   ```

2. Отправьте токен как токен Bearer.

   ```sh
   curl -i -X POST http://localhost:3000/mcp \
     -H "authorization: Bearer ${TOKEN}" \
     -H 'content-type: application/json' \
     -H 'accept: application/json, text/event-stream' \
     -d '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}},"id":1}'
   ```

   Agentgateway получает ключи authentik по вычисленному URL `{issuer}/jwks/`, проверяет токен и возвращает ответ сервера MCP.

   ```
   HTTP/1.1 200 OK
   content-type: text/event-stream
   mcp-session-id: 05f98776-8671-4f74-a848-fadef397477c

   event: message
   data: {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2024-11-05", ... ,"serverInfo":{"name":"mcp-servers/everything","title":"Everything Reference Server","version":"2.0.0"}}}
   ```

   > [!TIP]
   > Предоставление `client_credentials` используется здесь для удобства. Настоящие клиенты MCP используют поток authorization code с PKCE, о котором шлюз сообщает через метаданные, проверенные на [шаге 5](#verify).

## Шаг 7: Ограничьте доступ по группе {#authorization}

authentik включает группы пользователя в токен, если запрос запрашивает область `profile`. Сочетайте эти утверждения с правилами [авторизации]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}}) agentgateway.

1. Добавьте в `config.yaml` политику `authorization` рядом с `mcpAuthentication`, требующую группу `mcp-agent`.

   ```yaml
     policies:
       mcpAuthentication:
         mode: strict
         issuer: http://localhost:9000/application/o/agentgateway-mcp/
         audiences:
         - <YOUR_CLIENT_ID>
         provider:
           authentik: {}
         clientId: <YOUR_CLIENT_ID>
         resourceMetadata:
           resource: http://localhost:3000/mcp
           scopesSupported:
           - openid
           - profile
           bearerMethodsSupported:
           - header
       authorization:
         rules:
         # Check for authentik group membership
         - '"mcp-agent" in jwt.groups'
   ```

2. Перезапустите agentgateway для применения политики. Поскольку сервисная учётная запись входит в группу `mcp-agent`, запрос из [шага 6](#token) по-прежнему проходит успешно.

   ```sh
   agentgateway -f config.yaml
   ```

3. Чтобы убедиться в применении правила, создайте вторую сервисную учётную запись в другой группе и повторите запрос с её токеном.

   ```sh
   export AK_GUEST=$(curl -s -X POST -H "${AK_AUTH_HEADER}" \
     -H "Content-Type: application/json" "${AUTHENTIK_API}/core/users/service_account/" \
     -d '{"name": "mcp-guest", "create_group": true, "expiring": false}')

   export GUEST_TOKEN="$(curl -s -X POST http://localhost:9000/application/o/token/ \
     -d grant_type=client_credentials \
     -d "client_id=${AUTHENTIK_CLIENT_ID}" \
     -d "username=$(echo "${AK_GUEST}" | jq -r '.username')" \
     -d "password=$(echo "${AK_GUEST}" | jq -r '.token')" \
     --data-urlencode 'scope=openid profile' | jq -r .access_token)"

   curl -s -o /dev/null -w '%{http_code}\n' -X POST http://localhost:3000/mcp \
     -H "authorization: Bearer ${GUEST_TOKEN}" \
     -H 'content-type: application/json' \
     -H 'accept: application/json, text/event-stream' \
     -d '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}},"id":1}'
   ```

   Токен действителен, поэтому аутентификация проходит успешно, но правило авторизации отклоняет запрос с кодом `403`.

## Подключение клиента MCP {#connect}

Направьте клиент MCP на конечную точку MCP шлюза, `http://localhost:3000/mcp`. Клиент обнаружит сервер авторизации через шлюз, зарегистрируется через добавленную конечную точку, проверенную на [шаге 5](#verify), и перенаправит пользователя в authentik для входа и предоставления согласия.

## Очистка {#cleanup}

Удалите стек authentik и остановите agentgateway.

```sh
docker compose down -v
```

## Дополнительные сведения {#learn-more}

- [Документация authentik](https://docs.goauthentik.io/)
- [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}})
- [Авторизация MCP]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}})
