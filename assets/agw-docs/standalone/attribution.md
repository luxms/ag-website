Атрибуция на уровне счёта означает, что идентифицирующее запрос значение попадает в собственные платёжные записи облачного провайдера. Финансовая служба анализирует те же суммы, которые выставляет провайдер. Agentgateway также может вычислять расходы команд по числу токенов и прайс-листу, но это оценка, а не данные счёта. Обоснование термина приведено в статье [Атрибуция на уровне счёта в Amazon Bedrock с agentgateway](https://agentgateway.dev/blog/2026-08-19-invoice-grade-attribution-bedrock).

Вы настраиваете значения атрибуции, а agentgateway получает каждое из проверенного им удостоверения либо из назначенного вами статического значения.

> [!NOTE]
> Атрибуция на уровне счёта зависит от провайдера. Он должен принимать значение атрибуции для каждого запроса и включать его в платёжные данные. Провайдери без соответствующего измерения биллинга этого не поддерживают. Для них выполняйте атрибуцию использования внутри agentgateway, например через [виртуальные ключи]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}).

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Настройте провайдера LLM, для которого нужна атрибуция, например [Amazon Bedrock]({{< link-hextra path="/integrations/llm/providers/bedrock/" >}}).
3. Настройте {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификацию JWT]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификацию JWT]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}){{< /version >}}, чтобы значения `jwt.*` были доступны выражениям атрибуции.

## Amazon Bedrock

Bedrock относит стоимость инференса к субъекту IAM, выполнившему вызов. Для трафика шлюза документированный подход — отдельная сессия для каждого вызывающего клиента. Agentgateway принимает роль AWS Identity and Access Management (IAM) для каждого запроса. Имя и теги сессии берутся из удостоверения клиента.

Имя сессии попадает в AWS CloudTrail и столбец субъекта IAM отчёта Cost and Usage Report. Теги отображаются как теги распределения затрат в Cost Explorer и Cost and Usage Report.

### Идентификация сессии и теги {#session-identity-and-tags}

Настройте `auth.aws.assumeRole` на модели. Каждый тег и имя сессии задаются статическим `value` либо выражением CEL `expression`, вычисляемым agentgateway для запроса.

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  policies:
    jwtAuth:
      issuer: agentgateway.dev
      audiences: [test.agentgateway.dev]
      jwks:
        file: ./manifests/jwt/pub-key
  models:
  - name: "*"
    provider: bedrock
    params:
      awsRegion: us-east-1
    auth:
      aws:
        assumeRole:
          roleArn: arn:aws:iam::123456789012:role/bedrock-invoke
          sessionName:
            expression: jwt.sub
          tags:
          - key: user
            expression: jwt.sub
          - key: team
            expression: request.headers["x-team"]
          - key: environment
            value: prod
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Параметр | Описание |
|---------|-------------|
| `roleArn` | Роль, принимаемая agentgateway для каждого запроса. Учётные данные окружения agentgateway служат исходными данными для AWS Security Token Service (STS) и должны иметь разрешения `sts:AssumeRole` и `sts:TagSession` на эту роль. |
| `sessionName` | Параметр STS `RoleSessionName` в виде статической строки или `{expression: ...}`. Имя сессии для каждого клиента позволяет различать клиентов в CloudTrail и Cost and Usage Report. Если не задано, AWS SDK генерирует случайное имя. Длина от 2 до 64 символов, соответствующих `[\w+=,.@-]`. |
| `tags` | Теги сессии STS, передаваемые agentgateway в `AssumeRole`. Каждый тег — `{key, value}` для статического значения или `{key, expression}` для вычисляемого на запрос значения. После активации ключа как тега распределения затрат он появляется в Cost and Usage Report как `resourceTags/user:<key>`. STS допускает до 50 тегов на сессию роли, ключи до 128 символов и значения до 256 символов. |

Agentgateway проверяет статические значения на ограничения STS при запуске. Выражения вычисляются для каждого запроса, и при ошибке доступ запрещается. Ошибка выражения, пустое или недопустимое значение приводят к отклонению запроса до вызова AWS. Ни один запрос не достигает Bedrock без атрибуции.

Чтобы теги появились в счёте, активируйте ключи как теги распределения затрат в консоли AWS Billing. Новые ключи становятся доступными для активации в течение 24 часов. Активированные теги применяются к использованию с момента активации.

