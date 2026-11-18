---
title: Anthropic
weight: 15
icon: /integrations/providers/bw/anthropic.svg
description: Направляйте трафик LLM из agentgateway к моделям Claude от Anthropic.
---

Настройте Anthropic (модели Claude) как провайдера LLM в agentgateway.

> [!NOTE]
> Anthropic исключает кэшированные токены из сообщаемого числа входных токенов. Поле CEL `llm.inputTokens` добавляет их обратно, поэтому телеметрия, метрики и лимиты по токенам учитывают запрос с большой долей кэша выше, чем сообщает Anthropic. Для исходного значения Anthropic используйте `llm.providerInputTokens`. Подробнее см. [Поля использования токенов]({{< link-hextra path="/documentation/llm/observability/#token-usage-fields" >}}).

Для автоматического добавления маркеров кэша промптов задайте модели `promptCaching`. Подробнее см. [Кэширование промптов]({{< link-hextra path="/documentation/configuration/traffic-management/llm/#prompt-caching" >}}).

## Конфигурация {#configuration}

Для обычного подключения с ключом API используйте следующую конфигурацию. Раздел AWS SigV4 ниже нужен только для Claude Platform on AWS или собственного способа подписи.

Добавьте модель через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить модель в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают ту же модель, что и вкладка **Файл конфигурации**.

1. Задайте ключ API в переменной окружения `ANTHROPIC_API_KEY`. При сохранении модели веб-интерфейс проверяет наличие этой переменной.

   ```sh
   export ANTHROPIC_API_KEY='<your-api-key>'
   ```

