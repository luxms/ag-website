Обменяйте токен доступа пользователя Okta, отправленный клиентом шлюзу, на новый токен доступа на пользовательском сервере авторизации Okta, чтобы бэкенд получил токен для собственной аудитории и областей доступа.

## Обзор {#about}

{{< reuse "agw-docs/snippets/te-okta-about.md" >}}

### Параметры Okta {#settings}

Okta использует стандартный тип предоставления RFC 8693, поэтому настраивается через универсальный метод `oauthTokenExchange`. Следующие параметры относятся к Okta.

| Поле | Значение для Okta |
| -- | -- |
| `host`, `path` | `OKTA_DOMAIN:443` и `/oauth2/AUTH_SERVER_ID/v1/token` — конечная точка токенов пользовательского сервера авторизации. Okta поддерживает обмен токенами от имени пользователя только на пользовательских серверах авторизации. Сервер авторизации организации по адресу `/oauth2/v1/token` не принимает такой обмен. |
| `policies.backendTLS` | `{}`. Порт `host` со значением `443` сам по себе не включает TLS: задайте `backendTLS`, чтобы шлюз устанавливал TLS-соединение с Okta. |
| `grantType` | `tokenExchange` — значение по умолчанию. |
| `subjectToken.tokenType` | `urn:ietf:params:oauth:token-type:access_token` — значение по умолчанию. Исходный токен является токеном доступа пользователя от того же пользовательского сервера авторизации либо от другого пользовательского сервера авторизации в той же организации, указанного этим сервером как доверенный. |
| `requestedTokenType` | Не задавайте. Okta возвращает токен доступа. |
| `audiences` | Обязателен для Okta. Аудитория пользовательского сервера авторизации, например `api://agentgateway-backend`. |
| `scopes` | Области доступа, существующие на пользовательском сервере авторизации и разрешённые его политикой доступа для приложения шлюза. Области OIDC, например `openid` и `offline_access`, недопустимы. |
| `clientAuth` | Обязателен. Идентификатор и секрет клиента приложения API Services с типом предоставления Token Exchange. Задайте `method` как `clientSecretBasic` (значение по умолчанию) или `clientSecretPost`. |

## Перед началом работы {#before-you-begin}