{{% version exclude-if="1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
### Метаданные отдельных запросов {#per-request-metadata}

Bedrock также принимает метаданные каждого вызова и записывает их в журналы вызовов моделей, а не в счёт. Теги привязаны к сессии и отражаются только в агрегированных платёжных данных. Метаданные записываются для каждого вызова и обеспечивают атрибуцию отдельных промптов. Их можно запрашивать через CloudWatch Logs Insights или Amazon Athena.

Bedrock не требует метаданных запроса. Запрос без них всё равно успешен, а Bedrock записывает любые переданные клиентом данные. Обязательными их делает задание на шлюзе.

Задайте метаданные через `finalTransformation` на модели. Agentgateway применяет финальное преобразование после приведения запроса к формату провайдера. В API Converse, используемом маршрутами чата Bedrock, поле называется `requestMetadata`.

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: "*"
    provider: bedrock
    params:
      awsRegion: us-east-1
    finalTransformation:
      requestMetadata: >-
        coalesce(
          llmRequest.requestMetadata.merge({"user": jwt.sub, "team": request.headers["x-team"]}),
          {"user": jwt.sub, "team": request.headers["x-team"]}
        )
```

Клиенты могут передавать собственные метаданные в заголовке `x-bedrock-metadata`, поэтому доступны два подхода:

- **Объединение**, как в предыдущем примере. Ваши ключи имеют приоритет при конфликте, а остальные ключи клиента сохраняются. Вызов `coalesce` обязателен: `.merge` приводит к ошибке, если клиент не передал метаданные и поле отсутствует в преобразованном запросе. Тогда вызов `coalesce` использует литеральное значение.
- **Замена**. В Bedrock попадают только ваши значения, а метаданные клиента отбрасываются. Заключите выражение в кавычки, чтобы YAML прочитал его как строку, а не отображение.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: "*"
    provider: bedrock
    params:
      awsRegion: us-east-1
    finalTransformation:
      requestMetadata: '{"user": jwt.sub, "team": request.headers["x-team"]}'
```

> [!IMPORTANT]
> В отличие от тега сессии, финальное преобразование при ошибке пропускает запрос. В нём `llmRequest` — **преобразованное** тело запроса, а не исходный запрос клиента. Если выражение не вычисляется, целевое поле удаляется вместо заполнения, а запрос всё равно достигает провайдера. Поэтому опечатка в имени поля незаметно убирает атрибуцию, а вместе с ней и метаданные клиента. Подробнее см. [Преобразование запросов]({{< link-hextra path="/documentation/llm/transformations/" >}}).

Bedrock записывает метаданные запросов только при включённом журналировании вызовов моделей в регионе. Допускается до 16 записей с ключами и значениями до 256 символов из ограниченного набора. Значения вне этих ограничений отклоняются при выполнении запроса.

Финальное преобразование задаёт поля преобразованного тела запроса и охватывает API Converse, используемый маршрутами чата. Семейство `InvokeModel`, например эмбеддинги и сквозная передача, принимает метаданные через подписанный заголовок, который это преобразование не задаёт.

## Google Vertex AI

В Vertex AI agentgateway задаёт метки биллинга в нативном запросе `generateContent`, и они попадают в экспорт платёжных данных Google Cloud. Без преобразования метки запроса определяет клиент. Преобразование позволяет задать их вам.

Сначала настройте провайдера [Google Vertex AI]({{< link-hextra path="/integrations/llm/providers/vertex/" >}}). Затем задайте метки через `finalTransformation` на модели. Доступны те же подходы объединения и замены, поскольку клиенты могут передавать собственные `labels`.

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  policies:
    jwtAuth:
      issuer: agentgateway.dev
      audiences: [test.agentgateway.dev]
      jwks:
        file: ./manifests/jwt/pub-key
  models:
  - name: "*"
    provider: vertex
    params:
      vertexProject: my-project
      vertexRegion: us-east5
    finalTransformation:
      labels: >-
        coalesce(
          llmRequest.labels.merge({"tenant": jwt.sub, "cost_center": "platform"}),
          {"tenant": jwt.sub, "cost_center": "platform"}
        )
```

Для замены меток клиента вместо объединения используйте выражение в кавычках, например `labels: '{"tenant": jwt.sub, "cost_center": "platform"}'`.

Google допускает до 64 меток на запрос, с ключами и значениями до 63 символов из ограниченного набора. Vertex AI отклоняет значения вне ограничений при выполнении запроса. Строки экспорта биллинга содержат метки рядом со стоимостью. Экспорт можно группировать по `labels.tenant` или другому заданному ключу.
{{% /version %}}

## Выбор значений атрибуции {#choose-attribution-values}

Источник значения определяет доказательность счёта при споре.

- Значения `jwt.*` берутся из токена, проверенного agentgateway через `jwtAuth`. Это сведения о вошедшем пользователе, проверяемые при каждом запросе.
- Статические значения вы назначаете модели или маршруту. Используйте их для клиентов без входа, например пакетных заданий и внутренних сервисов.
- `request.headers[...]` — данные со слов клиента. Используйте их только для измерений, которые клиенту доверено указывать, например имени среды. Никогда не используйте их для удостоверения, от которого зависит распределение затрат.

Ограничивайте число уникальных значений в счёте. Каждый отдельный набор тегов создаёт отдельную сессию STS и отдельный набор строк Cost and Usage Report. Везде используйте теги команды и центра затрат, а теги пользователя — только там, где это необходимо для распределения затрат.

{{% version exclude-if="1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
Детали отдельных промптов следует хранить в метаданных запросов и журналах вызовов, а не в тегах сессий.
{{% /version %}}

## Проверка {#verify}

{{% version include-if="1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
1. Откройте AWS CloudTrail и отфильтруйте историю событий по имени `Converse` или `InvokeModel`.
2. Откройте событие и убедитесь, что `userIdentity.arn` заканчивается именем сессии, определённым agentgateway для клиента. Общее имя у всех запросов означает, что атрибуция не работает.

   ```console
   arn:aws:sts::123456789012:assumed-role/bedrock-invoke/alice@example.com
   ```

3. В консоли AWS Billing убедитесь, что ключи тегов активированы как теги распределения затрат. Затем откройте Cost Explorer, отфильтруйте сервис Bedrock и сгруппируйте по одному из ключей тегов.
{{% /version %}}
{{% version exclude-if="1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
{{< tabs >}}
{{% tab name="Amazon Bedrock" %}}
1. Откройте AWS CloudTrail и отфильтруйте историю событий по имени `Converse` или `InvokeModel`.
2. Откройте событие и убедитесь, что `userIdentity.arn` заканчивается именем сессии, определённым agentgateway для клиента. Общее имя у всех запросов означает, что атрибуция не работает.

   ```console
   arn:aws:sts::123456789012:assumed-role/bedrock-invoke/alice@example.com
   ```

3. В консоли AWS Billing убедитесь, что ключи тегов активированы как теги распределения затрат. Затем откройте Cost Explorer, отфильтруйте сервис Bedrock и сгруппируйте по одному из ключей тегов.
4. Запросите журналы вызовов моделей Bedrock в CloudWatch Logs Insights и убедитесь, что каждая запись содержит `requestMetadata` с заданными ключами.

   ```
   fields @timestamp, requestMetadata.user, requestMetadata.team
   | sort @timestamp desc
   | limit 20
   ```
{{% /tab %}}
{{% tab name="Google Vertex AI" %}}
1. Убедитесь, что для платёжного аккаунта включён [экспорт данных Cloud Billing в BigQuery](https://docs.cloud.google.com/billing/docs/how-to/export-data-bigquery).
2. Запросите таблицу подробной стоимости использования и убедитесь, что заданные ключи меток присутствуют рядом со стоимостью Vertex AI. Строки экспорта появляются в течение нескольких часов после запроса.

   ```sql
   SELECT labels.value AS tenant, SUM(cost) AS cost
   FROM `PROJECT.DATASET.gcp_billing_export_resource_v1_BILLING_ACCOUNT_ID`,
     UNNEST(labels) AS labels
   WHERE service.description = 'Vertex AI'
     AND labels.key = 'tenant'
   GROUP BY tenant
   ORDER BY cost DESC
   ```
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}

## Дополнительные сведения {#learn-more}

- [Преобразование запросов]({{< link-hextra path="/documentation/llm/transformations/" >}}): преобразования и контекст CEL.
- [Виртуальные ключи]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}): атрибуция использования внутри agentgateway.
- Настройка провайдера [Amazon Bedrock]({{< link-hextra path="/integrations/llm/providers/bedrock/" >}}).
