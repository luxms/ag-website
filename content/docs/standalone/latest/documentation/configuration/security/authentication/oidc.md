---
title: Аутентификация браузера OIDC
weight: 60
description: "Включите аутентификацию OpenID Connect в браузере с зашифрованными файлами cookie сеанса."
aliases:
  - ../oidc/
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

Аутентификация браузера OIDC предоставляет встроенный вход OpenID Connect для браузерных клиентов. По умолчанию неаутентифицированные переходы по страницам направляются на страницу входа провайдера удостоверений, а запросы fetch получают `401 Unauthorized`. Вы также можете сначала направлять переходы на локальную страницу входа и добавить локальную конечную точку выхода для очистки сеанса шлюза. После успешной аутентификации сеанс поддерживается зашифрованными файлами cookie. Для доступа небраузерных клиентов к тем же маршрутам политика также может принимать bearer-токены.

Политика OIDC использует OAuth 2.0 Authorization Code Flow с PKCE (Proof Key for Code Exchange) для безопасной аутентификации браузеров без отдельного прокси вроде oauth2-proxy.

## Обзор {#about}

Следующая диаграмма показывает процесс аутентификации OIDC между браузером, agentgateway и провайдером удостоверений.

```mermaid
sequenceDiagram
    autonumber
    participant Browser
    participant AGW as Agentgateway
    participant IdP as Identity Provider

    Browser->>AGW: Request protected resource
    AGW->>AGW: No valid session cookie found
    AGW->>Browser: 302 Redirect to IdP login<br/>(with PKCE code_challenge)
    Browser->>IdP: Follow redirect to login page
    IdP->>Browser: Display login form
    Browser->>IdP: Submit credentials
    IdP->>Browser: 302 Redirect to redirectURI<br/>(with authorization code)
    Browser->>AGW: GET /oauth/callback?code=...
    AGW->>IdP: Exchange code for ID token<br/>(with PKCE code_verifier)
    IdP->>AGW: Return ID token
    AGW->>AGW: Validate ID token with JWKS
    AGW->>Browser: Set encrypted session cookie<br/>and redirect to original resource
    Browser->>AGW: Request with session cookie
    AGW->>AGW: Decrypt and validate cookie
    AGW->>Browser: Return protected resource
```

* **Шаги 1–3: неаутентифицированный запрос**. Если переход браузера не содержит действительного cookie сеанса, шлюз перенаправляет пользователя на страницу входа провайдера.
* **Шаги 4–6: вход**. Пользователь проходит аутентификацию у провайдера удостоверений.
* **Шаги 7–8: обратный вызов**. После входа провайдер перенаправляет пользователя на `redirectURI` с кодом авторизации.
* **Шаги 9–11: обмен токенами**. Шлюз обменивает код авторизации на ID-токен с помощью PKCE.
* **Шаги 12–15: cookie сеанса**. Шлюз устанавливает зашифрованный cookie сеанса с утверждениями ID-токена. Последующие запросы используют его.

### Переходы и запросы fetch {#navigation-and-fetch-requests}

Шлюз читает отправленный браузером заголовок `Sec-Fetch-Mode`, чтобы отличать переход по странице от запроса скрипта.

