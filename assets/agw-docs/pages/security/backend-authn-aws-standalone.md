## Примеры конфигурации {#configuration-examples}

Для подписи запросов к сервису AWS используйте `aws`. В отличие от других методов, `aws` не добавляет токен. Он вычисляет подпись AWS Signature Version 4 для запроса, поэтому выполняется последним, после всех других политик, изменяющих запрос.

Задайте ключ доступа явно или опустите поля учётных данных, чтобы использовать стандартную цепочку источников AWS.

```yaml
backendAuth:
  aws:
    accessKeyId: "$AWS_ACCESS_KEY_ID"
    secretAccessKey: "$AWS_SECRET_ACCESS_KEY"
    sessionToken: "$AWS_SESSION_TOKEN"
    region: us-west-2
    serviceName: execute-api
```

```yaml
backendAuth:
  aws:
    region: us-east-1
    serviceName: bedrock
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Поле | Описание |
| -- | -- |
| `accessKeyId` и `secretAccessKey` | Явно заданный ключ доступа. Укажите оба поля или опустите оба для использования цепочки источников учётных данных. |
| `sessionToken` | Токен сеанса, соответствующий временному ключу доступа. |
| `region` | Регион подписи, например `us-east-1`. Задайте поле, если целевой сервис находится в другом регионе, чем agentgateway. Типизированный бэкенд AWS может предоставлять регион самостоятельно. |
| `serviceName` | Имя сервиса для подписи, например `bedrock`, `bedrock-agentcore` или `execute-api`. Допускается любое имя подписи AWS SigV4: agentgateway не сверяет его со списком. Это компонент сервиса в области действия учётных данных, описанный в документации AWS [Элементы подписи Signature Version 4](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_sigv-signing-elements.html). Типизированный бэкенд AWS может предоставлять имя самостоятельно. |
| `assumeRole` | Роль IAM, принимаемая перед подписью. Доступно только с цепочкой источников учётных данных, поэтому не задавайте ключ доступа одновременно. |

### Порядок поиска учётных данных AWS {#aws-credential-resolution-order}

Если `accessKeyId` и `secretAccessKey` не заданы, agentgateway использует [цепочку учётных данных по умолчанию](https://docs.aws.amazon.com/sdkref/latest/guide/access.html) AWS SDK. Источники проверяются в следующем порядке до первого, вернувшего учётные данные.

1. **Переменные окружения:** `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` и `AWS_SESSION_TOKEN`.
2. **Общие файлы конфигурации:** `~/.aws/config` и `~/.aws/credentials`.
3. **Токен веб-удостоверения:** `AWS_WEB_IDENTITY_TOKEN_FILE` и `AWS_ROLE_ARN`. Этот источник используют роли IAM для сервисных учётных записей и EKS Pod Identity.
4. **Учётные данные контейнера:** конечная точка учётных данных, предоставляемая Amazon ECS и другими средами запуска контейнеров.
5. **Метаданные экземпляра:** IMDSv2 на экземпляре EC2.

### Принятие роли {#assume-a-role}

Чтобы подписывать запросы от имени роли, а не удостоверения agentgateway, задайте `assumeRole`. Agentgateway вызывает AWS Security Token Service (STS) с учётными данными из цепочки и подписывает запросы данными, возвращёнными STS. Он кеширует полученные учётные данные и обновляет их до истечения срока действия.

Создайте роль IAM в AWS перед настройкой поля. Роли нужна политика разрешений, допускающая действия вызываемого сервиса, например `bedrock:InvokeModel` для Amazon Bedrock. Также нужна политика доверия, позволяющая удостоверению agentgateway принимать роль. Набор разрешений зависит от сервиса за бэкендом. Инструкции см. в документации AWS [Создание роли для делегирования разрешений сервису AWS](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-service.html).

Имя и теги сеанса предназначены для отнесения затрат. Каждый принимает статическое значение или выражение CEL, вычисляемое для каждого запроса, чтобы один шлюз мог распределять затраты по пользователям или командам.

```yaml
backendAuth:
  aws:
    region: us-east-1
    serviceName: bedrock
    assumeRole:
      roleArn: arn:aws:iam::123456789012:role/agentgateway-bedrock
      sessionName:
        expression: jwt.sub
      tags:
      - key: team
        value: platform
      - key: user
        expression: jwt.sub
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Поле | Описание |
| -- | -- |
| `assumeRole.roleArn` | Обязательный ARN принимаемой роли IAM. |{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}}
| `assumeRole.externalId` | Внешний идентификатор, передаваемый STS, если политика доверия роли требует `sts:ExternalId`. Значение должно содержать от 2 до 1224 символов и соответствовать `[\w+=,.@:/-]`. |{{< /version >}}
| `assumeRole.sessionName` | Имя сеанса (`RoleSessionName`), отображаемое в AWS CloudTrail и Cost and Usage Report. Задайте строку или `{expression: <cel>}`. STS принимает от 2 до 64 символов, соответствующих `[\w+=,.@-]`. Agentgateway проверяет результат выражения при каждом запросе. Статическая строка передаётся в STS без изменений. Недопустимое статическое имя STS отклоняет при первом запросе. Если поле не задано, AWS создаёт случайное имя. |
| `assumeRole.tags` | Теги сеанса, передаваемые agentgateway в STS. Каждый задаёт `key` и ровно одно из полей: `value` для статического значения или `expression` для выражения CEL. STS допускает не более 50 тегов на сеанс роли. |

> [!NOTE]
> Тег сеанса попадает в Cost and Usage Report как `resourceTags/user:<TagKey>` только после активации его ключа в качестве тега распределения затрат в консоли AWS Billing.

> [!WARNING]
> Если выражение CEL при обработке запроса не возвращает допустимое имя сеанса или значение тега, agentgateway отклоняет запрос. Поэтому выражение вроде `jwt.sub` ставит маршрут в зависимость от политики аутентификации клиента, заполняющей утверждения JWT. Ошибка возникает для конкретного запроса, и `--validate-only` её не обнаруживает.

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}}
Если политика доверия роли требует `sts:ExternalId`, задайте в `assumeRole.externalId` ожидаемый внешний идентификатор. Значение за пределами ограничений STS отклоняется при загрузке конфигурации. В сообщении указывается поле `policies` маршрута, а не `externalId`, например `routes[0].policies: data did not match any variant of untagged enum BackendAuthCompat`. Та же ошибка возникает при недопустимом для STS значении тега сеанса или при ошибке компиляции выражения `sessionName`.

```yaml
assumeRole:
  roleArn: arn:aws:iam::123456789012:role/agentgateway-bedrock
  externalId: tenant-a:prod/12345
```
{{< /version >}}
