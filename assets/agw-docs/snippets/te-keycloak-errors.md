| Ошибка Keycloak | Причина |
| -- | -- |
| `access_denied`: Client is not within the token audience | Утверждение `aud` входящего токена не включает клиент шлюза. Добавьте сопоставление аудитории для `agentgateway` клиенту, выпускающему токен. Keycloak возвращает `403`, поэтому шлюз возвращает `500` с `backend authentication failed: token exchange returned status 403 Forbidden`. |
| `invalid_request`: Standard token exchange is not enabled for the requested client | Для клиента из `clientAuth` не включён параметр **Standard Token Exchange** либо `clientAuth` указывает другой клиент, а не тот, который вы настроили. |
| `invalid_request`: Requested audience not available: `<client>` | Клиент шлюза не может получать запрошенную аудиторию в собственных токенах. Добавьте сопоставление аудитории для клиента бэкенда в область клиента, используемую клиентом шлюза по умолчанию. |
| `invalid_client`: Audience not found | Значение в `audiences` не является идентификатором клиента в области. |
| `invalid_scope`: Invalid scopes: `<scope>` | Значение в `scopes` не является областью клиента по умолчанию или необязательной областью клиента шлюза. |
| `invalid_request`: Invalid token | Keycloak отклонил входящий токен: срок его действия истёк, он выпущен другой областью либо его утверждение `iss` не совпадает с издателем конечной точки токенов в том виде, в котором к ней обращается шлюз. В журнале Keycloak отображается `subject_token validation failure`. |
| `invalid_request`: Parameter 'subject_token' supports access tokens only | В `subjectToken.tokenType` задан тип JWT или ID token. Удалите поле, чтобы отправлять тип по умолчанию — access token. |
| `invalid_request`: requested_token_type unsupported | В `requestedTokenType` задан тип JWT. Удалите поле либо запросите токен доступа или ID token. |
| `unauthorized_client`: Invalid client or Invalid client credentials | Секрет клиента не соответствует клиенту шлюза. Keycloak возвращает `401`, поэтому шлюз возвращает `500` с `backend authentication failed`. |
