{{< reuse "agw-docs/snippets/review-table.md" >}} Подробнее см. в [документации API]({{< link-hextra path="/reference/api/#oauthtokenexchange" >}}).

| Поле | Описание |
| -- | -- |
| `backendRef` | Ссылка на {{< reuse "agw-docs/snippets/backend.md" >}} конечной точки токенов. Взаимоисключается с `url`. Задайте ровно одно из двух полей. |
| `url` | Полный адрес конечной точки токенов, включая путь. Используйте вместо `backendRef` для прямого указания сервера авторизации без промежуточного объекта Kubernetes. Взаимоисключается с `backendRef`. Не задавайте `path` при использовании `url`. |
| `path` | Путь конечной точки токенов на бэкенде. Должен начинаться с `/`. По умолчанию `/`. |
| `grantType` | `TokenExchange` (по умолчанию, RFC 8693) или `JwtBearer` (RFC 7523). |
| `clientAuth` | Аутентификация клиента на конечной точке токенов. `method` принимает `ClientSecretBasic` (по умолчанию), `ClientSecretPost` или `PrivateKeyJwt`. Используйте `secretRef` для чтения секрета клиента из Secret Kubernetes. |
| `audiences`, `scopes`, `resources` | Параметры `audience`, `scope` и `resource`, отправляемые конечной точке токенов. `resources` — индикаторы ресурсов [RFC 8707](https://datatracker.ietf.org/doc/html/rfc8707). |
| `subjectToken.source` | Источник входящего токена. Укажите ровно одно поле: `header`, `queryParameter`, `cookie` или `expression`. Поле `expression` задаёт выражение CEL, которое читает токен из запроса, например из поля проверенного JWT. По умолчанию используется заголовок `Authorization` с префиксом `Bearer`. После обмена шлюз удаляет токен из источника `header`, `queryParameter` или `cookie`. Токен, прочитанный выражением `expression`, остаётся в запросе. См. [Чтение учётных данных выражением CEL]({{< link-hextra path="/documentation/security/backend-authn/#expression-location" >}}). |
| `subjectToken.tokenType` | Тип, сообщаемый шлюзом для токена. Используйте встроенное имя, например `AccessToken` (по умолчанию), `Jwt` или `IdToken`, либо собственный абсолютный URI. См. [Типы токенов]({{< link-hextra path="/documentation/security/backend-authn/token-exchange/standard/#token-types" >}}). |
| `actorToken` | Необязательный токен действующей стороны для делегирования RFC 8693 (только разрешение `TokenExchange`). Принимает те же значения `tokenType`, что и `subjectToken`. |
| `requestedTokenType` | Необязательный запрашиваемый тип токена: только `AccessToken`, `Jwt` или `IdToken`. Допустим только для типа разрешения `TokenExchange`. Ответ должен возвращать запрошенный тип. См. [Запрос типа токена]({{< link-hextra path="/documentation/security/backend-authn/token-exchange/standard/#requested-token-type" >}}). |
| `location` | Место записи полученного токена в запросе к бэкенду. По умолчанию заголовок `Authorization`. |
| `additionalParams` | Дополнительные параметры формы в запросе токена. Значения — выражения CEL. |
| `cache` | Кеш токенов в памяти. По умолчанию 8192 записи. Задайте `inMemory.maxEntries: 0` для отключения. |