- Запросы с `Sec-Fetch-Mode`, равным `cors`, `no-cors`, `same-origin` или `websocket`, например вызовы `fetch()`, получают `401 Unauthorized` вместо перенаправления к провайдеру.
- Если задано `login.redirect`, ответ `401` также содержит заголовок `Location` с этой страницей, позволяя приложению направить туда пользователя. Подробнее см. [Собственная страница входа и выход](#custom-login-page-and-logout).
- Запросы без `Sec-Fetch-Mode`, например `curl`, считаются переходами и перенаправляются.
- Предварительные запросы CORS не проходят аутентификацию, поскольку браузеры отправляют их без cookie. Предварительный запрос использует метод `OPTIONS` и заголовки `Origin` и `Access-Control-Request-Method`. Шлюз передаёт запрос бэкенду без перенаправления и ответа `401`. Если у маршрута есть политика `cors`, на предварительный запрос отвечает эта политика.

Значение `permissive` поля `credentials` меняет эти правила. Неаутентифицированные запросы, не являющиеся переходами, проходят к следующим политикам вместо ответа `401`. Запрос без `Sec-Fetch-Mode` считается переходом только при наличии `text/html` в `Accept`. Подробнее см. [Bearer-токены для API-клиентов](#bearer-id-tokens).

### Файлы cookie сеанса {#session-cookies}

Учитывайте следующие особенности файлов cookie сеанса.

- Файлы cookie сеанса зашифрованы и защищены от изменения.
- Данные cookie сеанса сжимаются только при уменьшении размера. Это помогает ID-токенам с большим набором утверждений укладываться в ограничения браузера.
- Файлы cookie, записанные до появления сжатия, продолжают декодироваться.
- Защищённый ответ может включать собственные cookie и cookie сеанса OIDC.
- Шлюз всегда запрашивает область `openid` для получения ID-токена.
- По умолчанию cookie сеанса действует 7 дней. Измените срок через `sessionTtl`, например `12h`. Сеанс никогда не действует дольше ID-токена.
- Если провайдер возвращает токен обновления, он сохраняется в отдельном зашифрованном cookie. Сеанс браузера обновляется при истечении ID-токена. Добавьте область `offline_access`, если провайдер требует её для выдачи токенов обновления.
- Ответ обновления должен содержать новый ID-токен с тем же `sub`. Если провайдер не вернул ID-токен или вернул токен другого субъекта, пользователю нужно войти снова.
- Шлюз автоматически использует PKCE для защиты от перехвата кода авторизации.

## Конфигурация {#configuration}

Добавьте к маршруту политику `oidc` для защиты браузерной аутентификацией OIDC.

Если настроена политика `oidc`, agentgateway требует переменную окружения `OIDC_COOKIE_SECRET` для шифрования cookie сеанса. Задайте ключ AES-256 ровно из 64 шестнадцатеричных символов. С другим форматом, например более коротким ключом или строкой base64, шлюз не запустится. Сгенерируйте ключ до запуска шлюза, как показано в следующем примере.

```bash
export OIDC_COOKIE_SECRET="$(python3 -c 'import os; print(os.urandom(32).hex())')"
```

Сохраните ключ. Cookie сеанса можно прочитать только с тем ключом, которым она зашифрована. Если шлюз перезапустится с другим ключом, всем пользователям придётся повторно войти через провайдера удостоверений. Сгенерируйте ключ один раз, сохраните его как секрет и передайте всем репликам шлюза, обслуживающим одних и тех же пользователей.

Политику `oidc` можно настроить через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия добавляют ту же политику `oidc`, что и пример **Упрощённая конфигурация (LLM)** на вкладке **Файл конфигурации**.

1. Создайте конфигурацию с моделью LLM без политики OIDC. Политику вы добавите через веб-интерфейс.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   ```
2. Запустите agentgateway с этой конфигурацией в оболочке с заданной `OIDC_COOKIE_SECRET`. Иначе сохранение завершится ошибкой `OIDC_COOKIE_SECRET is required`.
3. Откройте [http://localhost:15000/ui/llm/policies](http://localhost:15000/ui/llm/policies) (**LLM** > **Policies**) и нажмите плитку **OIDC**.
4. В разделе **Provider** заполните следующие поля.
   1. В подсказках **Issuer** нажмите **Keycloak**. Появится `http://localhost:7080/realms/{realm}`. Замените `{realm}` на `agentgateway`.
   2. Оставьте **Discovery** в **Provider metadata** и значение **None** по умолчанию в **Discovery override**.
5. В разделе **Client** введите следующие значения.
   1. **Client ID**: `agentgateway-browser`
   2. **Client secret**: `agentgateway-secret`
   3. **Redirect URI**: `http://localhost:3000/oauth/callback`
6. В разделе **Scopes** нажмите подсказки `profile` и `email`.

   {{< reuse-image src="img/ui-llm-policy-oidc.png" srcDark="img/ui-llm-policy-oidc-dark.png" alt="Панель политики OIDC с идентификатором и секретом клиента, URI перенаправления и областями profile и email" >}}

7. Нажмите **Save policy**. Провайдер удостоверений должен работать: agentgateway получает документ обнаружения при загрузке политики. Если издатель недоступен, сохранение завершится ошибкой `failed to decode oidc discovery response`.

Веб-интерфейс записывает секрет клиента открытым текстом, как на вкладке **Файл конфигурации**. Политику OIDC также можно добавить в **Route policies** маршрута в **Traffic** > **Routes**. Страница **MCP** > **Policies** не содержит OIDC, поэтому для примера **Упрощённая конфигурация (MCP)** используйте вкладку **Файл конфигурации**.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    oidc:
      issuer: http://localhost:7080/realms/agentgateway
      clientId: agentgateway-browser
      clientSecret: agentgateway-secret
      redirectURI: http://localhost:3000/oauth/callback
      scopes:
      - profile
      - email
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
    oidc:
      issuer: http://localhost:7080/realms/agentgateway
      clientId: agentgateway-browser
      clientSecret: agentgateway-secret
      redirectURI: http://localhost:3000/oauth/callback
      scopes:
      - profile
      - email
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
- backends:
  - host: localhost:18080
  matches:
  - path:
      pathPrefix: /
  policies:
    oidc:
      issuer: http://localhost:7080/realms/agentgateway
      clientId: agentgateway-browser
      clientSecret: agentgateway-secret
      redirectURI: http://localhost:3000/oauth/callback
      scopes:
      - profile
      - email
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

### Пример Keycloak {#keycloak-example}

Изучите следующий пример для провайдера удостоверений Keycloak.

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    oidc:
      issuer: http://keycloak.example.com/realms/myrealm
      clientId: agentgateway-browser
      clientSecret: my-client-secret
      redirectURI: http://localhost:3000/oauth/callback
      scopes:
      - profile
      - email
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
    oidc:
      issuer: http://keycloak.example.com/realms/myrealm
      clientId: agentgateway-browser
      clientSecret: my-client-secret
      redirectURI: http://localhost:3000/oauth/callback
      scopes:
      - profile
      - email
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
- backends:
  - host: localhost:18080
  matches:
  - path:
      pathPrefix: /
  policies:
    oidc:
      issuer: http://keycloak.example.com/realms/myrealm
      clientId: agentgateway-browser
      clientSecret: my-client-secret
      redirectURI: http://localhost:3000/oauth/callback
      scopes:
      - profile
      - email
```
{{< /tab >}}
{{< tab name="Пример traffic-oidc" >}}
Полную рабочую настройку с файлом Compose, запускающим готовый локальный Keycloak, см. в [примере `traffic-oidc`](https://github.com/agentgateway/agentgateway/tree/v1.8.0/examples/traffic-oidc) репозитория agentgateway.

{{% github-yaml url="https://raw.githubusercontent.com/agentgateway/agentgateway/v1.8.0/examples/traffic-oidc/config.yaml" %}}
{{< /tab >}}
{{< /tabs >}}

## Собственная страница входа и выход {#custom-login-page-and-logout}

Используйте `login`, чтобы показать страницу входа приложения до обращения к провайдеру, и `logout` для добавления выхода с очисткой сеанса шлюза. Блоки настраиваются независимо. Следующий пример включает оба. Значения по умолчанию и требования к путям см. в разделе [Поля](#fields).

```yaml
policies:
  oidc:
    issuer: http://localhost:7080/realms/agentgateway
    clientId: agentgateway-browser
    clientSecret: agentgateway-secret
    redirectURI: http://localhost:3000/oauth/callback
    login:
      path: /auth/login
      redirect: /login
    logout:
      path: /auth/logout
      redirect: /login
```

Для этого примера предоставьте `/login` и его ресурсы на публичных маршрутах без OIDC. На странице разместите ссылку на `/auth/login`, сохраняя параметр `returnTo`. Например, для `/login?returnTo=%2Fapp` ссылка входа — `/auth/login?returnTo=%2Fapp`.

Для выхода используйте форму `POST` того же источника, как в следующем примере.

```html
<form method="post" action="/auth/logout">
  <button type="submit">Sign out</button>
</form>
```

> [!IMPORTANT]
> Откройте адрес назначения выхода через маршрут или политику без OIDC. Если он защищён, следующий запрос снова запускает вход. Сеанс пользователя у провайдера всё ещё активен, поэтому вход может выполниться без запроса, создавая впечатление, что выход не сработал.

## Bearer-токены для API-клиентов {#bearer-id-tokens}

По умолчанию политика OIDC принимает только сеанс браузера, созданный её процессом входа. Для небраузерных клиентов, например CLI или скрипта, задайте `credentials`. Используйте одно из следующих значений.

| Значение | Поведение |
|-------|----------|
| `session` | По умолчанию, кроме `ui.policies.oidc`. Политика принимает только сеансы браузера. Заголовок `Authorization` игнорируется. |
| `sessionOrBearer` | Значение по умолчанию для `ui.policies.oidc`. Политика также принимает bearer JWT от своего провайдера удостоверений в заголовке `Authorization: Bearer <token>`. Недействительный bearer-токен отклоняется с ответом `401 Unauthorized`. |
| `permissive` | Как `sessionOrBearer`, но запросы, которые OIDC не может аутентифицировать, проходят к следующим политикам, если не являются переходами браузера. Используйте, когда API-клиенты аутентифицируются другой политикой, например `jwtAuth` или `mcpAuthentication`. |

### Приём bearer JWT от провайдера OIDC {#accept-id-tokens}

Используйте `sessionOrBearer`, если клиенты API могут получить JWT у того же провайдера удостоверений и для того же клиента, что и пользователи браузера. Политика принимает токен, подписанный издателем, если его утверждение `aud` включает `clientId`. JWT может быть токеном удостоверения или доступа.

1. Добавьте `credentials: sessionOrBearer` в политику `oidc`.

   ```yaml
   policies:
     oidc:
       issuer: http://localhost:7080/realms/agentgateway
       clientId: agentgateway-browser
       clientSecret: agentgateway-secret
       redirectURI: http://localhost:3000/oauth/callback
       credentials: sessionOrBearer
   ```

2. Отправьте JWT от провайдера удостоверений в заголовке `Authorization`. Политика проверяет подпись токена по JWKS и срок действия токена. Утверждение `iss` должно совпадать с `issuer`, а `aud` — включать `clientId`.

   ```sh
   curl -i http://localhost:3000/ -H "Authorization: Bearer $TOKEN"
   ```

3. Необязательно: добавьте правило `authorization`, требующее утверждение, которое сужает круг допустимых bearer-токенов. Например, потребуйте совпадения `azp` с клиентом OIDC или пропустите запрос, если утверждение отсутствует.

   ```yaml
   policies:
     oidc:
       issuer: http://localhost:7080/realms/agentgateway
       clientId: agentgateway-browser
       clientSecret: agentgateway-secret
       redirectURI: http://localhost:3000/oauth/callback
       credentials: sessionOrBearer
     authorization:
       rules:
       - allow: '!has(jwt.azp) || jwt.azp == "agentgateway-browser"'
   ```

Политика обрабатывает запрос по заголовку `Authorization`.

| Запрос | Поведение |
|---------|----------|
| Действительный токен | Запрос аутентифицируется без браузерного входа. Утверждения токена доступны как `jwt` в правилах авторизации и журналах доступа, как для сеанса браузера. Шлюз удаляет `Authorization` перед передачей запроса. |
| Недействительный токен | Запрос получает `401 Unauthorized`, даже если содержит действительный cookie сеанса. Шлюз не перенаправляет его на вход. |
| Нет заголовка `Authorization` | Используется процесс сеанса браузера. |
| Любой запрос к `login.path` | Политика игнорирует заголовок `Authorization`. |

### Передача API-клиентов другим политикам аутентификации {#permissive-credentials}

Используйте `permissive`, когда браузеры входят через OIDC, а API-клиенты используют другие данные: токены другого издателя, API-ключи или аутентификацию MCP. В этом режиме политика OIDC работает следующим образом.

- Запрос проходит аутентификацию по сеансу браузера или действительному bearer JWT, как в `sessionOrBearer`.
- Недействительный или нераспознанный bearer-токен не отклоняется. Политика оставляет `Authorization` для проверки следующими политиками.
- Переход браузера без сеанса запускает вход, как при других значениях. Запрос считается переходом, если `Sec-Fetch-Mode` равен `navigate`. Без этого заголовка решение принимается по `Accept`: запрос, принимающий `text/html`, является переходом.
- Другие запросы без сеанса проходят к следующим политикам неаутентифицированными. OIDC не возвращает `401`, поэтому запросы `curl` без `Accept: text/html` не перенаправляются на вход.

> [!WARNING]
> Значение `permissive` само не отклоняет неаутентифицированные запросы. Добавьте `authorization` или другую отклоняющую политику. Иначе запрос без учётных данных достигнет бэкенда.

Следующий пример принимает сеансы браузера через OIDC, а токены CLI от второго издателя — через `jwtAuth`. Политика `jwtAuth` использует режим `optional` по умолчанию, проверяя токен при его наличии. Правило `authorization` отклоняет запросы, не аутентифицированные ни одной политикой, ответом `403 Forbidden`.

```yaml
policies:
  oidc:
    issuer: http://localhost:7080/realms/agentgateway
    clientId: agentgateway-browser
    clientSecret: agentgateway-secret
    redirectURI: http://localhost:3000/oauth/callback
    credentials: permissive
  jwtAuth:
    issuer: https://cli.example.com
    audiences: [my-app-cli]
    jwks:
      url: https://cli.example.com/.well-known/jwks.json
  authorization:
    rules:
    - allow: has(jwt.sub)
```

## Поля {#fields}

{{< reuse "agw-docs/snippets/review-table.md" >}}

Все значения конечных точек и перенаправлений `login` и `logout` должны быть безопасными локальными путями. Встроенный веб-интерфейс сам управляет `/ui/login`, `/api/auth/login` и `/api/auth/logout` и отклоняет `login` или `logout` в `ui.policies.oidc`.

| Поле | Обязательно | Описание |
|-------|----------|-------------|
| `issuer` | Да | URL издателя провайдера OIDC. Используется для обнаружения и проверки ID-токенов. |
| `clientId` | Да | Идентификатор клиента OAuth2, зарегистрированный у провайдера удостоверений. |
| `clientSecret` | Да | Секрет клиента OAuth2 для обмена токенами. |
| `redirectURI` | Да | Абсолютный URI обратного вызова, обрабатываемый шлюзом, например `http://localhost:3000/oauth/callback`. |
| `scopes` | Нет | Дополнительные запрашиваемые области OAuth2. `openid` всегда добавляется автоматически. Добавьте `offline_access`, если провайдер требует её для выдачи токенов обновления. Полученные токены обновления используются автоматически. |
| `discovery` | Нет | Переопределяет расположение документа обнаружения OIDC. По умолчанию `${issuer}/.well-known/openid-configuration`. |
| `authorizationEndpoint` | Нет | Явная конечная точка авторизации. Переопределяет значение обнаружения. |
| `tokenEndpoint` | Нет | Явная конечная точка токенов. Переопределяет значение обнаружения. |
| `tokenEndpointAuth` | Нет | Способ аутентификации клиента на конечной точке токенов. В режиме обнаружения определяется по метаданным провайдера. В явном режиме по умолчанию `clientSecretBasic`. |
| `jwks` | Нет | Источник JWKS для проверки ID-токена. По умолчанию `jwks_uri` из обнаружения. |
| `credentials` | Нет | Учётные данные, принимаемые политикой: `session`, `sessionOrBearer` или `permissive`. По умолчанию `session`, а для `ui.policies.oidc` — `sessionOrBearer`. Поведение см. в разделе [Bearer-токены для API-клиентов](#bearer-id-tokens). |
| `sessionTtl` | Нет | Срок действия cookie сеанса браузера в виде длительности, например `12h`. По умолчанию 7 дней. Фактический срок ограничен `exp` ID-токена. |
| `login` | Нет | Необязательный блок явной точки входа и перенаправления перед входом. Без него сохраняется автоматическое перенаправление к провайдеру. |
| `login.path` | Да, если задан `login` | Конечная точка запуска OIDC, обрабатываемая политикой без передачи приложению. Путь не должен содержать строку запроса и должен отличаться от `logout.path` и пути обратного вызова. Запросы могут включать `returnTo` для выбора адреса после входа; отсутствующее или небезопасное значение заменяется на `/`. |
| `login.redirect` | Нет | Страница приложения перед аутентификацией, отдельная от обратного вызова и адреса после входа. Предоставьте её и ресурсы публичными маршрутами: настройка не открывает их автоматически. Путь должен отличаться от путей входа, выхода и обратного вызова. Шлюз добавляет `returnTo` с исходным путём и запросом. Без поля процесс провайдера начинается сразу. Поведение fetch см. [Переходы и запросы fetch](#navigation-and-fetch-requests). |
| `logout` | Нет | Необязательный блок локальной точки выхода. Без него локальный выход отключён. Не завершает сеанс у провайдера и не отзывает токены. |
| `logout.path` | Да, если задано `logout` | Конечная точка, очищающая cookie сеанса и операции входа. Требуется запрос `POST` с заголовком `Origin`, соответствующим источнику `redirectURI`. Для других методов возвращается `405 Method Not Allowed`. Запрос `POST` без заголовка `Origin` или с другим источником получает `403 Forbidden`. Сеанс остаётся действительным. Указанный путь должен отличаться от `login.path` и пути обратного вызова и не должен содержать строку запроса. |
| `logout.redirect` | Нет | Локальный адрес для перенаправления `303` после выхода. По умолчанию `login.redirect`, если он задан, иначе `/`. Откройте этот адрес публично, иначе следующий запрос снова начнёт вход. |

## Дополнение журналов доступа {#access-log-enrichment}

После настройки браузерной аутентификации OIDC можно использовать утверждения JWT сеанса OIDC в журналах доступа. Добавьте политику входящего трафика, как в следующем примере.

```yaml
frontendPolicies:
  accessLog:
    add:
      user.id: jwt.sub
      user.email: jwt.email
```

## Дополнительные сведения {#learn-more}

- [Интеграция Keycloak]({{< link-hextra path="/integrations/auth/keycloak" >}})
- [Интеграция Auth0]({{< link-hextra path="/integrations/auth/auth0" >}})
- [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}}) для процессов OAuth, специфичных для MCP
