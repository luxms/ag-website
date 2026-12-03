---
title: Аутентификация MCP
weight: 50
description: "Настройте защиту MCP-серверов с помощью OAuth 2.0 и проверки JWT."
aliases:
  - ../mcp-authn/
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

Аутентификация MCP обеспечивает защиту серверов MCP с помощью OAuth 2.0 и помогает реализовать [спецификацию авторизации MCP](https://modelcontextprotocol.io/specification/draft/basic/authorization). Agentgateway может выступать сервером ресурсов, проверять токены JWT и публиковать метаданные защищённого ресурса.

Аутентификация MCP настраивается на уровне маршрута в `policies.mcpAuthentication`. Поскольку политика выполняется на уровне маршрута, утверждения JWT из аутентификации MCP можно использовать в других политиках этого уровня: авторизации, ограничения частоты запросов и преобразований.

Аутентификация MCP использует модель аутентификации при подключении, иногда называемую *eager auth*: процедура OAuth выполняется один раз при первом подключении клиента, а не при каждом вызове инструмента. После первоначальной аутентификации токен доступа повторно используется для всех последующих запросов в рамках сеанса.

> [!NOTE]
> {{< reuse "agw-docs/snippets/mcp-policy-note.md" >}}

Существуют три сценария развёртывания.

## Прокси сервера авторизации {#authorization-server-proxy}

Agentgateway может адаптировать трафик для серверов авторизации, которые не полностью соответствуют стандартам OAuth.
Например, Keycloak публикует сертификаты на нестандартной конечной точке.

Задайте поле `provider`, чтобы адаптировать поведение agentgateway к конкретному серверу авторизации.

В этом режиме agentgateway:
- Публикует метаданные защищённого ресурса от имени сервера MCP
- Проксирует метаданные сервера авторизации и регистрацию клиентов
- Проверяет токены с помощью JWKS сервера авторизации
- Возвращает `401 Unauthorized` с соответствующими заголовками `WWW-Authenticate` для неаутентифицированных запросов

### Поддерживаемые провайдеры {#providers}

Поле `provider` принимает отображение с единственным ключом провайдера, например `provider: {keycloak: {}}`. Каждый провайдер адаптирует agentgateway к поведению соответствующего сервера авторизации, включая место публикации ключей подписи и обработку динамической регистрации клиентов (DCR).

Другие провайдеры идентификации, полностью соответствующие спецификациям OAuth 2.0, также могут работать, но не тестировались. Полные руководства по настройке каждого протестированного провайдера см. в разделе [Аутентификация и идентификация]({{< link-hextra path="/integrations/auth/" >}}).

При формировании производных URL JWKS нормализация удаляет завершающие косые черты из `issuer` перед добавлением пути, специфичного для провайдера. Это предотвращает появление `//` перед `.well-known` или `jwks` для значений issuer, которые должны заканчиваться на `/`, как у Auth0 и authentik.

| `provider` | Производный URL JWKS | Источник метаданных | Особенности поведения |
|------------|------------------|-----------------|------------------|
| [`auth0`]({{< link-hextra path="/integrations/auth/auth0" >}})  | {issuer}/.well-known/jwks.json | RFC 8414 | Добавляет первую аудиторию к конечной точке авторизации, поскольку Auth0 не поддерживает RFC 8707. |
| [`authentik`]({{< link-hextra path="/integrations/auth/authentik" >}}) | {issuer}/jwks/ | Обнаружение OIDC | Добавляет конечную точку DCR, поскольку authentik с открытым исходным кодом не реализует RFC 7591. Требуется `clientId`. |
| [`descope`]({{< link-hextra path="/integrations/auth/descope" >}}) | https://api.descope.com/{project-id}/.well-known/jwks.json | Обнаружение OIDC | Заменяет issuer для агентов на URL JWKS уровня проекта. Рекомендуется `clientId`, поскольку DCR требует ключ управления. |
| [`entra`]({{< link-hextra path="/integrations/auth/entra" >}}) | Формируется из документа обнаружения v2.0 арендатора | Обнаружение Entra v2.0 | Удаляет параметр RFC 8707 `resource` и проксирует `authorize` и `token`. Требуется `clientId`. |
| [`keycloak`]({{< link-hextra path="/integrations/auth/keycloak" >}}) | {issuer}/protocol/openid-connect/certs | Обнаружение OIDC | Проксирует DCR, поскольку Keycloak отправляет заголовки CORS на конечной точке регистрации только для источников, разрешённых политикой области. |
| [`okta`]({{< link-hextra path="/integrations/auth/okta" >}}) `*` | {issuer}/.well-known/jwks.json | Обнаружение OIDC | Добавляет первую аудиторию к конечной точке авторизации и проксирует DCR на конечную точку уровня организации. Задайте `jwks` явно. |
| Не задано | {issuer}/.well-known/jwks.json | RFC 8414 | Поведение в соответствии со стандартами без адаптаций для конкретного провайдера. |

`*` Okta публикует ключи по адресу `{issuer}/v1/keys`, а не по URL `{issuer}/.well-known/jwks.json`, который формирует agentgateway, поэтому всегда задавайте `jwks` явно. Подробнее см. [руководство по Okta]({{< link-hextra path="/integrations/auth/okta" >}}).

### Пример конфигурации {#configuration-example}

Изучите следующий пример конфигурации и описания. Политику можно настроить в веб-интерфейсе или в файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Следующие действия добавляют ту же политику `mcpAuthentication`, что и пример **Упрощённая (MCP)** на вкладке **Файл конфигурации**.

1. Создайте конфигурацию с целью MCP, но без политики аутентификации. Вы добавите политику в веб-интерфейсе.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   mcp:
     port: 3000
     targets:
     - name: tools
       stdio:
         cmd: npx
         args: ["@modelcontextprotocol/server-everything"]
   ```
2. Запустите agentgateway с этой конфигурацией.
3. Откройте [http://localhost:15000/ui/mcp/policies](http://localhost:15000/ui/mcp/policies) (**MCP** > **Policies**) и нажмите плитку **MCP authentication**.
4. В разделе **Enforcement** оставьте **Strict** в поле **Validation mode**.
5. В разделе **Signing keys** выберите **Remote URL** для **JWKS source**. Затем введите `http://localhost:7080/realms/mcp/protocol/openid-connect/certs` в поле **JWKS URL**.
6. В разделе **Token validation** введите `http://localhost:7080/realms/mcp` в поле **Issuer**. В **Audiences** введите `http://localhost:3000/mcp` и нажмите **Add**.

   {{< reuse-image src="img/ui-mcp-policy-authn-keycloak.png" srcDark="img/ui-mcp-policy-authn-keycloak-dark.png" alt="Панель MCP authentication с URL JWKS, issuer и аудиторией Keycloak" >}}

7. В разделе **Protected resource metadata** введите следующий YAML в поле **Resource metadata YAML**.
   ```yaml
   resource: http://localhost:3000/mcp
   scopesSupported:
   - read:all
   bearerMethodsSupported:
   - header
   - body
   - query
   resourceDocumentation: http://localhost:3000/stdio/docs
   resourcePolicyUri: http://localhost:3000/stdio/policies
   ```

   {{< reuse-image src="img/ui-mcp-policy-authn-keycloak-metadata.png" srcDark="img/ui-mcp-policy-authn-keycloak-metadata-dark.png" alt="Панель MCP authentication, прокрученная к YAML метаданных ресурса для настройки Keycloak" >}}

8. В форме нет поля для `provider`. Нажмите значок **Raw** (`<>`) в заголовке панели и добавьте следующие строки в конец YAML.
   ```yaml
   provider:
     keycloak: {}
   ```
9. Нажмите **Save policy**.

При сохранении сервер авторизации должен работать, поскольку agentgateway получает JWKS при загрузке политики. Если URL JWKS недоступен, сохранение завершается ошибкой `failed to load JWKS`.

Пример **На основе маршрутов** использует встроенный бэкенд `mcp`, который веб-интерфейс редактирует только как исходный YAML. Для этого примера используйте вкладку **Файл конфигурации**.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    mcpAuthentication:
      issuer: http://localhost:7080/realms/mcp
      audiences: ["http://localhost:3000/mcp"]
      jwks:
        url: http://localhost:7080/realms/mcp/protocol/openid-connect/certs
      provider:
        keycloak: {}
      resourceMetadata:
        resource: http://localhost:3000/mcp
        scopesSupported:
        - read:all
        bearerMethodsSupported:
        - header
        - body
        - query
        resourceDocumentation: http://localhost:3000/stdio/docs
        resourcePolicyUri: http://localhost:3000/stdio/policies
  targets:
  - name: tools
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
- backends:
  - mcp:
      targets:
      - name: tools
        stdio:
          cmd: npx
          args: ["@modelcontextprotocol/server-everything"]
  matches:
  - path:
      exact: /mcp
  - path:
      exact: /.well-known/oauth-protected-resource/mcp
  - path:
      exact: /.well-known/oauth-authorization-server/mcp
  - path:
      exact: /.well-known/oauth-authorization-server/mcp/client-registration
  policies:
    mcpAuthentication:
      issuer: http://localhost:7080/realms/mcp
      audiences: ["http://localhost:3000/mcp"]
      jwks:
        url: http://localhost:7080/realms/mcp/protocol/openid-connect/certs
      provider:
        keycloak: {}
      resourceMetadata:
        resource: http://localhost:3000/mcp
        scopesSupported:
        - read:all
        bearerMethodsSupported:
        - header
        - body
        - query
        resourceDocumentation: http://localhost:3000/stdio/docs
        resourcePolicyUri: http://localhost:3000/stdio/policies
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

| Параметр | Описание |
| --- | --- |
| audiences | Допустимые значения JWT `aud`. Если задано одно или несколько значений, токен должен содержать утверждение `aud`, совпадающее с одним из них. Не задавайте `audiences` или задайте пустой список, чтобы отключить проверку аудитории. Для клиентов, отправляющих токены без стабильного утверждения `aud`, не задавайте этот параметр. Для провайдеров `auth0` и `okta` оставьте `audiences` заданным. Они не поддерживают индикаторы ресурсов RFC 8707, поэтому вместо них первое значение `audiences` отправляется как параметр запроса `audience` при авторизации. Для `authentik` задайте в `audiences` идентификатор предварительно зарегистрированного клиента: authentik помещает его в утверждение `aud` токена. |
| resourceMetadata | Источник метаданных — место, откуда agentgateway получает метаданные сервера авторизации для передачи клиентам MCP. `RFC 8414` означает форму с путём `/.well-known/oauth-authorization-server/{path}`. `OIDC discovery` означает `{issuer}/.well-known/openid-configuration`, который эти провайдеры обслуживают вместо неё. Большинство из них не реализуют формат issuer с путём по RFC 8414; Keycloak 26.4.0 и новее реализует, но agentgateway продолжает использовать для него обнаружение OIDC, чтобы работали и более ранние версии. |
| resourceMetadata.authorizationServers | По умолчанию agentgateway формирует `issuer` публикуемых метаданных и адреса проксируемых конечных точек, например регистрации клиентов, по URL запроса. Если клиенты обращаются к шлюзу по внешнему URL, отличному от URL, который видит шлюз, задайте один внешний URL, например `https://mcp.example.com/mcp`. Если указан ровно один URL, agentgateway использует его как `issuer` и формирует на его основе адреса проксируемых конечных точек. |
| authorizationLocation | Источник JWT. По умолчанию agentgateway читает заголовок `Authorization` и удаляет префикс `Bearer `. Задайте один вариант: `header` (с `name` и необязательным `prefix`), `queryParameter` (с `name`), `cookie` (с `name`) или `expression` (выражение CEL, возвращающее строку токена). См. [«Чтение токена из другого источника»](#authorization-location). |
| jwks | Задайте `jwks`, чтобы заменить этот URL другой конечной точкой, локальным файлом или встроенным набором ключей. Если `jwks` не задано, agentgateway получает ключи по производному URL для вашего провайдера. |
| clientId | Задание `clientId` обходит DCR для любого провайдера: agentgateway отвечает на запросы регистрации данными этого предварительно зарегистрированного клиента, а не проксирует их серверу авторизации. Для `authentik` и `entra` это единственный способ успешной регистрации, поскольку у Entra нет конечной точки регистрации, а authentik с открытым исходным кодом не реализует RFC 7591. |
| clientSecret | Задайте `clientSecret`, если предварительно зарегистрированный клиент — конфиденциальный и сервер авторизации требует его аутентификации на конечной точке токенов, например регистрация приложения Entra на платформе **Web**. Не задавайте его для публичных клиентов, использующих только PKCE. Agentgateway добавляет секрет на серверной стороне в проксируемые запросы токенов; клиенты MCP никогда его не передают.
| matches | В конфигурации на основе маршрутов маршрут также должен соответствовать префиксу `/.well-known/oauth-authorization-server/<path>`, чтобы agentgateway мог обслуживать проксируемые метаданные и конечные точки `authorize` и `token`. Упрощённая форма `mcp` настраивает эти маршруты автоматически. |

Если клиент MCP, например MCP Inspector, работает в браузере, добавьте к маршруту политику `cors`. Браузер отправляет предварительный запрос CORS перед регистрацией клиента или вызовом `/mcp`. Без политики `cors` эти предварительные запросы завершаются ошибкой. Политика `cors` отвечает только на предварительные запросы. Запросы без действительного токена по-прежнему отклоняются.

```yaml
policies:
  cors:
    allowOrigins: ["http://localhost:6274"]
    allowHeaders: ["content-type", "authorization", "mcp-protocol-version"]
    allowMethods: ["GET", "POST", "OPTIONS"]
  mcpAuthentication:
    issuer: http://localhost:7080/realms/mcp
    # ...the rest of the mcpAuthentication policy as in the example above
```

### Чтение токена из другого источника {#authorization-location}

По умолчанию agentgateway читает JWT из заголовка `Authorization: Bearer <token>`. Если клиенты передают токен иначе, задайте `authorizationLocation`. В следующем примере шлюз читает токен из заголовка `X-Mcp-Token` и удаляет префикс `Token `.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    mcpAuthentication:
      issuer: http://localhost:7080/realms/mcp
      audiences: ["http://localhost:3000/mcp"]
      jwks:
        url: http://localhost:7080/realms/mcp/protocol/openid-connect/certs
      resourceMetadata:
        resource: http://localhost:3000/mcp
      authorizationLocation:
        header:
          name: X-Mcp-Token
          prefix: "Token "
  targets:
  - name: tools
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```

В примере используются следующие поля.

| Поле | Описание |
|-------|-------------|
| `authorizationLocation.header.name` | Заголовок запроса, в котором передаётся токен. |
| `authorizationLocation.header.prefix` | Текст, который agentgateway удаляет из значения заголовка перед проверкой токена. Указывайте и конечный пробел, если он есть. |

Чтобы читать токен из параметра запроса, cookie или выражения CEL, используйте одну из следующих форм вместо `header`.

```yaml
authorizationLocation:
  queryParameter:
    name: access_token
```

```yaml
authorizationLocation:
  cookie:
    name: mcp_token
```

```yaml
authorizationLocation:
  expression: 'request.headers["x-mcp-token"]'
```

| Поле | Описание |
|-------|-------------|
| `authorizationLocation.queryParameter.name` | Параметр запроса, в котором передаётся токен. |
| `authorizationLocation.cookie.name` | Cookie, в которой передаётся токен. |
| `authorizationLocation.expression` | Выражение CEL, возвращающее токен. Используйте эту форму для любого другого источника. |

### Добавление IdP {#adding-an-idp}

Добавление поддержки нового провайдера требует минимальных изменений кода. Чтобы добавить поддержку своего провайдера идентификации, см. [перечисление `McpIDP` в исходном коде agentgateway](https://github.com/agentgateway/agentgateway/blob/v1.8.0/crates/agentgateway/src/types/agent.rs).

## Только сервер ресурсов {#resource-server-only}

Agentgateway выступает исключительно сервером ресурсов и проверяет токены, выданные внешним сервером авторизации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Следующие действия добавляют ту же политику `mcpAuthentication`, что и пример **Упрощённая (MCP)** на вкладке **Файл конфигурации**.

1. Создайте конфигурацию с целью MCP, но без политики аутентификации. Вы добавите политику в веб-интерфейсе.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   mcp:
     port: 3000
     targets:
     - name: tools
       stdio:
         cmd: npx
         args: ["@modelcontextprotocol/server-everything"]
   ```
2. Запустите agentgateway с этой конфигурацией.
3. Откройте [http://localhost:15000/ui/mcp/policies](http://localhost:15000/ui/mcp/policies) (**MCP** > **Policies**) и нажмите плитку **MCP authentication**.
4. В разделе **Enforcement** оставьте **Strict** в поле **Validation mode**.
5. В разделе **Signing keys** выберите **Remote URL** для **JWKS source**. Затем введите `http://localhost:9000/.well-known/jwks.json` в поле **JWKS URL**.
6. В разделе **Token validation** введите `http://localhost:9000` в поле **Issuer**. В **Audiences** введите `http://localhost:3000/mcp` и нажмите **Add**.

   {{< reuse-image src="img/ui-mcp-policy-authn-resource-server.png" srcDark="img/ui-mcp-policy-authn-resource-server-dark.png" alt="Панель MCP authentication с URL JWKS localhost:9000, issuer и аудиторией" >}}

7. В разделе **Protected resource metadata** введите следующий YAML в поле **Resource metadata YAML**.
   ```yaml
   resource: http://localhost:3000/mcp
   scopesSupported:
   - read:all
   bearerMethodsSupported:
   - header
   - body
   - query
   ```

   {{< reuse-image src="img/ui-mcp-policy-authn-resource-server-metadata.png" srcDark="img/ui-mcp-policy-authn-resource-server-metadata-dark.png" alt="Панель MCP authentication, прокрученная к YAML метаданных ресурса для настройки сервера ресурсов" >}}

8. Нажмите **Save policy**.

При сохранении сервер авторизации должен работать, поскольку agentgateway получает JWKS при загрузке политики. Если URL JWKS недоступен, сохранение завершается ошибкой `failed to load JWKS`.

Пример **На основе маршрутов** использует встроенный бэкенд `mcp`, который веб-интерфейс редактирует только как исходный YAML. Для этого примера используйте вкладку **Файл конфигурации**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    mcpAuthentication:
      issuer: http://localhost:9000
      audiences: ["http://localhost:3000/mcp"]
      jwks:
        url: http://localhost:9000/.well-known/jwks.json
      resourceMetadata:
        resource: http://localhost:3000/mcp
        scopesSupported:
        - read:all
        bearerMethodsSupported:
        - header
        - body
        - query
  targets:
  - name: tools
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
- backends:
  - mcp:
      targets:
      - name: tools
        stdio:
          cmd: npx
          args: ["@modelcontextprotocol/server-everything"]
  matches:
  - path:
      exact: /mcp
  - path:
      exact: /.well-known/oauth-protected-resource/mcp
  policies:
    mcpAuthentication:
      issuer: http://localhost:9000
      audiences: ["http://localhost:3000/mcp"]
      jwks:
        url: http://localhost:9000/.well-known/jwks.json
      resourceMetadata:
        resource: http://localhost:3000/mcp
        scopesSupported:
        - read:all
        bearerMethodsSupported:
        - header
        - body
        - query
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

## Режим аутентификации {#authentication-mode}

Поле `mode` определяет, как agentgateway обрабатывает запросы без действительных учётных данных. Поддерживаются следующие режимы:

| Режим | Поведение |
|------|----------|
| `strict` (по умолчанию) | Должен присутствовать действительный токен, выданный настроенным издателем. Запросы без действительного токена отклоняются с `401 Unauthorized`. |
| `optional` | Если токен присутствует, он проверяется. Запросы без токена разрешаются. |
| `permissive` | Запросы никогда не отклоняются на основании аутентификации. |

Следующий пример задаёт режим `permissive`:

```yaml
policies:
  mcpAuthentication:
    mode: permissive
    issuer: http://localhost:9000
    audiences: ["http://localhost:3000/mcp"]
    jwks:
      url: http://localhost:9000/.well-known/jwks.json
    resourceMetadata:
      resource: http://localhost:3000/mcp
      scopesSupported:
      - read:all
```

## Проверка утверждений JWT {#jwt-claim-validation}

По умолчанию agentgateway требует наличия утверждения `exp` (срок действия) в каждом JWT. Чтобы изменить набор обязательных утверждений, задайте поле `jwtValidationOptions.requiredClaims`. Поддерживаются следующие зарегистрированные утверждения RFC 7519: `exp`, `nbf`, `aud`, `iss` и `sub`. Любое другое указанное имя, например `iat` или пользовательское утверждение, игнорируется с записью предупреждения в журнал.

> [!NOTE]
> Поле `requiredClaims` определяет, какие утверждения должны присутствовать, и не управляет проверкой значений. Если токен содержит `exp` или `nbf`, agentgateway проверяет значение. Утверждение `iss` обязательно и должно совпадать с `issuer`. Если задано `audiences`, утверждение `aud` обязательно и должно совпадать с одним из значений независимо от наличия `aud` в `requiredClaims`. Если `audiences` не задано, значение `aud` не проверяется, а включение `aud` в `requiredClaims` требует только его наличия. Например, просроченный токен отклоняется по значению `exp`, даже если `exp` не указано в `requiredClaims`. Для `sub` проверяется только наличие. Это поле не проверяет значения пользовательских утверждений. Чтобы проверять значение такого утверждения, используйте [политику авторизации]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}}).

Некоторые провайдеры идентификации выдают токены без `exp`. Чтобы принимать такие токены, задайте `requiredClaims` как пустой список.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    mcpAuthentication:
      issuer: http://localhost:9000
      audiences: ["http://localhost:3000/mcp"]
      jwks:
        url: http://localhost:9000/.well-known/jwks.json
      jwtValidationOptions:
        requiredClaims: []
      resourceMetadata:
        resource: http://localhost:3000/mcp
        scopesSupported:
        - read:all
  targets:
  - name: tools
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```

Чтобы требовать дополнительные утверждения, например `aud` и `sub` вместе с `exp`, перечислите каждое из них.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    mcpAuthentication:
      issuer: http://localhost:9000
      audiences: ["http://localhost:3000/mcp"]
      jwks:
        url: http://localhost:9000/.well-known/jwks.json
      jwtValidationOptions:
        requiredClaims:
        - exp
        - aud
        - sub
      resourceMetadata:
        resource: http://localhost:3000/mcp
        scopesSupported:
        - read:all
  targets:
  - name: tools
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```

## Сквозная передача {#passthrough}

Если сервер MCP уже реализует аутентификацию OAuth, дополнительная конфигурация не требуется. Agentgateway передаёт запросы без изменений.
