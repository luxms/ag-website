## Примеры конфигурации {#configuration-examples}

Для подключения к сервису Google Cloud используйте `gcp`. Agentgateway читает [Application Default Credentials](https://docs.cloud.google.com/docs/authentication/application-default-credentials) из окружения и добавляет токен к каждому запросу.

В примерах показана только политика `backendAuth`. Назначьте её бэкенду в `backends[].policies` или маршруту в `routes[].policies`.

```yaml
backendAuth:
  gcp: {}
```

Поле `type` выбирает вид токена. Большинство сервисов Google принимают токен доступа, а Cloud Run — ID-токен.

```yaml
backendAuth:
  gcp:
    type: accessToken
```

```yaml
backendAuth:
  gcp:
    type: idToken
    audience: "https://my-cloudrun-service-xyz.run.app"
```

> [!IMPORTANT]
> В автономном исполняемом файле тип токена записывается в camelCase: `accessToken` и `idToken`. Пользовательские ресурсы Kubernetes используют PascalCase: `AccessToken` и `IdToken`. Agentgateway отклоняет запись PascalCase, а не подставляет значение по умолчанию.

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Поле | Описание |
| -- | -- |
| `type` | Вид получаемого токена: `accessToken` для большинства сервисов Google или `idToken` для Cloud Run. Если поле не задано, agentgateway получает токен доступа. |
| `audience` | Утверждение `aud` ID-токена. Допустимо только с `idToken`. Если поле не задано, используется имя хоста бэкенда. |
| `credential` | Совместимый с ADC JSON учётных данных Google, заданный непосредственно или как `{file: <path>}`. Если поле не задано, используются учётные данные из окружения. |

По умолчанию agentgateway ищет учётные данные в окружении: читает путь из переменной `GOOGLE_APPLICATION_CREDENTIALS`, а при её отсутствии использует `$HOME/.config/gcloud/application_default_credentials.json`. В Windows запасной путь — `%APPDATA%/gcloud/application_default_credentials.json`. Чтобы передать JSON учётных данных напрямую, задайте поле `credential`.

Не каждый тип учётных данных поддерживает оба вида токенов.

| `type` JSON учётных данных | `accessToken` | `idToken` |
| -- | -- | -- |
| `authorized_user` | Да | Да |
| `service_account` | Да | Да |
| `impersonated_service_account` | Да | Да |
| `external_account` | Да | Нет |
| `gdch_service_account` | Нет | Да, требуется `audience` |

> [!NOTE]
> Agentgateway разбирает JSON `credential` при загрузке конфигурации, а не при первом запросе. Поэтому некорректные или неполные учётные данные обнаруживаются уже при `--validate-only`.