1. [Установите бинарный файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}).
2. Установите [Docker](https://docs.docker.com/get-started/get-docker/) для запуска демонстрационного бэкенда.
3. Получите доступ администратора к организации Okta с SKU NHI Authentication Tokens, необходимым для обмена токенами от имени пользователя. Бесплатный план Okta Integrator не предоставляет эту возможность.
4. Установите [`jq`](https://jqlang.org/download/).

## Шаг 1. Настройте Okta {#okta}

{{< reuse "agw-docs/snippets/te-okta-setup.md" >}}

## Шаг 2. Получите токен пользователя {#user-token}

{{< reuse "agw-docs/snippets/te-okta-user-token.md" >}}

## Шаг 3. Настройте обмен токенами {#token-exchange}

1. Запустите демонстрационное приложение httpbin на порту `8000`. Оно возвращает заголовки каждого запроса, позволяя увидеть токен, пересылаемый шлюзом.

   ```sh
   docker run -d --name httpbin -p 8000:8080 mccutchen/go-httpbin
   ```

2. Создайте файл конфигурации. Маршрут пересылает запросы в httpbin, а политика `oauthTokenExchange` на бэкенде сначала обменивает входящий токен на сервере авторизации Okta. Оболочка подставляет домен Okta, идентификатор сервера авторизации, идентификатор и секрет клиента.

   ```sh
   cat > config.yaml <<EOF
   # yaml-language-server: \$schema=https://agentgateway.dev/schema/config
   gateways:
     default:
       port: 3000
   routes:
   - name: okta-backend
     backends:
     - host: localhost:8000
       policies:
         backendAuth:
           oauthTokenExchange:
             host: $OKTA_DOMAIN:443
             path: /oauth2/$AUTH_SERVER_ID/v1/token
             policies:
               backendTLS: {}
             audiences:
             - api://agentgateway-backend
             scopes:
             - backend.read
             clientAuth:
               method: clientSecretBasic
               clientId: $GATEWAY_CLIENT_ID
               clientSecret: $GATEWAY_CLIENT_SECRET
   EOF
   ```

   Описание каждого параметра приведено в разделе [Параметры Okta](#settings). Файл содержит секрет клиента в открытом виде. Чтобы не хранить секрет в файле, задайте `clientSecret` как `{file: <path>}`.

3. Во втором терминале перейдите в каталог с файлом `config.yaml` и запустите agentgateway с этой конфигурацией. Первый терминал оставьте для команд `curl`, чтобы переменная `INBOUND_TOKEN` оставалась в нём доступной.

   ```sh
   agentgateway -f config.yaml
   ```

## Шаг 4. Проверьте обмен {#verify}

1. В первом терминале отправьте запрос с токеном пользователя к конечной точке `/headers` httpbin через шлюз. Шлюз обменивает токен в Okta и пересылает запрос в httpbin с обменённым токеном. Если после шага 2 прошло больше часа, сначала получите новый токен пользователя.

   ```sh
   curl -s http://localhost:3000/headers \
     -H "authorization: Bearer $INBOUND_TOKEN"
   ```

   Если вместо заголовков запроса возвращается `invalid request`, Okta отклонила обмен. В организации без SKU NHI Authentication Tokens Okta всегда отклоняет его. Другие причины описаны в разделе [Устранение неполадок](#troubleshooting).

2. Декодируйте полезную нагрузку обменённого токена.

   ```sh
   curl -s http://localhost:3000/headers \
     -H "authorization: Bearer $INBOUND_TOKEN" \
     | jq -r '.headers.Authorization[0] | sub("^Bearer ";"")' \
     | cut -d. -f2 \
     | jq -R 'gsub("-";"+") | gsub("_";"/") | . + ("=" * ((4 - (length % 4)) % 4)) | @base64d | fromjson | {iss, aud, sub, cid, scp, act}'
   ```

   По сравнению с отправленным токеном утверждение `sub` по-прежнему указывает тестового пользователя, поэтому бэкенд видит того же конечного пользователя. Теперь утверждение `cid` содержит идентификатор клиента приложения `agentgateway`, утверждение `scp` включает запрошенную шлюзом область доступа `backend.read`, а утверждение `act` указывает приложение `agentgateway` как действующую сторону.

   ```json
   {
     "iss": "https://integrator-1234567.okta.com/oauth2/aus1a2b3c4d5e6f7g8h9",
     "aud": "api://agentgateway-backend",
     "sub": "testuser@example.com",
     "cid": "0oa1gateway2client3h9",
     "scp": [
       "backend.read"
     ],
     "act": {
       "sub": "0oa1gateway2client3h9",
       "sub_profile": "service"
     }
   }
   ```

3. Отправьте запрос без токена. У шлюза нет исходного токена для обмена, поэтому он отклоняет запрос с ответом `400`, не обращаясь к Okta.

   ```sh
   curl -s -w " %{http_code}\n" http://localhost:3000/headers
   ```

   Пример вывода:

   ```
   invalid request 400
   ```

Сам механизм обмена не проверяет входящий токен: это делает Okta. Чтобы шлюз отклонял недействительный или просроченный токен до обращения к Okta, добавьте к маршруту политику [JWT-аутентификации]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}). Задайте в ней `preserveToken: true`, чтобы токен оставался в запросе при выполнении обмена.

## Устранение неполадок {#troubleshooting}

Когда Okta отклоняет обмен, шлюз возвращает `400` с телом `invalid request`. Когда Okta отклоняет учётные данные клиента шлюза, шлюз возвращает `500` с телом `backend authentication failed`. Ответ Okta записывается в журнал на уровне debug. Чтобы увидеть его, запустите agentgateway с переменной окружения `RUST_LOG=info,agentgateway::http::auth::oauth=debug` и найдите `oauth token exchange rejected by authorization server` или `oauth token exchange rejected gateway credentials` в выводе.

| Ошибка | Причина |
| -- | -- |{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
| `502` с `backend authentication failed` | Шлюз подключается к Okta по обычному HTTP, и Okta сбрасывает соединение. В журналах шлюза отображается `Connection reset by peer`. Задайте `policies.backendTLS: {}` для метода `oauthTokenExchange`. |{{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
| `502` с `Connection reset by peer` | Шлюз подключается к Okta по обычному HTTP. Задайте `policies.backendTLS: {}` для метода `oauthTokenExchange`. |{{< /version >}}
| `invalid_grant`: The NHI Authentication Tokens SKU is not enabled. | В организации Okta отсутствует SKU, необходимый для обмена токенами от имени пользователя. Бесплатный план Okta Integrator его не включает. Обратитесь в Okta для подключения. |
| `invalid_request`: The required parameter 'actor_token' is missing. | `path` указывает на сервер авторизации организации `/oauth2/v1/token` либо в конфигурации отсутствует `audiences`. Используйте конечную точку токенов пользовательского сервера авторизации и задайте `audiences` равным аудитории сервера. |
| `invalid_scope`: One or more scopes are not configured for the authorization server resource. | Значение в `scopes` отсутствует на пользовательском сервере авторизации. |
| `unauthorized_client`: The client is not authorized to use the provided grant type. | Приложению, указанному в `clientId`, не разрешён тип предоставления Token Exchange. Измените общие настройки приложения и выберите **Token Exchange** среди типов предоставления **Advanced**. |
| `invalid_client`: The client secret supplied for a confidential client is invalid. | `clientSecret` не соответствует приложению `agentgateway`. Шлюз возвращает `500` с `backend authentication failed`. |
| `invalid_client`: A client_id must be provided in the request. | В конфигурации отсутствует `clientAuth`. Okta аутентифицирует сторону, запрашивающую обмен, поэтому задайте `clientAuth` с идентификатором и секретом клиента приложения `agentgateway`. |

## Очистка {#cleanup}

1. Остановите agentgateway сочетанием `Ctrl+C` в его терминале и удалите контейнер httpbin.

   ```sh
   docker rm -f httpbin
   ```

2. Удалите созданные ресурсы Okta.

   {{< reuse "agw-docs/snippets/te-okta-cleanup.md" >}}
