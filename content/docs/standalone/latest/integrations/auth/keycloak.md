---
title: Keycloak
weight: 20
description: Защитите серверы MCP с помощью Keycloak в качестве сервера авторизации.
---

[Keycloak](https://www.keycloak.org/) — решение с открытым исходным кодом для управления удостоверениями и доступом. Agentgateway включает встроенного провайдера аутентификации MCP `keycloak`, позволяющего использовать Keycloak как сервер авторизации для серверов MCP.

В этом руководстве вы запустите Keycloak локально, настроите область realm для клиентов MCP, защитите тестовый сервер MCP провайдером `keycloak` и убедитесь, что agentgateway отклоняет неаутентифицированные запросы и принимает токены, выданные Keycloak.

## Зачем нужен провайдер Keycloak {#why}

Клиенты MCP следуют [спецификации авторизации MCP](https://modelcontextprotocol.io/specification/draft/basic/authorization), которая опирается на поведение OAuth, реализованное в Keycloak иначе. При заданном `provider.keycloak` agentgateway устраняет эти различия следующим образом:

- Получает ключи из `{issuer}/protocol/openid-connect/certs` — нестандартной конечной точки, которую Keycloak использует вместо `{issuer}/.well-known/jwks.json`.
- Предоставляет метаданные сервера авторизации из документа обнаружения OpenID Connect Keycloak, что работает в разных версиях Keycloak. Keycloak 26.4.0 и новее также предоставляют метаданные RFC 8414 по адресу `/.well-known/oauth-authorization-server/realms/<realm>`.
- Проксирует динамическую регистрацию клиентов через шлюз. Keycloak 26.5.0 добавил поддержку CORS в конечную точку регистрации ([keycloak#8863](https://github.com/keycloak/keycloak/issues/8863)), но по умолчанию она отключена: нужно указать источник клиента MCP в политике регистрации клиентов **Allowed Registration Web Origins** области realm или передать веб-источники вместе с начальным токеном доступа. Проксирование через шлюз позволяет обойтись без этой настройки realm и работает также с более ранними версиями Keycloak.

Описание полей `mcpAuthentication` см. в разделе [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}}).

## Перед началом работы {#before-you-begin}

1. [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}).
2. Установите [Docker](https://docs.docker.com/get-docker/), чтобы запустить Keycloak локально.
3. Установите [Node.js](https://nodejs.org/), чтобы `npx` мог запустить тестовый сервер MCP.

В шагах используется локальный экземпляр Keycloak, чтобы вы могли пройти руководство целиком. Для использования существующего экземпляра перейдите к [шагу 2](#realm) и везде замените `http://localhost:8080` URL своего Keycloak.

## Шаг 1: Запустите Keycloak {#keycloak}

1. Запустите Keycloak в режиме разработки. Команда `start-dev` использует встроенную базу данных, подходящую для проверки, но не для рабочей среды.

   ```sh
   docker run -d --name keycloak -p 8080:8080 \
     -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
     -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
     quay.io/keycloak/keycloak:{{< reuse "agw-docs/versions/keycloak.md" >}} start-dev
   ```

2. Дождитесь, пока Keycloak начнёт принимать запросы.

   ```sh
   for i in $(seq 1 60); do
     if [ "$(curl -s -o /dev/null -w '%{http_code}' http://localhost:8080/realms/master)" = "200" ]; then
       echo "Keycloak is ready"
       break
     fi
     sleep 2
   done
   ```

## Шаг 2: Создайте realm, клиента и пользователя {#realm}

В следующих шагах используется `kcadm.sh` — административный CLI Keycloak, поставляемый внутри контейнера.

1. Определите вспомогательную функцию, чтобы сократить команды, затем выполните вход.

   ```sh
   kcadm() { docker exec keycloak /opt/keycloak/bin/kcadm.sh "$@"; }

   kcadm config credentials --server http://localhost:8080 --realm master \
     --user admin --password admin
   ```

2. Создайте realm с именем `mcp`. Имя realm входит в URL issuer, имеющий вид `http://<keycloak-host>/realms/<realm>`.

   ```sh
   kcadm create realms -s realm=mcp -s enabled=true -s sslRequired=NONE
   ```

   > [!IMPORTANT]
   > Для этой локальной настройки требуется `sslRequired=NONE`. Стандартное значение Keycloak `external` отклоняет запросы, поступающие не по HTTPS и не с локального адреса, а контейнер, доступный через опубликованный порт, не считается локальным. Без этой настройки каждая конечная точка OIDC возвращает `403` с `{"error":"invalid_request","error_description":"HTTPS required"}`. Не используйте эту настройку в рабочей среде.

3. Создайте публичного клиента для клиентов MCP. Клиенты MCP — публичные клиенты с PKCE, поскольку они не могут хранить секрет клиента. Настройка `directAccessGrantsEnabled` позволяет запросить токен по имени пользователя и паролю на [шаге 6](#token), что позволяет выполнять проверки скриптами.

   ```sh
   kcadm create clients -r mcp \
     -s clientId=agentgateway \
     -s publicClient=true \
     -s standardFlowEnabled=true \
     -s directAccessGrantsEnabled=true \
     -s 'redirectUris=["http://localhost:*","http://127.0.0.1:*"]'
   ```

4. Добавьте клиенту сопоставление аудитории, чтобы токены, выдаваемые Keycloak, содержали `agentgateway` в утверждении `aud`.

   ```sh
   CLIENT_UUID=$(kcadm get clients -r mcp -q clientId=agentgateway \
     --fields id --format csv --noquotes)

   kcadm create "clients/${CLIENT_UUID}/protocol-mappers/models" -r mcp \
     -s name=agentgateway-audience \
     -s protocol=openid-connect \
     -s protocolMapper=oidc-audience-mapper \
     -s 'config."included.client.audience"=agentgateway' \
     -s 'config."access.token.claim"=true'
   ```

   > [!IMPORTANT]
   > Сопоставление аудитории обязательно. По умолчанию Keycloak задаёт `aud` равным `account` и записывает клиента только в утверждение `azp`, поэтому значение `audiences`, настроенное на [шаге 4](#configure), никогда не совпадает и проверка каждого запроса завершается сбоем.

5. Создайте роль realm и пользователя, которому она будет назначена. Вы используете эту роль на [шаге 7](#authorization).

   ```sh
   kcadm create roles -r mcp -s name=mcp-admin

   kcadm create users -r mcp \
     -s username=mcpuser -s enabled=true -s emailVerified=true \
     -s email=mcpuser@example.com -s firstName=MCP -s lastName=User

   kcadm set-password -r mcp --username mcpuser --new-password mcppassword

   kcadm add-roles -r mcp --uusername mcpuser --rolename mcp-admin
   ```

   > [!NOTE]
   > При создании пользователя задайте поля электронной почты и имени. Стандартный профиль пользователя Keycloak требует их, и пользователь без них не может получить токен: конечная точка токенов возвращает `invalid_grant` с `Account is not fully set up`.

## Шаг 3: Разрешите динамическую регистрацию клиентов {#dcr}

Клиенты MCP регистрируются на сервере авторизации самостоятельно, а не используют идентификатор клиента, настроенный вручную. Стандартная политика Keycloak **Trusted Hosts** отклоняет анонимную регистрацию с любого хоста, поэтому разрешите локальные адреса, используемые клиентами MCP.

1. Получите идентификатор политики регистрации клиентов **Trusted Hosts** области realm.

   ```sh
   TRUSTED_HOSTS_ID=$(kcadm get components -r mcp -q name="Trusted Hosts" \
     --fields id --format csv --noquotes)
   ```

2. Обновите политику, чтобы разрешить локальные адреса.

   ```sh
   kcadm update "components/${TRUSTED_HOSTS_ID}" -r mcp \
     -s 'config."trusted-hosts"=["localhost","127.0.0.1"]' \
     -s 'config."host-sending-registration-request-must-match"=["false"]' \
     -s 'config."client-uris-must-match"=["true"]'
   ```

   В следующей таблице описаны настройки.

   | Настройка | Описание |
   | ------- | ----------- |
   | `trusted-hosts` | Хосты, которым разрешено регистрировать клиентов. `client-uris-must-match` также проверяет URI перенаправления по этому списку, поэтому он должен включать адреса обратных вызовов клиентов MCP. |
   | `host-sending-registration-request-must-match` | Должно быть `false`. Agentgateway проксирует запросы регистрации, поэтому Keycloak видит адрес шлюза, а не клиента MCP, и проверка никогда не находит совпадения. |
   | `client-uris-must-match` | Оставьте `true`, чтобы Keycloak по-прежнему проверял URI перенаправления каждого запроса регистрации по `trusted-hosts`. |

   Если пропустить этот шаг, регистрация через шлюз возвращает `403` с `Policy 'Trusted Hosts' rejected request to client-registration service`.

## Шаг 4: Настройте и запустите agentgateway {#configure}

1. Создайте `config.yaml`, предоставляющий тестовый сервер MCP на порту 3000 и защищающий его провайдером `keycloak`.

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
         issuer: http://localhost:8080/realms/mcp
         audiences:
         - agentgateway
         provider:
           keycloak: {}
         resourceMetadata:
           resource: http://localhost:3000/mcp
           scopesSupported:
           - openid
           bearerMethodsSupported:
           - header
   ```

   {{< reuse "agw-docs/snippets/review-table.md" >}}

   | Настройка | Описание |
   | ------- | ----------- |
   | `issuer` | URL realm в форме `http://<keycloak-host>/realms/<realm>`. Значение должно совпадать с утверждением `iss` в токене. |
   | `audiences` | Аудитория, выдаваемая вашей областью realm Keycloak, то есть значение, добавляемое сопоставлением аудитории на [шаге 2](#realm). Keycloak не поддерживает индикаторы ресурсов [RFC 8707](https://www.rfc-editor.org/rfc/rfc8707.html) ([keycloak#10169](https://github.com/keycloak/keycloak/issues/10169)), и в agentgateway нет обходного решения, поэтому нужно задать аудиторию, которую realm уже выдаёт. |
   | `provider.keycloak` | Включает специальное поведение Keycloak, описанное в разделе [Зачем нужен провайдер Keycloak](#why). Не принимает полей. |
   | `jwks` | Необязательно. Поскольку задан `provider.keycloak`, agentgateway вычисляет URL JWKS из issuer. Для получения ключей из другого места, например локального файла или внутреннего зеркала, задайте `jwks` явно, переопределив вычисленный URL. |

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

   {"error":"unauthorized","error_description":"JWT token required"}
   ```

2. Перейдите по этому указателю, чтобы увидеть метаданные, предоставляемые шлюзом.

   ```sh
   curl -s http://localhost:3000/.well-known/oauth-protected-resource/mcp
   ```

   Пример вывода:

   ```json
   {"resource":"http://localhost:3000/mcp","authorization_servers":["http://localhost:3000/mcp"],"mcp_protocol_version":"2025-06-18","resource_type":"mcp-server","bearer_methods_supported":["header"],"scopes_supported":["openid"]}
   ```

3. Убедитесь, что agentgateway сообщает собственную конечную точку регистрации вместо конечной точки Keycloak: так он проксирует динамическую регистрацию клиентов.

   ```sh
   curl -s http://localhost:3000/.well-known/oauth-authorization-server
   ```

   `registration_endpoint` указывает обратно на шлюз, а остальные конечные точки — на Keycloak.

   ```json
   ...
   "registration_endpoint": "http://localhost:3000/.well-known/oauth-authorization-server/client-registration",
   "authorization_endpoint": "http://localhost:8080/realms/mcp/protocol/openid-connect/auth",
   ```

4. Зарегистрируйте клиента через эту конечную точку, чтобы убедиться в совместной работе прокси и политики из [шага 3](#dcr).

   ```sh
   curl -s -X POST http://localhost:3000/.well-known/oauth-authorization-server/client-registration \
     -H 'content-type: application/json' \
     -d '{"client_name":"mcp-inspector","redirect_uris":["http://localhost:6274/oauth/callback"],"grant_types":["authorization_code"],"response_types":["code"],"token_endpoint_auth_method":"none"}'
   ```

   Keycloak возвращает зарегистрированного клиента, включая сгенерированный `client_id`.

   ```json
   ...
   "client_id":"42b59ad1-..."
   ```

## Шаг 6: Вызовите сервер MCP с токеном {#token}

1. Запросите токен для `mcpuser`.

   ```sh
   export TOKEN="$(curl -s -X POST \
     http://localhost:8080/realms/mcp/protocol/openid-connect/token \
     -d grant_type=password -d client_id=agentgateway \
     -d username=mcpuser -d password=mcppassword -d scope=openid \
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

   Agentgateway проверяет токен по ключам Keycloak и возвращает ответ сервера MCP.

   ```
   HTTP/1.1 200 OK
   content-type: text/event-stream
   mcp-session-id: f4d2e962-ae16-4aa4-9199-7db1ed05fba9

   event: message
   data: {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2024-11-05", ... ,"serverInfo":{"name":"mcp-servers/everything","title":"Everything Reference Server","version":"2.0.0"}}}
   ```

   > [!TIP]
   > Предоставление доступа по паролю используется здесь для удобства. Настоящие клиенты MCP используют поток authorization code с PKCE, о котором шлюз сообщает через метаданные, проверенные на [шаге 5](#verify).

## Шаг 7: Ограничьте доступ по роли realm {#authorization}

Поскольку аутентификация MCP выполняется на уровне маршрута, вы можете использовать утверждения проверенного токена Keycloak в политике [авторизации]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}}).

1. Добавьте в `config.yaml` политику `authorization` рядом с `mcpAuthentication`, требующую роль realm `mcp-admin`.

   ```yaml
     policies:
       mcpAuthentication:
         mode: strict
         issuer: http://localhost:8080/realms/mcp
         audiences:
         - agentgateway
         provider:
           keycloak: {}
         resourceMetadata:
           resource: http://localhost:3000/mcp
           scopesSupported:
           - openid
           bearerMethodsSupported:
           - header
       authorization:
         rules:
         # Check for the mcp-admin realm role in the token
         - '"mcp-admin" in jwt.realm_access.roles'
   ```

2. Перезапустите agentgateway для применения политики. Поскольку `mcpuser` имеет роль `mcp-admin`, запрос из [шага 6](#token) по-прежнему проходит успешно.

   ```sh
   agentgateway -f config.yaml
   ```

3. Чтобы убедиться в применении правила, создайте пользователя без этой роли и повторите запрос.

   ```sh
   kcadm create users -r mcp \
     -s username=noroleuser -s enabled=true -s emailVerified=true \
     -s email=noroleuser@example.com -s firstName=No -s lastName=Role

   kcadm set-password -r mcp --username noroleuser --new-password mcppassword

   export NO_ROLE_TOKEN="$(curl -s -X POST \
     http://localhost:8080/realms/mcp/protocol/openid-connect/token \
     -d grant_type=password -d client_id=agentgateway \
     -d username=noroleuser -d password=mcppassword -d scope=openid \
     | jq -r .access_token)"

   curl -s -o /dev/null -w '%{http_code}\n' -X POST http://localhost:3000/mcp \
     -H "authorization: Bearer ${NO_ROLE_TOKEN}" \
     -H 'content-type: application/json' \
     -H 'accept: application/json, text/event-stream' \
     -d '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}},"id":1}'
   ```

   Токен действителен, поэтому аутентификация проходит успешно, но правило авторизации отклоняет запрос с кодом `403`.

   ```
   Created new user with id '3487ca67-...'
   403
   ```

## Подключение клиента MCP {#connect}

Направьте клиент MCP на конечную точку MCP шлюза, `http://localhost:3000/mcp`. Клиент обнаружит сервер авторизации через шлюз, зарегистрируется через проксируемую шлюзом конечную точку регистрации, проверенную на [шаге 5](#verify), и перенаправит пользователя в Keycloak для входа и предоставления согласия.

Если клиент MCP работает в браузере, также добавьте его источник в политику регистрации клиентов **Allowed Registration Web Origins** области realm. Keycloak 26.5.0 и новее отправляют заголовки CORS на конечной точке регистрации только для источников, перечисленных в этой политике.

## Запуск agentgateway и Keycloak с Docker Compose {#docker-compose}

Чтобы запустить оба компонента в контейнерах вместо запуска исполняемого файла agentgateway на хосте, используйте следующий файл Compose, разместив рядом `config.yaml` из [шага 4](#configure). Задайте `issuer` равным `http://keycloak:8080/realms/mcp`, чтобы agentgateway находил Keycloak по имени сервиса.

Файл Compose монтирует `config.yaml` только для чтения, поэтому agentgateway не может сохранить в него сгенерированный ключ сессий MCP. Перед запуском контейнеров сгенерируйте ключ в переменной среды `SESSION_KEY`, чтобы agentgateway шифровал идентификаторы сессий. Подробнее см. [Ключ сессий]({{< link-hextra path="/integrations/mcp/servers/http/#session-key" >}}).

```sh
export SESSION_KEY=$(openssl rand -hex 32)
```

```yaml
services:
  agentgateway:
    image: {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/standalone/image-tag-default.md" >}}
    ports:
      - "3000:3000"
    volumes:
      - ./config.yaml:/config.yaml:ro
    environment:
      - SESSION_KEY
    command: ["-f", "/config.yaml"]
    depends_on:
      - keycloak

  keycloak:
    image: quay.io/keycloak/keycloak:{{< reuse "agw-docs/versions/keycloak.md" >}}
    ports:
      - "8080:8080"
    environment:
      - KC_BOOTSTRAP_ADMIN_USERNAME=admin
      - KC_BOOTSTRAP_ADMIN_PASSWORD=admin
    command: start-dev
```

Поскольку имя хоста issuer различается внутри и снаружи сети Compose, токены, запрошенные у `http://localhost:8080`, содержат несовпадающее утверждение `iss`. Запрашивайте токены у `http://keycloak:8080`, например из другого контейнера в той же сети.

## Очистка {#cleanup}

Удалите контейнер Keycloak и остановите agentgateway.

```sh
docker rm -f keycloak
```

## Дополнительные сведения {#learn-more}

- [Документация Keycloak](https://www.keycloak.org/documentation)
- [Keycloak как сервер авторизации MCP](https://www.keycloak.org/securing-apps/mcp-authz-server)
- [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}})
- [Авторизация MCP]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}})
