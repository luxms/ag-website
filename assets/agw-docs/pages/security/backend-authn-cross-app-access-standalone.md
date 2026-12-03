## О методе {#about}

Метод аутентификации в бэкенде `crossAppAccess` реализует [OAuth Identity Assertion Authorization Grant](https://datatracker.ietf.org/doc/draft-ietf-oauth-identity-assertion-authz-grant/), также называемый ID-JAG или Cross App Access (XAA). Agentgateway вызывает API другого приложения от имени аутентифицированного конечного пользователя, не требуя от него интерактивного входа в это приложение. Это распространено в агентных сценариях, где агент обращается к API других приложений от имени пользователя, например для доступа к серверам MCP с правами конкретного пользователя ([корпоративно управляемая авторизация MCP](https://modelcontextprotocol.io/extensions/auth/enterprise-managed-authorization)).

Шлюз действует как конфиденциальный клиент OAuth и выполняет двухэтапный обмен при каждом вызове бэкенда:

1. **Аутентификация пользователя.** Входящий запрос содержит ID-токен OIDC пользователя, проверяемый {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[политикой `jwtAuth`]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[политикой `jwtAuth`]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}){{< /version >}}. Проверенный токен становится субъектом обмена. Политика `jwtAuth` должна проверять ID-токен OIDC, а не произвольный токен доступа, поскольку провайдер удостоверений ожидает именно ID-токен в качестве субъекта.
2. **Обмен токена.** Шлюз последовательно выполняет два обмена:
   1. **Обмен токенами RFC 8693.** Шлюз обращается к серверу авторизации провайдера удостоверений (IdP) пользователя с обменом [RFC 8693](https://datatracker.ietf.org/doc/html/rfc8693) и получает утверждение ID-JAG, привязанное к серверу авторизации ресурса.
   2. **Разрешение JWT-bearer RFC 7523.** Шлюз предъявляет ID-JAG серверу авторизации ресурса через разрешение JWT-bearer [RFC 7523](https://datatracker.ietf.org/doc/html/rfc7523) и получает Bearer-токен доступа с областью действия API целевого приложения.
3. **Добавление и кеширование.** Bearer-токен добавляется как `Authorization: Bearer <token>` к запросу вышестоящему сервису и кешируется до момента незадолго перед истечением срока действия.

```mermaid
flowchart LR
    Client -- ID token --> AGW[Agentgateway]
    AGW -- "(a) token exchange" --> IdP[Identity provider]
    IdP -- ID-JAG --> AGW
    AGW -- "(b) jwt-bearer grant" --> RAS[Resource authorization server]
    RAS -- access token --> AGW
    AGW -- "Authorization: Bearer<br>access token" --> API[Downstream API]
```

Cross App Access отличается от [обмена токенами OAuth]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/standard/" >}}) пересечением границы доверия: IdP и сервер авторизации ресурса — разные стороны, поэтому шлюз выполняет два обмена и имеет две регистрации клиента, по одной на каждой конечной точке токенов. Для одноэтапного обмена на одном сервере авторизации используйте `oauthTokenExchange`.

## Перед началом работы {#before-you-begin}

Следующее руководство запускает полный поток Cross App Access локально: контейнер Keycloak выступает и IdP, и сервером авторизации ресурса.

1. Убедитесь, что установлены следующие инструменты.

   - [Исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}})
   - [Docker](https://docs.docker.com/get-docker/)
   - `python3` и `curl`

2. Клонируйте [репозиторий agentgateway](https://github.com/agentgateway/agentgateway) и перейдите к скриптам настройки примера.

   ```sh
   git clone https://github.com/agentgateway/agentgateway.git
   cd agentgateway/examples/traffic-cross-app-access/keycloak
   ```

## Локальный пример {#local-example}

В примере Keycloak работает как IdP для аутентификации пользователя и как сервер авторизации для обмена токенами.

### Настройка Keycloak в качестве IdP {#set-up-keycloak-as-the-idp}

Запустите и настройте локальный Keycloak с поддержкой выдачи ID-JAG. Демонстрация использует сборку Keycloak с экспериментальной возможностью `identity-assertion-jwt`, упакованную в образ контейнера `ceposta/keycloak:id-jag`.

1. Запустите Keycloak на порту `8480`. Внутри и снаружи контейнера используется один порт, чтобы URL издателя токена везде совпадал: этого требует тестовая инсталляция, ссылающаяся на себя.

   ```sh
   docker run --name kc-idjag --rm -d -p 8480:8480 \
     -e KC_BOOTSTRAP_ADMIN_USERNAME=admin -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
     ceposta/keycloak:id-jag start-dev --http-port=8480
   ```

2. Дождитесь готовности Keycloak. Запуск может занять несколько минут, например если платформа образа отличается от вашей машины и используется эмуляция.

   ```sh
   until [ "$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8480/realms/master)" = "200" ]; do sleep 5; done; echo "Keycloak ready"
   ```

3. Настройте Keycloak с демонстрационной областью. Скрипт создаёт область `idjag-demo`, пользователя `alice`/`alice`, `agent-client` (запрашивающий клиент шлюза, создающий ID-JAG через обмен токенами) и `resource-client` (клиент сервера авторизации ресурса, принимающий ID-JAG через разрешение JWT-bearer).

   ```sh
   KCADM="$PWD/docker/kcadm.sh" ./configure-keycloak.sh
   ```

   Пример вывода:

   ```
   Keycloak configured:
     realm         : idjag-demo
     user          : alice / alice
     agent-client  : agent-secret     (requesting app; mints ID-JAG via token exchange)
     resource-client: resource-secret (resource AS; consumes ID-JAG via jwt-bearer)
     IdP           : self-idjag       (self-referential JWT_AUTHORIZATION_GRANT)
   ```

4. Разрешите доступ к области по HTTP. При работе Keycloak в Docker запросы через сопоставление портов могут считаться внешними и отклоняться с ошибкой `HTTPS required`.

   ```sh
   ./docker/kcadm.sh update realms/idjag-demo -s sslRequired=NONE
   ```

5. Запустите эхо-бэкенд, играющий роль API целевого приложения. Он возвращает полученные заголовки запроса, чтобы вы могли проверить токен, переданный шлюзом.

   ```sh
   python3 echo-backend.py &
   ```

### Настройка шлюза {#configure-the-gateway}

Запустите agentgateway с политикой Cross App Access.

1. Изучите конфигурацию шлюза.
   
   - `jwtAuth` проверяет входящий ID-токен OIDC.
   - `crossAppAccess` настраивает две конечные точки токенов:
     - `identityProvider` аутентифицируется как `agent-client`.
     - `resourceAuthorizationServer` аутентифицируется как `resource-client`.
   - `audience` должно совпадать с идентификатором ресурса, с которым зарегистрирован клиент ресурса.

   {{% github-yaml url="https://agentgateway.dev/examples/traffic-cross-app-access/keycloak/gateway.yaml" %}}

2. Экспортируйте секреты клиентов, читаемые конфигурацией из переменных окружения, и запустите шлюз. При запуске шлюз получает JWKS области, поэтому сначала настройте Keycloak.

   ```sh
   export KC_AGENT_SECRET=agent-secret KC_RESOURCE_SECRET=resource-secret
   agentgateway -f ./gateway.yaml
   ```

### Проверка обмена {#verify-the-exchange}

Отправьте запрос через шлюз от имени демонстрационного пользователя и убедитесь, что API целевого приложения получает другой токен доступа, предназначенный бэкенду.

1. В другом терминале получите ID-токен OIDC пользователя alice из Keycloak. Это входящие учётные данные и субъект обмена.

   ```sh
   ID_TOKEN=$(curl -s -X POST "http://localhost:8480/realms/idjag-demo/protocol/openid-connect/token" \
     -d grant_type=password -d client_id=agent-client -d client_secret=agent-secret \
     -d username=alice -d password=alice -d scope=openid \
     | python3 -c 'import sys,json;print(json.load(sys.stdin)["id_token"])')
   echo "${ID_TOKEN:0:40}..."
   ```

2. Отправьте запрос шлюзу с ID-токеном. Шлюз проверит его, выполнит двухэтапный обмен в Keycloak и передаст запрос эхо-бэкенду с полученным токеном доступа. Команда декодирует токен, полученный бэкендом.

   ```sh
   curl -s http://localhost:3030/todos -H "Authorization: Bearer $ID_TOKEN" | python3 -c '
   import sys,json,base64
   d=json.load(sys.stdin)
   tok=(d["headers"].get("authorization") or d["headers"].get("Authorization")).split()[1]
   p=json.loads(base64.urlsafe_b64decode(tok.split(".")[1]+"=="))
   print("backend received a", p["typ"], "token for", p["preferred_username"],
         "| azp:", p["azp"], "| scope:", p["scope"])'
   ```

   В примере вывода бэкенд получил Bearer-токен доступа для `alice`, авторизованный для стороны `resource-client` с областью `todos.read`. Входящий ID-токен удалён и не попал в бэкенд.

   ```
   backend received a Bearer token for alice | azp: resource-client | scope: email todos.read profile
   ```

3. Убедитесь, что шлюз отклоняет запросы без допустимого ID-токена до начала обмена.

   ```sh
   curl -s -o /dev/null -w "no token   -> %{http_code}\n" http://localhost:3030/todos
   curl -s -o /dev/null -w "bad token  -> %{http_code}\n" http://localhost:3030/todos -H "Authorization: Bearer not.a.jwt"
   ```

   Пример вывода:

   ```
   no token   -> 400
   bad token  -> 401
   ```

   При сбое обмена запрос отклоняется. Если agentgateway не может обратиться к конечной точке токенов или она не отвечает за 10 секунд по умолчанию, запрос завершается ошибкой и не поступает в целевое API.{{< version include-if="1.5.x" >}} Статус ответа — `500 Internal Server Error`.{{< /version >}}{{< version exclude-if="1.5.x" >}} Статус ответа — `502 Bad Gateway`.{{< /version >}}

4. По завершении удалите демонстрационные ресурсы. Команда `lsof` останавливает фоновый эхо-бэкенд на порту `9000` и шлюз на порту `3030`.

   ```sh
   docker rm -f kc-idjag
   lsof -ti tcp:9000,3030 | xargs kill
   ```

## Проверка с размещёнными провайдерами {#try-it-against-hosted-providers}

[Примеры `traffic-cross-app-access`](https://github.com/agentgateway/agentgateway/tree/main/examples/traffic-cross-app-access) в репозитории agentgateway включают ещё две демонстрации той же политики с настоящими раздельными доменами доверия.

### xaa.dev

Пример [`xaa-dev`](https://github.com/agentgateway/agentgateway/tree/main/examples/traffic-cross-app-access/xaa-dev) использует общедоступную площадку [xaa.dev](https://xaa.dev): размещённый IdP IdenX выдаёт ID-JAG, а размещённый сервер авторизации ресурса защищает Todo API. Регистрация бесплатна, интерактивный вход создаёт входящий ID-токен. Конечные точки обмена используют форму хоста `https://`, а бэкенд маршрута — `host:port` с явно заданной политикой `backendTLS`.

### Okta и Auth0 {#okta-and-auth0}

Пример [`okta-auth0`](https://github.com/agentgateway/agentgateway/tree/main/examples/traffic-cross-app-access/okta-auth0) использует корпоративную схему с Okta как IdP (ранний доступ Cross App Access) и Auth0 как сервером авторизации ресурса (бета-версия XAA).

## Справочник конфигурации {#configuration-reference}

Таблица описывает наиболее распространённые поля `crossAppAccess`. Полный набор полей см. в [справочнике конфигурации]({{< link-hextra path="/reference/configuration/" >}}).

| Поле | Описание |
| -- | -- |
| `identityProvider` | Конечная точка токенов сервера авторизации IdP пользователя. Agentgateway отправляет аутентифицированный ID-токен как `subject_token` RFC 8693. Задайте конечную точку через `host` в формате `host:port` либо `https://host` для автоматического включения TLS и укажите `path` конечной точки токенов (по умолчанию `/`). Можно добавить необязательные `policies` соединения, например `backendTLS`. |
| `resourceAuthorizationServer` | Конечная точка токенов сервера авторизации ресурса, той же структуры, что `identityProvider`. На этом этапе используется разрешение JWT-bearer RFC 7523 с ID-JAG, полученным от IdP, в качестве утверждения. Это отдельная регистрация клиента, отличная от регистрации в IdP. |
| `clientAuth` | Аутентификация клиента для каждой конечной точки токенов. Поддерживаются `clientSecretBasic`, `clientSecretPost` и `privateKeyJwt`. |
| `subjectToken` | Необязательное поле. `source` определяет, откуда agentgateway читает учётные данные субъекта. По умолчанию это заголовок `Authorization` с префиксом `Bearer`. Политика `jwtAuth` на том же маршруте удаляет заголовок `Authorization` после проверки токена. Чтобы прочитать уже проверенный токен, задайте `source.expression` равным `jwt.rawToken.unredacted()`. В `tokenType` укажите URI типа токена по RFC 8693, например `urn:ietf:params:oauth:token-type:access_token`. По умолчанию используется ID-токен OpenID Connect. |
| `audience` | Обязательный идентификатор сервера авторизации ресурса. Выданный ID-JAG привязан к этому значению. |
| `resources` | Необязательные идентификаторы защищённых ресурсов или API ([RFC 8707](https://datatracker.ietf.org/doc/html/rfc8707)), отправляемые на этапе обмена токенами. Задавайте явно, если их ожидает сервер авторизации. |
| `scopes` | Необязательные области доступа, запрашиваемые на этапе IdP. Сервер авторизации может предоставить подмножество. Это верхняя граница областей доступа для ID-JAG. |
| `accessTokenScopes` | Необязательные области доступа на этапе сервера авторизации ресурса при обмене ID-JAG на токен доступа. Если не задано, на обоих этапах отправляется `scopes`. Пустой список отключает параметр `scope` на этом этапе. Область, отсутствующая в `scopes`, скорее всего будет отклонена как `invalid_scope`, поскольку ID-JAG получает только области из `scopes`. Подробнее см. [Отдельная настройка областей токена доступа](#access-token-scopes). |
| `cache` | Необязательные настройки кеша токенов. По умолчанию кеш в памяти на 8192 записи. Задайте `cache.defaultTtl` как запасное время, если в ответе нет `expires_in` (по умолчанию `300s`), или `cache.maxEntries: 0` для отключения кеширования. Длительность кеширования ограничена утверждением JWT `exp` токена субъекта, если оно есть. |

## Отдельная настройка областей токена доступа {#access-token-scopes}

По умолчанию Cross App Access отправляет `scope` при обоих обменах: IdP при запросе ID-JAG и серверу авторизации ресурса при обмене ID-JAG на токен доступа. Серверы авторизации по-разному относятся ко второму `scope`. Keycloak использует его для запроса необязательных областей клиента, как в локальном примере на странице. Другие, включая Okta Custom Authorization Server, вообще отклоняют запрос получения токена с параметром `scope`, поскольку утверждение области доступа самого ID-JAG уже определяет разрешённый набор.

Задайте `accessTokenScopes` для независимого управления вторым этапом.

| `accessTokenScopes` | Что отправляет agentgateway |
| -- | -- |
| Не задано | `scopes` на обоих этапах. Поведение по умолчанию. |
| `[]` | На этапе получения токена нет параметра `scope`. Используйте с сервером авторизации, отклоняющим этот параметр. |
| Список областей доступа | Указанные области на этапе получения токена и `scopes` на этапе IdP. |

В следующем примере шлюз запрашивает `todos.read` у IdP и не отправляет `scope` при обмене ID-JAG.

```yaml
crossAppAccess:
  audience: https://resource.idjag.demo
  scopes:
  - todos.read
  accessTokenScopes: []
```

ID-JAG получает только области, одобренные IdP из `scopes`; этот набор ограничивает этап получения токена. Запрос дополнительных областей, скорее всего, завершится ошибкой `invalid_scope`. Agentgateway записывает предупреждение при запуске, если `accessTokenScopes` содержит область, отсутствующую в `scopes`, но не отклоняет конфигурацию, поскольку IdP вправе предоставить больше запрошенного.

## Аутентификация клиента JWT с закрытым ключом {#private-key-jwt-client-authentication}

Корпоративные IdP, например Okta, часто требуют метод аутентификации клиента `privateKeyJwt`, при котором шлюз использует подписанное утверждение JWT вместо секрета клиента. Поскольку конечные точки токенов задаются ссылками на бэкенды, а не простыми URL, `privateKeyJwt` требует явно заданного `assertionAudience`.

```yaml
clientAuth:
  clientId: gateway-at-chat
  method: privateKeyJwt
  signingKey:
    file: /path/to/signing-key.pem
  alg: RS256  # one of RS256/RS384/RS512/ES256/ES384
  kid: my-signing-key  # optional `kid` header
  assertionAudience: https://chat.example.com/oauth2/token
```

## Ограничения {#limitations}

Следующие части проекта Identity Assertion Authorization Grant пока не поддерживаются:

- Токены DPoP, привязанные к отправителю (RFC 9449).
- Обнаружение конечных точек `.well-known` (RFC 8414; точки нужно задавать явно).
- SAML или refresh-токены как типы субъекта (используются только ID-токены OIDC).

## Дальнейшие действия {#next-steps}

- Обменивайте входящие учётные данные на токен конкретного бэкенда на одном сервере авторизации через [обмен токенами OAuth]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/standard/" >}}).
- Проверяйте входящие JWT политикой {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации JWT]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации JWT]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}){{< /version >}}.