2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
4. В списке **Provider** выберите **Anthropic**.
5. Оставьте значение по умолчанию `anthropic/*` в поле **Incoming model match**.
6. В поле **Provider API key** выберите **Env var** и введите `ANTHROPIC_API_KEY`.
7. В поле **Outgoing model** оставьте **Strip anthropic/**. Этот вариант удаляет префикс `anthropic/` перед отправкой запроса. Чтобы направлять все запросы к одной модели, выберите **Explicit** и введите имя модели. Этот вариант задаёт `params.model`.

   {{< reuse-image src="img/ui-llm-add-model-anthropic-prefix.png" srcDark="img/ui-llm-add-model-anthropic-prefix-dark.png" alt="Панель добавления модели с провайдером Anthropic, шаблоном anthropic/* для входящих запросов и ключом API из переменной окружения ANTHROPIC_API_KEY" >}}

8. Нажмите **Save model**.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "anthropic/*"
    provider: anthropic
    params:
      apiKey: "$ANTHROPIC_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("anthropic/")
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Параметр | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления с входящими запросами. Когда клиент отправляет `"model": "<name>"`, запрос направляется этому провайдеру. Шаблон `anthropic/*` соответствует любому имени с префиксом `anthropic/`. |
| `provider` | Провайдер LLM. Для моделей Claude укажите `anthropic`. |
| `params.model` | Конкретная модель Claude. Если поле задано, эта модель используется для всех запросов. Иначе модель должна быть указана в запросе. |
| `params.apiKey` | Ключ API Anthropic для аутентификации. |
| `transformation.model` | Удаляет префикс `anthropic/` из имени модели перед отправкой запроса, чтобы провайдер получил собственное имя модели. |
{{% /tab %}}
{{< /tabs >}}

## Пример запроса {#example-request}

После запуска agentgateway с конфигурацией из предыдущего раздела отправьте запрос к `v1/messages`. Пересылаемый запрос содержит заголовок авторизации `x-api-key`. Если клиент не передаёт `anthropic-version`, используется версия `2023-06-01` по умолчанию. Иначе значение клиентского `anthropic-version` передаётся в Anthropic. Anthropic API возвращает ответ клиенту.

```sh
curl -X POST http://localhost:4000/v1/messages \
  -H "Content-Type: application/json" \
  -d '{
    "model": "anthropic/claude-opus-4-6",
    "max_tokens": 100,
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

Пример ответа:

```json
{
  "model": "claude-opus-4-6",
  "usage": {
    "input_tokens": 9,
    "output_tokens": 21,
    "cache_creation_input_tokens": 0,
    "cache_read_input_tokens": 0,
    "cache_creation": {
      "ephemeral_5m_input_tokens": 0,
      "ephemeral_1h_input_tokens": 0
    },
    "service_tier": "standard"
  },
  "content": [
    {
      "text": "Hi there! How are you doing today? Is there anything I can help you with?",
      "type": "text"
    }
  ],
  "id": "msg_01QdUEuzvXfjLh1HfMQd4UHP",
  "type": "message",
  "role": "assistant",
  "stop_reason": "end_turn",
  "stop_sequence": null
}
```

## Отправка встроенных файлов через Chat Completions {#send-inline-files-through-chat-completions}

В запросе `/v1/chat/completions` к Anthropic agentgateway преобразует встроенный элемент содержимого `file` в блок `document` Anthropic. Требуемый формат `file.file_data` и отклоняемые файловые элементы описаны в разделе [Файлы при преобразовании маршрута]({{< link-hextra path="/documentation/llm/api-types/completions/#file-parts-on-a-converted-route" >}}).

## Подсчёт токенов {#token-counting}

Используйте API `count_tokens` Anthropic для оценки токенов до отправки запроса. Если клиент передаёт заголовок `anthropic-version`, используется его значение. Иначе применяется версия `2023-06-01` по умолчанию. Запрос имеет формат Anthropic API.

```bash
curl -X POST http://localhost:4000/v1/messages/count_tokens \
  -H "Content-Type: application/json" \
  -d '{
    "model": "anthropic/claude-opus-4-6",
    "messages": [{"role": "user", "content": "Hello!"}],
    "system": "You are a helpful assistant."
  }'
```

Пример ответа:

```json
{
  "input_tokens": 15
}
```

## Расширенные рассуждения {#extended-thinking-and-reasoning}

Расширенные рассуждения позволяют Claude обдумывать сложные задачи перед формированием ответа. Для включения добавьте соответствующие параметры в запрос.

> [!NOTE]
> Расширенные рассуждения требуют модели Claude с их поддержкой, например `claude-opus-4-6`.

Этот раздел описывает маршрут с прямым обращением к Anthropic Messages API. Если клиент Chat Completions обращается к Anthropic, запрос преобразуется в Messages, а история рассуждений переносится между ходами только при возврате клиентом `reasoning_signature`. Подробнее см. [Перенос рассуждений при преобразовании маршрута]({{< link-hextra path="/documentation/llm/api-types/completions/#reasoning-carryover-on-a-converted-route" >}}).

Для включения расширенных рассуждений добавьте в запрос `thinking.type`. Поле `output_config.effort` управляет объёмом рассуждений модели.

Поддерживаются следующие значения:

**Поле `thinking`**
| Значение `type` | Дополнительные поля | Поведение |
|---|---|---|
| `adaptive` | `output_config.effort` | Модель решает, нужны ли рассуждения и в каком объёме. Требует заданного `output_config.effort`. |
| `enabled` | `budget_tokens: <number>` | Явно включает рассуждения с фиксированным бюджетом токенов. Работает без `output_config`. |
| `disabled` | нет | Явно отключает рассуждения. |

**Поле `output_config`**

У `output_config` два независимых вложенных поля. Используйте одно из них или оба.

| Вложенное поле | Описание |
|---|---|
| `effort` | Управляет уровнем усилий рассуждения. Допустимы `low`, `medium`, `high`, `max`. |
| `format` | Ограничивает ответ схемой JSON. Задайте `type: json_schema` и объект `schema`. Подробнее см. [Структурированный вывод](#structured-outputs). |


Следующий пример использует адаптивные расширенные рассуждения. При этом также необходимо задать поле `output_config.effort`.

```sh
curl "localhost:4000/v1/messages" -H content-type:application/json -d '{
  "model": "anthropic/claude-opus-4-6",
  "max_tokens": 1024,
  "thinking": {
    "type": "adaptive"
  },
  "output_config": {
    "effort": "high"
  },
  "messages": [
    {
      "role": "user",
      "content": "Explain the trade-offs between consistency and availability in distributed systems."
    }
  ]
}' | jq
```

Пример вывода:
```console
{
  "id": "msg_01HVEzWf4NJrsKyVeEUDnHNW",
  "type": "message",
  "role": "assistant",
  "model": "claude-opus-4-6",
  "content": [
    {
      "type": "thinking",
      "thinking": "Let me think through the trade-offs between consistency and availability..."
    },
    {
      "type": "text",
      "text": "# Consistency vs. Availability in Distributed Systems\n\n..."
    }
  ],
  "stop_reason": "end_turn",
  "stop_sequence": null,
  "usage": {
    "input_tokens": 21,
    "output_tokens": 1024
  }
}
```

## Структурированный вывод {#structured-outputs}

Структурированный вывод ограничивает ответ модели заданной схемой JSON. Определение схемы необходимо передать в запросе.

Передайте определение схемы JSON в поле `output_config.format`.

```sh
curl "localhost:4000/v1/messages" -H content-type:application/json -d '{
  "model": "anthropic/claude-opus-4-6",
  "max_tokens": 256,
  "output_config": {
    "format": {
      "type": "json_schema",
      "schema": {
        "type": "object",
        "properties": {
          "answer": { "type": "string" },
          "confidence": { "type": "number" }
        },
        "required": ["answer", "confidence"],
        "additionalProperties": false
      }
    }
  },
  "messages": [
    {
      "role": "user",
      "content": "Is the sky blue? Respond with your answer and a confidence score between 0 and 1."
    }
  ]
}' | jq
```

Пример вывода:
```console
{
  "id": "msg_01PsCxtLN1vftAKZgvWXhCan",
  "type": "message",
  "role": "assistant",
  "model": "claude-opus-4-6",
  "content": [
    {
      "type": "text",
      "text": "{\"answer\":\"Yes, the sky is blue during clear daytime conditions.\",\"confidence\":0.98}"
    }
  ],
  "stop_reason": "end_turn",
  "stop_sequence": null,
  "usage": {
    "input_tokens": 29,
    "output_tokens": 28
  }
}
```


## Использование Claude Platform on AWS {#use-claude-platform-on-aws}

[Claude Platform on AWS](https://docs.aws.amazon.com/claude-platform/latest/userguide/welcome.html) размещает нативный Anthropic Messages API в инфраструктуре AWS по адресу `aws-external-anthropic.{region}.api.aws`. Поскольку это тот же Anthropic Messages API, направьте провайдера `anthropic` к конечной точке AWS и выберите аутентификацию ключом API или AWS SigV4.

{{< tabs >}}
{{% tab name="Ключ API" %}}

Сохраните ключ API Claude Platform on AWS в переменной окружения или файле и укажите ссылку в конфигурации провайдера. Переопределите хост бэкенда адресом конечной точки Claude Platform.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: "*"
    provider: anthropic
    requestHeaders:
      set:
        # Replace with your workspace ID
        anthropic-workspace-id: wrkspc_XXXXX
    params:
      apiKey: $ANTHROPIC_AWS_API_KEY
      # Replace with your region
      baseUrl: https://aws-external-anthropic.us-west-2.api.aws/v1
```

| Параметр                                    | Описание |
|---------------------------------------------|-------------|
| `requestHeaders.set.anthropic-workspace-id` | Идентификатор рабочего пространства Anthropic, определяющего область запроса. Замените `wrkspc_XXXXX` своим идентификатором. |
| `params.baseUrl`                            | Полный URL Claude Platform со схемой и `/v1`: `https://aws-external-anthropic.{region}.api.aws/v1`. |
| `params.apiKey`                             | Ключ API. |

{{% /tab %}}
{{% tab name="AWS SigV4" %}}

Используйте учётные данные IAM окружения, например IRSA, профиль экземпляра EC2 или профиль AWS SSO, чтобы agentgateway подписывал запросы SigV4. Задайте `auth.aws.serviceName: aws-external-anthropic` — имя сервиса SigV4, ожидаемое Claude Platform.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: "claude-platform/*"
    provider: anthropic
    requestHeaders:
      set:
        anthropic-workspace-id: wrkspc_XXXXX
    params:
      awsRegion: us-west-2
      baseUrl: https://aws-external-anthropic.us-west-2.api.aws/v1
    auth:
      aws:
        serviceName: aws-external-anthropic
    transformation:
      model: llmRequest.model.stripPrefix("claude-platform/")
```

| Параметр | Описание |
|---------|-------------|
| `name` | Соответствует именам моделей с префиксом `claude-platform/`, позволяя маршрутизировать Claude Platform вместе с другими моделями Anthropic. |
| `transformation.model` | Удаляет `claude-platform/`, чтобы провайдер получал имя вида `claude-sonnet-4-5`. |
| `requestHeaders.set.anthropic-workspace-id` | Идентификатор рабочего пространства Anthropic, определяющего область запроса. Замените `wrkspc_XXXXX` своим идентификатором. |
| `params.baseUrl` | Полный базовый URL Claude Platform со схемой и префиксом пути `/v1`. |
| `auth.aws.serviceName` | Имя сервиса SigV4. Claude Platform требует `aws-external-anthropic`. Для подписи каждого запроса используются неявные учётные данные AWS из окружения рабочей нагрузки. |

{{% /tab %}}
{{< /tabs >}}

## Использование Claude в Azure AI Foundry {#use-claude-on-azure-ai-foundry}

Для использования моделей Claude через Azure AI Foundry настройте провайдера `azure` с `azureResourceType: foundry` и именем модели Claude. Agentgateway автоматически направляет запросы нативной конечной точке Anthropic и добавляет необходимые заголовки. Дополнительная настройка не требуется.

Инструкции по настройке см. в разделе [Использование моделей Claude в Azure AI Foundry]({{< link-hextra path="/integrations/llm/providers/azure/#use-claude-models-on-azure-ai-foundry" >}}).

## Подключение Claude Code {#connect-to-claude-code}

О маршрутизации трафика Claude Code CLI через agentgateway см. [Руководство по интеграции Claude Code]({{< link-hextra path="/integrations/llm/clients/claude-code" >}}).
