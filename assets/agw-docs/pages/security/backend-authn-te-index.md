Обменивайте токен, отправленный клиентом шлюзу, на токен, принимаемый бэкендом, через сервер авторизации OAuth.

## Об обмене токенами {#about}

Вместо добавления фиксированных учётных данных метод аутентификации в бэкенде `oauthTokenExchange` обменивает входящий токен на новый токен для конкретного бэкенда на сервере авторизации OAuth и передаёт его бэкенду. Обмен полезен, когда клиент аутентифицируется в шлюзе с одним удостоверением, а бэкенду нужен другой токен с узкой областью доступа.

Шлюз сам добавляет токен бэкенда, поэтому обращающиеся через него модели ИИ и агенты не видят учётных данных бэкенда. Удостоверение пользователя сохраняется по всей цепочке. При необходимости обмен может также передавать удостоверение агента, действующего от имени пользователя (см. `actorToken`), сохраняя непрерывную цепочку удостоверений для аудита.

По умолчанию шлюз читает входящий токен из заголовка `Authorization: Bearer`, обменивает его на настроенной конечной точке токенов и добавляет полученный токен в заголовок `Authorization: Bearer` запроса к бэкенду.

{{< conditional-text include-if="standalone" >}}
Проверка входящего токена — задача политики маршрута, например {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации JWT]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации JWT]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}){{< /version >}} или {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации MCP]({{< link-hextra path="/documentation/configuration/security/mcp-authn/" >}}){{< /version >}}, а не самого обмена. Обмен лишь читает токен и предъявляет его серверу авторизации.
{{< /conditional-text >}}
{{< conditional-text exclude-if="standalone" >}}
Проверка входящего токена — задача политики маршрута, например {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации JWT]({{< link-hextra path="/documentation/security/extauth/jwt/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации JWT]({{< link-hextra path="/documentation/security/jwt/" >}}){{< /version >}}, а не самого обмена. Обмен лишь читает токен и предъявляет его серверу авторизации.
{{< /conditional-text >}}

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}
Обмен выполняет одну локальную проверку. Если входящий токен — JWT с истёкшим утверждением `exp`, шлюз возвращает `401`, не вызывая конечную точку токенов. Проверка применяется к обоим видам разрешений `oauthTokenExchange` и к `crossAppAccess`. Она не проверяет подпись и не допускает расхождения часов, поэтому отклоняет и токены, которые аутентификация JWT ещё принимает в течение 60-секундного допуска. Непрозрачные токены и токены без числового утверждения `exp` передаются серверу авторизации без изменений. Заголовок `401` содержит `WWW-Authenticate: Bearer error="invalid_token", error_description="The bearer token has expired"`. Если маршрут также защищён аутентификацией MCP, заголовок добавляет `resource_metadata` с URL метаданных защищённого ресурса, чтобы клиенты MCP могли обновить токен и повторить запрос.
{{< /version >}}

Эти виды разрешений поддерживают, в частности, Keycloak, Microsoft Entra ID, Okta, Auth0 и ZITADEL.

## Выбор обмена {#choose-an-exchange}

Обмен выполняют два метода аутентификации в бэкенде. Выбор зависит от числа участвующих серверов авторизации.

| Метод | Серверы авторизации | Когда использовать |
| -- | -- | -- |
| `oauthTokenExchange` | Один | Один сервер может выдать токен бэкенда на основе входящего токена. |
| `crossAppAccess` | Два, по разные стороны границы доверия | Провайдер удостоверений, аутентифицировавший пользователя, и сервер авторизации, защищающий ресурс, — разные стороны. |

Метод `oauthTokenExchange` поддерживает два вида разрешений, выбираемых полем `grantType`.

{{< conditional-text include-if="standalone" >}}
| Разрешение | `grantType` | Стандарт | Входящий токен передаётся как |
| -- | -- | -- | -- |
| Обмен токенами (по умолчанию) | `tokenExchange` | [RFC 8693](https://datatracker.ietf.org/doc/html/rfc8693) | `subject_token` |
| JWT bearer | `jwtBearer` | [RFC 7523](https://datatracker.ietf.org/doc/html/rfc7523) | `assertion` |
{{< /conditional-text >}}
{{< conditional-text exclude-if="standalone" >}}
| Разрешение | `grantType` | Стандарт | Входящий токен передаётся как |
| -- | -- | -- | -- |
| Обмен токенами (по умолчанию) | `TokenExchange` | [RFC 8693](https://datatracker.ietf.org/doc/html/rfc8693) | `subject_token` |
| JWT bearer | `JwtBearer` | [RFC 7523](https://datatracker.ietf.org/doc/html/rfc7523) | `assertion` |
{{< /conditional-text >}}

Некоторым провайдерам удостоверений нужны особые настройки, а некоторые используют собственные варианты разрешений. Например, Google Cloud Security Token Service требует определённых типов токенов и областей доступа, а поток on-behalf-of Microsoft Entra — вариант JWT bearer. Руководства по провайдерам см. в разделе {{% conditional-text exclude-if="standalone" %}}[Провайдеры удостоверений]({{< link-hextra path="/documentation/security/backend-authn/token-exchange/idps/" >}}){{% /conditional-text %}}{{% conditional-text include-if="standalone" %}}[Провайдеры удостоверений]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/idps/" >}}){{% /conditional-text %}}.

## Конфигурация {#configuration}

{{< conditional-text include-if="standalone" >}}
Конечная точка токенов задаётся ссылкой на бэкенд: `host` в формате `host:port` и необязательными `policies` соединения, например `backendTLS`. Порт `443` в `host` сам по себе не включает TLS, поэтому для конечной точки HTTPS задайте `policies.backendTLS`.

{{< reuse "agw-docs/snippets/oauth-te-fields-standalone.md" >}}
{{< /conditional-text >}}
{{< conditional-text exclude-if="standalone" >}}
Конечная точка токенов (сервер авторизации) настраивается отдельным {{< reuse "agw-docs/snippets/backend.md" >}}, на который затем ссылается {{< reuse "agw-docs/snippets/policy.md" >}} через `backendRef`. Секрет клиента OAuth шлюза читается из Secret Kubernetes через `clientAuth.secretRef`. Политика назначается рабочей нагрузке бэкенда через `targetRefs`, поэтому обмен выполняется при каждой передаче запроса этому бэкенду.

{{< reuse "agw-docs/snippets/oauth-token-exchange-fields.md" >}}
{{< /conditional-text >}}
