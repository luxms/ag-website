В таблице описаны наиболее распространённые поля `oauthTokenExchange`.{{% upstream %}} Полный набор полей см. в `oauthTokenExchange` справочника API [Kubernetes](/docs/kubernetes/latest/reference/api/#oauthtokenexchange).{{% /upstream %}} Оба режима принимают одинаковые поля; автономный режим записывает значения перечислений в camelCase, например `jwtBearer` вместо `JwtBearer`.

| Поле | Описание |
| -- | -- |
| `host`, `policies` | Конечная точка токенов, заданная ссылкой на бэкенд. Порт `443` в `host` сам по себе не включает TLS, поэтому для HTTPS задайте `policies.backendTLS`. |
| `path` | Путь конечной точки токенов на бэкенде. Должен начинаться с `/`. По умолчанию `/`. |
| `grantType` | `tokenExchange` (по умолчанию, RFC 8693) или `jwtBearer` (RFC 7523). |
| `clientAuth` | Аутентификация клиента на конечной точке токенов: `clientSecretBasic` (по умолчанию), `clientSecretPost` или `privateKeyJwt`. Если поле не задано, agentgateway не отправляет аутентификацию клиента. См. [Аутентификация шлюза на конечной точке токенов]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/standard/#authenticate-the-gateway-to-the-token-endpoint" >}}). |
| `audiences`, `scopes`, `resources` | Параметры `audience`, `scope` и `resource`, отправляемые конечной точке токенов. `resources` — индикаторы ресурсов [RFC 8707](https://datatracker.ietf.org/doc/html/rfc8707). |
| `subjectToken` | Источник входящего токена и его тип. По умолчанию заголовок `Authorization: Bearer` с типом токена `access_token`. |
| `actorToken` | Необязательный токен действующей стороны для делегирования RFC 8693 (только разрешение `tokenExchange`). Источника по умолчанию нет. |
| `authorizationLocation` | Место записи полученного токена в запросе к бэкенду. По умолчанию заголовок `Authorization` с префиксом `Bearer `. |
| `additionalParams` | Дополнительные параметры формы в запросе токена. Значения — выражения CEL. |
| `cache` | Кеш токенов в памяти. По умолчанию 8192 записи с TTL 300 секунд, если в ответе нет `expires_in`. Задайте `maxEntries: 0` для отключения. |
