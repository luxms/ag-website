Okta реализует обмен токенами по RFC 8693 как [обмен токенами от имени пользователя](https://developer.okta.com/docs/guides/set-up-token-exchange/main/). Сервисное приложение отправляет токен доступа пользователя, выпущенный пользовательским сервером авторизации, как `subject_token`. Okta возвращает новый токен доступа для того же пользователя, выпущенный для аудитории и областей доступа, запрошенных сервисным приложением. Новый токен указывает пользователя в утверждении `sub`, а сервисное приложение — в утверждении `act`, поэтому бэкенд знает и пользователя, для которого выполняется запрос, и действующую от его имени сторону.

В этом руководстве сервисным приложением выступает agentgateway. Клиент отправляет шлюзу токен доступа пользователя Okta, а шлюз обменивает его для каждого запроса к бэкенду. Бэкенд получает токен, выпущенный для его собственной аудитории и областей доступа, а не токен, отправленный клиентом.

```mermaid
sequenceDiagram
    participant Client as Client (agentgateway-test-client)
    participant AGW as agentgateway
    participant Okta as Okta custom authorization server
    participant API as Backend

    Client->>AGW: Request + user's Okta access token
    AGW->>Okta: POST /oauth2/AUTH_SERVER_ID/v1/token<br/>subject_token=user's token<br/>audience, scope<br/>client ID and secret of the service app
    Okta-->>AGW: Access token for the backend<br/>sub=user, act.sub=service app
    AGW->>API: Request + Authorization: Bearer exchanged token
    API-->>AGW: Response
    AGW-->>Client: Response
```

В руководстве используются три ресурса Okta.

- `agentgateway-test-client` — вызывающее приложение. Оно выполняет вход пользователя и получает его токен, называемый входящим токеном. Здесь вы сами выступаете этим приложением и получаете токен с помощью `curl`.
- `agentgateway` — шлюз, приложение типа API Services. Оно отправляет входящий токен в Okta и получает обменённый токен.
- `agentgateway-backend` — пользовательский сервер авторизации для API бэкенда. Он выпускает и входящий, и обменённый токены со своей аудиторией `api://agentgateway-backend` в утверждении `aud`.

В отличие от Google Security Token Service, Okta аутентифицирует сторону, запрашивающую обмен. Шлюзу нужны идентификатор и секрет клиента приложения Okta API Services с разрешённым типом предоставления Token Exchange.
