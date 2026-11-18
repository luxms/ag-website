[Google Cloud Security Token Service](https://docs.cloud.google.com/iam/docs/reference/sts/rest) (STS) реализует обмен токенами RFC 8693 для [Workload Identity Federation](https://docs.cloud.google.com/iam/docs/workload-identity-federation). Вы регистрируете свой провайдер удостоверений (IdP) как провайдер в пуле удостоверений рабочих нагрузок. Затем STS принимает JWT вашего IdP как `subject_token` и возвращает краткосрочный токен доступа Google Cloud для федеративного удостоверения из утверждения `sub` токена.

В этом руководстве agentgateway выполняет обмен для каждого запроса к API Google Cloud. Клиент отправляет обычный токен IdP, а API Google получает токен доступа Google. Google Cloud авторизует запрос как федеративное удостоверение конечного пользователя, поэтому политики IAM и Cloud Audit Logs отражают пользователя, а не шлюз. Ключ сервисной учётной записи Google не хранится ни в шлюзе, ни в клиенте.

```mermaid
sequenceDiagram
    participant Client
    participant AGW as agentgateway
    participant STS as Google STS
    participant API as Google Cloud Storage

    Client->>AGW: Request + IdP JWT
    AGW->>STS: POST /v1/token<br/>subject_token=IdP JWT<br/>audience=//iam.googleapis.com/.../providers/PROVIDER
    STS-->>AGW: Federated Google access token
    AGW->>API: Request + Authorization: Bearer Google token
    API-->>AGW: Response, authorized for the federated user
    AGW-->>Client: Response
```

Google Cloud доверяет токену благодаря провайдеру пула удостоверений рабочих нагрузок, а не вызывающей стороне. Конечная точка токенов STS не принимает аутентификацию клиента, поэтому для обмена не нужно хранить идентификатор или секрет клиента.

Этот обмен отличается от {{% conditional-text exclude-if="standalone" %}}[аутентификации в бэкенде Google Cloud]({{< link-hextra path="/documentation/security/backend-authn/providers/gcp/" >}}){{% /conditional-text %}}{{% conditional-text include-if="standalone" %}}[аутентификации в бэкенде Google Cloud]({{< link-hextra path="/documentation/configuration/security/backend-authn/providers/gcp/" >}}){{% /conditional-text %}}, при которой шлюз обращается к Google Cloud с собственным удостоверением, например сервисной учётной записью. Используйте обмен токенами, если Google Cloud должен авторизовывать каждый запрос как отправившего его пользователя.
