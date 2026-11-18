---
title: Amazon Bedrock
weight: 15
icon: /integrations/providers/bw/bedrock.svg
description: Направляйте LLM-трафик agentgateway к базовым моделям Amazon Bedrock.
---

Настройте Amazon Bedrock как провайдера LLM в agentgateway.

> [!NOTE]
> Bedrock исключает кешированные токены из сообщаемого числа входных токенов. Поле CEL `llm.inputTokens` добавляет их обратно, поэтому телеметрия, метрики и ограничения по токенам учитывают для запроса с интенсивным использованием кеша больше токенов, чем сообщает Bedrock. Чтобы получить именно число Bedrock, используйте `llm.providerInputTokens`. Подробнее см. [Поля использования токенов]({{< link-hextra path="/documentation/llm/observability/#token-usage-fields" >}}).

> [!NOTE]
> Agentgateway принимает запросы в одном из поддерживаемых [форматов API]({{< link-hextra path="/documentation/llm/api-types/" >}}) (например, со структурой тела запроса `/v1/chat/completions`) и возвращает ответы в этом формате.
> Agentgateway выполняет внутреннее преобразование между этими форматами и форматами Bedrock с помощью [Converse API](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference-call.html) Bedrock.
> Непосредственная отправка запросов в формате `Converse` или `Invoke` не поддерживается; если вам нужны эти API, подробнее см. [Сквозная передача](#passthrough).

При преобразовании для Bedrock маркеры кеширования промптов в запросах `/v1/messages` и `/v1/chat/completions` превращаются в точки кеширования Bedrock, включая маркеры на содержимом, которое преобразование не отправляет. В запросах `/v1/messages` значение Anthropic `cache_control.ttl` становится TTL точки кеширования. О том, куда переносится маркер исключённого содержимого, см. [Преобразование в формат Bedrock Converse]({{< link-hextra path="/documentation/llm/api-types/messages/#converting-to-the-bedrock-converse-format" >}}). В запросах `/v1/chat/completions` текстовая часть, состоящая только из пробельных символов, не отправляется, а её маркер переносится в конец содержимого, предшествующего этой части в том же сообщении.

Если запрос уже содержит маркеры кеширования промптов, политика `promptCaching` не добавляет точек кеширования. Подробнее см. [Кеширование промптов]({{< link-hextra path="/documentation/configuration/traffic-management/llm/#prompt-caching" >}}).

## Аутентификация {#authentication}

Прежде чем использовать Bedrock как провайдера LLM, необходимо пройти аутентификацию с помощью стандартных [источников учётных данных AWS](https://docs.aws.amazon.com/sdkref/latest/guide/creds-config-files.html).
Agentgateway автоматически обнаруживает локальные учётные данные из окружения, но их можно явно настроить через `auth.aws`.

## Конфигурация {#configuration}

Модель можно добавить в веб-интерфейсе или в файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить модель в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают ту же модель, что и на вкладке **Файл конфигурации**.

1. Настройте учётные данные AWS в терминале, где запускается agentgateway, например профиль AWS или переменные окружения.
2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
4. В раскрывающемся списке **Provider** выберите **Amazon Bedrock**.
5. Сохраните значение по умолчанию `bedrock/*` в поле **Incoming model match**.
6. Для **AWS credentials** оставьте **Ambient**. Чтобы вместо этого ввести ключ доступа, выберите **Static**. Этот вариант записывает ключ в блок `auth.aws`.
7. В поле **AWS region** введите или выберите `us-west-2`.
8. В раскрывающемся списке **Bedrock endpoint** оставьте значение по умолчанию **Prefer Runtime**. Веб-интерфейс сохраняет `params.bedrockEndpointPreference` только после выбора значения. Подробнее см. [Bedrock Mantle](#bedrock-mantle).
9. Для **Outgoing model** оставьте **Strip bedrock/**. Этот вариант удаляет префикс `bedrock/` перед пересылкой запроса. Чтобы вместо этого отправлять все запросы одной модели, выберите **Explicit** и введите идентификатор модели. Этот вариант задаёт `params.model`.

   {{< reuse-image src="img/ui-llm-add-model-bedrock-runtime.png" srcDark="img/ui-llm-add-model-bedrock-runtime-dark.png" alt="Панель Add model: провайдер Amazon Bedrock, сопоставление входящей модели bedrock/*, учётные данные AWS Ambient, регион AWS us-west-2 и конечная точка Bedrock Prefer Runtime" >}}

10. Нажмите **Save model**.

Помимо полей на вкладке **Файл конфигурации**, веб-интерфейс записывает `bedrockEndpointPreference: runtimePreferred`. Если поле не задано, Runtime также используется по умолчанию, поэтому обе конфигурации ведут себя одинаково.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "bedrock/*"
    provider: bedrock
    params:
      awsRegion: us-west-2
    transformation:
      model: llmRequest.model.stripPrefix("bedrock/")
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Параметр | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления во входящих запросах. Когда клиент отправляет `"model": "<name>"`, запрос направляется этому провайдеру. Шаблон `bedrock/*` соответствует любому имени модели, начинающемуся с `bedrock/`. |
| `provider` | Провайдер LLM; для моделей Amazon Bedrock задайте `bedrock`. |
| `params.model` | Конкретная модель Bedrock. Если задана, используется для всех запросов. Если не задана, запрос должен содержать модель для использования. |
| `params.awsRegion` | Регион AWS, в котором размещена модель Bedrock. |
| `transformation.model` | Удаляет префикс `bedrock/` из имени модели перед пересылкой запроса, чтобы провайдер получил собственное имя модели. |
{{% /tab %}}
{{< /tabs >}}

## Сквозная передача {#passthrough}

Если ваши приложения напрямую используют API AWS `Converse` или `Invoke`, agentgateway не может преобразовать эти API для других провайдеров.
Однако он может передать запрос самому Bedrock, используя подход [сквозной передачи]({{< link-hextra path="/documentation/llm/api-types/passthrough/" >}}).

Это позволяет получать данные телеметрии для таких запросов.

Сначала настройте режим сквозной передачи:

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: us.anthropic*
    provider: bedrock
    params:
      awsRegion: us-west-2
    passthrough: detect
```

Затем можно отправлять нативные запросы Converse и Invoke:

{{< tabs >}}
{{% tab name="Converse" %}}

```python
import json

import boto3

client = boto3.client(
    'bedrock-runtime',
    region_name='us-west-2',
    endpoint_url='http://localhost:4000',
)
response = client.converse(
    modelId='us.anthropic.claude-sonnet-4-6',
    messages=[
        {
            'role': 'user',
            'content': [{'text': 'give 1 word answer'}]
        }
    ]
)
print('converse response:')
print(response)
```

{{% /tab %}}
{{% tab name="Invoke" %}}

```python
import json

import boto3

client = boto3.client(
    'bedrock-runtime',
    region_name='us-west-2',
    endpoint_url='http://localhost:4000',
)
response = client.invoke_model(
    modelId='us.anthropic.claude-sonnet-4-6',
    body=json.dumps({
        'anthropic_version': 'bedrock-2023-05-31',
        'max_tokens': 10,
        'messages': [
            {
                'role': 'user',
                'content': [{'type': 'text', 'text': 'give 1 word answer'}],
            }
        ],
    }),
)
body = json.loads(response['body'].read())

print('invoke response:')
print(body)
```

{{% /tab %}}
{{< /tabs >}}


> [!NOTE]
> При сквозной передаче преобразование моделей не поддерживается, поэтому избегайте сопоставления вида `aws/*`: его нельзя преобразовать.

## Claude Platform on AWS {#claude-platform-on-aws}

Инструкции по подключению к [Claude Platform on AWS](https://docs.aws.amazon.com/claude-platform/latest/userguide/welcome.html) см. [здесь](../anthropic/#use-claude-platform-on-aws).

## Bedrock Mantle {#bedrock-mantle}

Bedrock обслуживает модели через два интерфейса API: конечную точку Runtime с API Converse и Invoke и конечную точку [Mantle](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-responses-api.html) с нативными API OpenAI и Anthropic. Некоторые модели доступны только через одну из них.

Для запросов чата конечная точка выбирается для каждой модели по тегам `runtime` и `mantle` в [каталоге стоимости моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}). Встроенный каталог, поставляемый с {{< reuse "agw-docs/snippets/agentgateway.md" >}}, уже содержит теги моделей Amazon Bedrock. Чтобы добавить теги моделей, появившихся позже вашей версии agentgateway, выполните `agctl catalog import`. Его источники по умолчанию включают `aws-bedrock-mantle`, который считывает теги из карточек моделей AWS. Для модели без обоих тегов используется только заданное предпочтение.

Задайте `params.bedrockEndpointPreference`, чтобы выбрать способ применения тегов. Предпочтение можно задать в веб-интерфейсе или в файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте **LLM** > **Models** и нажмите значок **Edit model** у модели Bedrock. Для создания модели нажмите **Add model** и выберите **Amazon Bedrock** в раскрывающемся списке **Provider**.
2. Выберите вариант в раскрывающемся списке **Bedrock endpoint**. **Prefer Runtime** записывает `runtimePreferred`, **Prefer Mantle** — `mantlePreferred`, **Runtime only (advanced)** — `runtimeOnly`, а **Mantle only (advanced)** — `mantleOnly`.
3. Нажмите **Save model**.

Раскрывающийся список **Bedrock endpoint** также доступен на панели **Add provider** страницы **LLM** > **Providers**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: bedrock
    params:
      awsRegion: us-west-2
      bedrockEndpointPreference: runtimePreferred
```
{{% /tab %}}
{{< /tabs >}}

| Значение | Выбор конечной точки |
|-------|--------------------|
| `runtimePreferred` | Использовать Runtime, кроме моделей с тегом `mantle`, но без `runtime`. Это значение по умолчанию. |
| `mantlePreferred` | Использовать Mantle, кроме моделей с тегом `runtime`, но без `mantle`. |
| `runtimeOnly` | Всегда использовать Runtime независимо от тегов. |
| `mantleOnly` | Всегда использовать Mantle независимо от тегов. |

Встроенные защитные проверки Bedrock доступны только для AI-бэкендов маршрутов и `backends`, через поля `ai.provider.bedrock.guardrailIdentifier` и `guardrailVersion`. Эти бэкенды задают предпочтение в `ai.provider.bedrock.endpointPreference`. В `llm.models` и `llm.providers` нет полей встроенных защитных проверок, а настройка `params.guardrailIdentifier` приводит к ошибке загрузки из-за неизвестного поля. Встроенной защитной проверке требуется конечная точка Runtime:

- Если любое из полей защитной проверки задано вместе с `mantlePreferred` или `mantleOnly`, конфигурация не загружается с ошибкой `Bedrock guardrails cannot be used with MantlePreferred or MantleOnly`.
- При `runtimePreferred` встроенная защитная проверка сохраняет запросы на Runtime, даже если теги модели указывают на Mantle.

Чтобы применять Bedrock Guardrails с любой из конечных точек, в том числе в `llm.models`, используйте [проверку промптов Bedrock Guardrails]({{< link-hextra path="/documentation/llm/prompt-guards/bedrock-guardrails/" >}}) в `guardrails.request[].bedrockGuardrails` или `guardrails.response[].bedrockGuardrails`.

API Kubernetes принимает те же четыре значения с заглавной буквы, например `RuntimePreferred`, в `spec.ai.provider.bedrock.endpointPreference`. Значение, скопированное из одного режима в другой, приводит к ошибке загрузки.

В веб-интерфейсе agentgateway редакторы **LLM Models** и **LLM Providers** не задают `bedrockEndpointPreference`, когда вы меняете провайдера записи на **Amazon Bedrock**. Для записи Bedrock без `bedrockEndpointPreference` в списке **Bedrock endpoint** отображается **Prefer Runtime** и сохраняется значение по умолчанию `runtimePreferred`. Веб-интерфейс записывает поле только после того, как вы выберете значение и сохраните запись.

Предпочтение применяется к четырём типам маршрутов: chat completions, messages, responses и подсчёту токенов Anthropic. Все остальные типы маршрутов игнорируют предпочтение и используют фиксированную конечную точку.

- Получение списка моделей всегда использует Mantle.
- Эмбеддинги, realtime, подсчёт токенов Gemini, обнаружение, сквозная передача и генерация содержимого всегда используют Runtime.
- Ранжирование использует отдельный хост Bedrock agent-runtime вместо конечной точки Runtime или Mantle.

Влияние предпочтения на формат запросов, принимаемый моделью, зависит от выбранной конечной точки. Модель, для которой выбран Runtime, принимает только формат Bedrock Converse, а её теги форматов чата не применяются. Модель, для которой выбран Mantle, принимает форматы из своих тегов, кроме моделей `anthropic.claude*`, которые всегда принимают формат Anthropic Messages. Подробнее см. [Теги форматов чата]({{< link-hextra path="/documentation/llm/cost-controls/costs/#chat-format-tags" >}}).

Когда запрос `/v1/messages` или `/v1/messages/count_tokens` поступает в Bedrock Mantle в формате Anthropic Messages, в нём сохраняется клиентский заголовок `anthropic-version`. Если клиент не отправил заголовок версии, используется версия по умолчанию `2023-06-01`.

> [!NOTE]
> Запросы к конечной точке Mantle подписываются для службы `bedrock-mantle`, а не `bedrock`. Если политика IAM ограничивает доступ по имени службы, предоставьте доступ к обеим, прежде чем переключать маршрут на Mantle.

## Выбор инструмента {#tool-choice}

Когда запрос чата направляется в Bedrock Runtime, значение `tool_choice` из клиентского запроса преобразуется в поле `toolChoice` Bedrock Converse.

| Клиентский `tool_choice` | `toolChoice` Bedrock |
|---|---|
| `auto` | `auto` |
| `required` (Chat Completions, Responses) или `any` (Messages) | `any` |
| Именованная функция или инструмент | `tool` с этим именем |
| `none` или не задано | Не передаётся. В Bedrock Converse нет варианта `none`. Инструменты всё равно отправляются, поэтому модель по-прежнему может вызывать их. |

Модель Bedrock определяет, какие значения она принимает. Если модель отклоняет принудительное использование инструмента, например `any` или именованный инструмент, клиент получает ошибку Bedrock. Например, модели Anthropic отклоняют принудительное использование инструментов, когда включено [расширенное размышление](https://platform.claude.com/docs/en/build-with-claude/thinking#thinking-with-tool-use). Для запросов с расширенным размышлением выбор инструмента не изменяется.

## Уровень обслуживания {#service-tier}

В запросах `/v1/chat/completions` и `/v1/responses` к Bedrock Runtime agentgateway преобразует OpenAI `service_tier` в Converse `serviceTier`. Это выбирает [уровень обслуживания](https://docs.aws.amazon.com/bedrock/latest/userguide/service-tiers-inference.html) Bedrock.

| Клиентский `service_tier` | `serviceTier` Bedrock |
|---|---|
| `priority` | `{"type": "priority"}` |
| `default` | `{"type": "default"}` |
| `flex` | `{"type": "flex"}` |
| `auto` или не задано | Не передаётся. Bedrock использует уровень по умолчанию. |
| `scale`, `fast` или `ultrafast` | Не передаётся. Bedrock использует уровень по умолчанию. Для запросов `/v1/chat/completions` эти значения также вызывают предупреждение `service tier is not supported by Bedrock`. |
| Любое другое значение | Для запросов `/v1/chat/completions` не передаётся, с тем же предупреждением. Запросы `/v1/responses` завершаются ошибкой `400` до обращения к Bedrock. Например: ``unknown variant `bogus` ``. |

Запрос `/v1/messages` не задаёт уровень обслуживания Bedrock.

Если модель Bedrock не поддерживает запрошенный уровень, запрос завершается ошибкой `400`. Например: `The provided service tier is not supported for this model`.

В более ранних версиях уровень не передавался и использовался стандартный уровень. Чтобы сохранить это поведение, не задавайте `service_tier` или установите `auto`.

Bedrock сообщает фактически использованный уровень в заголовке ответа `x-amzn-bedrock-service-tier`. Agentgateway нормализует его в `llm.serviceTier` для выбора ставок из каталога моделей. Во встроенном каталоге нет ставок уровней обслуживания Bedrock. Чтобы назначить разную стоимость уровням Bedrock, добавьте уровни `serviceTier` для своих моделей Bedrock в собственный каталог. Подробнее см. [Уровни обслуживания]({{< link-hextra path="/documentation/llm/cost-controls/costs/#service-tiers" >}}).

## Подсчёт токенов {#token-counting}

Bedrock поддерживает подсчёт токенов для моделей Anthropic через конечную точку `count_tokens`.
Agentgateway автоматически выполняет необходимое форматирование для конечной точки подсчёта токенов Bedrock.

```bash
curl -X POST http://localhost:4000/v1/messages/count_tokens \
  -H "Content-Type: application/json" \
  -d '{
    "model": "bedrock/anthropic.claude-3-5-sonnet-20241022-v2:0",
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

## Расширенное размышление и рассуждения {#extended-thinking-and-reasoning}

Расширенное размышление и рассуждения позволяют моделям обдумывать сложные задачи перед формированием ответа. Чтобы включить эту возможность, добавьте в запрос поле OpenAI `reasoning_effort`. Значение добавляется в `additionalModelRequestFields` запроса Bedrock в форме, зависящей от семейства моделей. Семейство выбирается по совпадению с идентификатором модели.

| Идентификатор модели содержит | Что получает запрос Bedrock |
|---|---|
| `gpt-oss` или `deepseek` | `reasoning_effort` со значением из вашего запроса без изменений. |
| `openai.`, кроме моделей `gpt-oss` | `reasoning.effort` со значением из вашего запроса без изменений. |
| `amazon.nova-2-` | `reasoningConfig` со значением `maxReasoningEffort`, равным `low`, `medium` или `high`. Если задать `none` или не указать `reasoning_effort`, конфигурация рассуждений не отправляется. Любое другое значение отклоняется. |
| Всё остальное | Поля размышления Claude, описанные далее в этом разделе. |

Для моделей Claude, поддерживающих адаптивное размышление, запрос отправляется с `thinking.type`, равным `adaptive`, и уровнем усилий в `output_config.effort` вместо бюджета токенов. Значение `minimal` отправляется как `low`. Модели, использующие эту форму, определяются тегом `adaptive_thinking` в [каталоге стоимости моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}). Встроенный каталог задаёт этот тег для таких моделей.

Другие модели Claude, например `us.anthropic.claude-opus-4-20250514-v1:0`, получают бюджет размышления.

| Значение `reasoning_effort` | Бюджет размышления |
|---|---|
| `minimal` или `low` | 1,024 токена |
| `medium` | 2,048 токенов |
| `high` | 4,096 токенов |
| `xhigh` | 8,192 токена |
| `max` | 16,384 токена |

Обратите внимание: `max_tokens` должен превышать бюджет размышления, а минимальный бюджет размышления составляет 1,024 токена.

```sh
curl "localhost:4000/v1/chat/completions" -H content-type:application/json -d '{
  "model": "bedrock/us.anthropic.claude-opus-4-20250514-v1:0",
  "max_tokens": 6000,
  "reasoning_effort": "high",
  "messages": [
    {
      "role": "user",
      "content": "Explain the trade-offs between consistency and availability in distributed systems."
    }
  ]
}' | jq
```

### Зашифрованные рассуждения {#encrypted-reasoning}

Некоторые модели Bedrock возвращают зашифрованные рассуждения в блоке `reasoningContent.redactedContent` вместо текста рассуждений. Способ возврата зашифрованных рассуждений agentgateway в буферизованном ответе зависит от API, используемого клиентом.

| API клиента | Зашифрованные рассуждения в ответе | Повторная передача на следующем шаге |
|---|---|---|
| `/v1/messages` | Блок `redacted_thinking`. | Отправьте блок обратно в истории сообщений. Следующий запрос Bedrock включает его как `reasoningContent.redactedContent`. |
| `/v1/responses` | Элемент рассуждений с `encrypted_content`. Рассматривайте значение как непрозрачное. Оно содержит полный блок рассуждений: текст рассуждений и его подпись либо зашифрованные данные Bedrock. Текст рассуждений не зашифрован, и защитные проверки ответа его не маскируют. | Отправьте элемент рассуждений обратно во входных данных. Следующий запрос Bedrock включает подписанные рассуждения как `reasoningContent.reasoningText` с подписью, а зашифрованные — как `reasoningContent.redactedContent`. Для повторной передачи элемента agentgateway достаточно только `encrypted_content`, поэтому клиент, возвращающий лишь `encrypted_content`, тоже работает. |
| `/v1/chat/completions` | Не передаётся, поскольку в формате Chat Completions нет поля для зашифрованных рассуждений. Подписанный текст рассуждений по-прежнему поступает в `reasoning_content` и `reasoning_signature`. | Невозможно. |

Повторно передавайте зашифрованные рассуждения из потоковых ответов так же, как из буферизованных. События потока зависят от API клиента.

| API клиента | Потоковая передача рассуждений |
|---|---|
| `/v1/messages` | Текст передаётся событиями `thinking_delta`, подпись — `signature_delta`. Зашифрованные рассуждения поступают одним блоком `redacted_thinking` после завершения блока Bedrock. |
| `/v1/responses` | Каждый блок рассуждений становится выходным элементом `reasoning` перед элементом `message`. Текст передаётся событиями `response.reasoning_text.delta`. Событие `response.output_item.done` этого элемента содержит `encrypted_content` — такое же непрозрачное представление полных рассуждений, как в буферизованном ответе. |
| `/v1/chat/completions` | Текст передаётся в `reasoning_content`, подпись — в `reasoning_signature`. Зашифрованные рассуждения не передаются. |

Для потоков `/v1/messages` agentgateway буферизует зашифрованные рассуждения до завершения блока. Если буферизованные фрагменты превышают ограничение буфера LLM, поток выдаёт событие `api_error` с сообщением `Stream processing error` и останавливается. Ограничение равно 32 MiB, если вы не задали `frontendPolicies.http.maxBufferSize`. Подробнее см. [Буферизация тела]({{< link-hextra path="/documentation/configuration/traffic-management/buffer/" >}}).

## Структурированные ответы {#structured-outputs}

Структурированные ответы ограничивают вывод модели заданной схемой JSON. Передайте определение схемы в поле OpenAI `response_format` запроса. Agentgateway автоматически преобразует его в нативный формат Bedrock.

```sh
curl "localhost:4000/v1/chat/completions" -H content-type:application/json -d '{
  "model": "bedrock/us.anthropic.claude-opus-4-20250514-v1:0",
  "max_tokens": 256,
  "response_format": {
    "type": "json_schema",
    "json_schema": {
      "name": "answer_schema",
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
