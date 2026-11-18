Если вы выдаёте всем пользователям один статический ключ API, невозможно связать запросы с конкретным человеком или отозвать доступ только у одного пользователя. Вместо этого выберите тип учётных данных **Interactive sign-in**. Claude Desktop выполнит процесс OAuth 2.0 authorization code с Proof Key for Code Exchange (PKCE) через вашего провайдера идентификации и будет отправлять полученный токен с каждым запросом инференса. Agentgateway проверяет токен и самостоятельно добавляет учётные данные провайдера LLM, поэтому на устройстве пользователя ключ API провайдера не хранится.

Процесс интерактивного входа одинаков в автономном режиме и при развёртывании в Kubernetes. Отличается только конфигурация agentgateway: в автономном режиме проверка JWT настраивается непосредственно на маршруте, а в Kubernetes используются {{< reuse "agw-docs/snippets/policy.md" >}} и {{< reuse "agw-docs/snippets/backend.md" >}} для конечной точки JWKS.

```mermaid
sequenceDiagram
    participant C as Claude Desktop
    participant B as Browser or OS broker
    participant E as Microsoft Entra ID
    participant G as agentgateway
    participant A as Anthropic

    alt Browser flow for initial testing
        C->>B: Open the system browser
        B->>E: Authorization request with PKCE challenge
        E-->>C: Authorization code through loopback callback
        C->>E: Exchange code and PKCE verifier
        E-->>C: ID token
    else Broker flow for managed production devices
        C->>B: Request an identity token
        B->>E: Authenticate the user and device
        E-->>B: ID token
        B-->>C: ID token
    end

    C->>G: Inference request with bearer ID token
    G->>E: Fetch and cache signing keys
    G->>G: Validate signature, issuer, and audience
    G->>A: Inference request with provider credential
    A-->>G: Model response
    G-->>C: Model response
```

Обратный вызов OAuth направляется в Claude Desktop, а не в agentgateway. Имя хоста шлюза
служит конечной точкой инференса и не должно регистрироваться как
URI перенаправления OAuth.

После отключения пользователя или прекращения его доступа провайдер идентификации запрещает новые входы и обновление токенов. Уже выданный ID token может оставаться действительным до истечения срока, в зависимости от политик отзыва и сеансов провайдера идентификации.
