Keycloak реализует обмен токенами по RFC 8693 как [стандартный обмен токенами](https://www.keycloak.org/securing-apps/token-exchange#_standard-token-exchange), который поддерживается начиная с Keycloak 26.2 и включается отдельно для каждого клиента. Шлюз выступает конфиденциальным клиентом области. Он отправляет токен доступа пользователя как `subject_token`, а Keycloak возвращает новый токен доступа для того же пользователя (`sub`), выпущенный для аудитории бэкенда, с клиентом шлюза в качестве авторизованной стороны (`azp`).

```mermaid
sequenceDiagram
    participant Client as Client (agent)
    participant AGW as agentgateway
    participant KC as Keycloak
    participant API as Backend

    Client->>AGW: Request + user's access token<br/>aud includes agentgateway
    AGW->>KC: POST /realms/REALM/protocol/openid-connect/token<br/>subject_token=user's token, audience=backend<br/>client ID and secret of agentgateway
    KC-->>AGW: Access token<br/>sub=user, aud=backend, azp=agentgateway
    AGW->>API: Request + Authorization: Bearer exchanged token
    API-->>AGW: Response
    AGW-->>Client: Response
```

В руководстве используются три клиента Keycloak.

- `agent` — вызывающий клиент. Он выполняет вход пользователя и получает его токен, называемый входящим токеном. В тестовой области вы сами выступаете этим клиентом и получаете токен с помощью `curl`.
- `agentgateway` — шлюз. Он отправляет входящий токен в Keycloak и получает обменённый токен.
- `backend` представляет API бэкенда. Keycloak выпускает обменённый токен для этой аудитории, а шлюз отправляет его бэкенду.

При обмене Keycloak проверяет две аудитории.

- Входящий токен должен содержать `agentgateway` в утверждении `aud`.
- Клиенту `agentgateway` должно быть разрешено получать `backend` в собственных токенах.

В {{% conditional-text exclude-if="standalone" %}}[руководстве по стандартному обмену токенами]({{< link-hextra path="/documentation/security/backend-authn/token-exchange/standard/" >}}){{% /conditional-text %}}{{% conditional-text include-if="standalone" %}}[руководстве по стандартному обмену токенами]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/standard/" >}}){{% /conditional-text %}} этот обмен выполняется от начала до конца с предварительно настроенной демонстрационной областью Keycloak. Здесь показаны параметры области, обеспечивающие обмен, чтобы вы могли настроить собственную область.
