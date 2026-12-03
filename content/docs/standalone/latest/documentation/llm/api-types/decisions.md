---
title: Decisions и SystemOne
weight: 34
description: Направляйте запросы OpenAI Decisions и TypeSafe SystemOne через agentgateway и учитывайте токены.
---

## Об API {#about}

{{< reuse "agw-docs/snippets/decisions-about.md" >}}

### Поддерживаемые провайдеры {#supported-providers}

Следующие провайдеры принимают запросы API Decisions и SystemOne. Остальные провайдеры, например `anthropic`, `bedrock` и `vertex`, отклоняют запросы в этих форматах с ошибкой `400`.

В таблице «Нативная передача» означает, что провайдер принимает формат и {{< reuse "agw-docs/snippets/agentgateway.md" >}} передаёт запрос без изменений. «Преобразование» означает, что {{< reuse "agw-docs/snippets/agentgateway.md" >}} преобразует запрос в формат, принимаемый провайдером.

| Провайдер | Запросы Decisions (`/v1/decisions`) | Запросы SystemOne (`/v1/systemone`) |
|----------|--------------------------------------|--------------------------------------|
| [`openAI`]({{< link-hextra path="/integrations/llm/providers/openai/" >}}) | Нативная передача. | Преобразование в формат OpenAI Decisions API. |
| [`typesafe`]({{< link-hextra path="/integrations/llm/providers/typesafe/" >}}) | Преобразование в формат SystemOne API. | Нативная передача. |
| [`azure`]({{< link-hextra path="/integrations/llm/providers/azure/" >}}) с типом ресурса `openAI` | Нативная передача. | Преобразование в формат OpenAI Decisions API. |
| [`azure`]({{< link-hextra path="/integrations/llm/providers/azure/" >}}) с типом ресурса `foundry` | Преобразование в формат SystemOne API. | Нативная передача. |
| [`copilot`]({{< link-hextra path="/integrations/llm/providers/copilot/" >}}) с моделью другого разработчика, кроме Anthropic, поддерживающей SystemOne, например `microsoft-decision-1` | Преобразование в формат SystemOne API. | Нативная передача. |
| [`gemini`]({{< link-hextra path="/integrations/llm/providers/gemini/" >}}) | Преобразование в Gemini Decisions API (`/v1beta/decisions`). | Преобразование в Gemini Decisions API (`/v1beta/decisions`). |
| [`custom`]({{< link-hextra path="/integrations/llm/providers/custom/" >}}) с `decisions`, без `systemOne` | Нативная передача. | Преобразование в формат OpenAI Decisions API. |
| [`custom`]({{< link-hextra path="/integrations/llm/providers/custom/" >}}) с `systemOne`, без `decisions` | Преобразование в формат SystemOne API. | Нативная передача. |
| [`custom`]({{< link-hextra path="/integrations/llm/providers/custom/" >}}) с `decisions` и `systemOne` | Нативная передача. | Нативная передача. |

### Требования к собственным провайдерам {#custom-provider-requirements}

Провайдер `custom` должен объявить в `formats` хотя бы один формат: `decisions` или `systemOne`. Если `formats` не задано или содержит только другие форматы, обе конечные точки возвращают `400`. В сообщении об ошибке указаны формат запроса и провайдер:

```console
failed to process LLM request: unsupported conversion: from Decisions to provider custom
```

{{< reuse "agw-docs/snippets/decisions-format-conversion.md" >}}

## Настройка типа маршрута Decisions {#map-the-decisions-route-type}

В упрощённой конфигурации `llm` настройка маршрутов не требуется. Agentgateway сопоставляет `/v1/decisions` с `decisions`, а `/v1/systemone` — с `systemOne`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```

Для провайдера `custom` объявите формат бэкенда `decisions` или `systemOne`. Agentgateway добавляет `/decisions` или `/systemone` к `baseUrl`. В этом примере используется `decisions`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: decisions-model
    provider:
      custom:
        formats:
        - type: decisions
    params:
      apiKey: "$CUSTOM_PROVIDER_API_KEY"
      baseUrl: "https://api.example.com/v1"
```

Для явной маршрутизации используйте конфигурацию `gateways` и `routes`. В `policies.ai.routes` сопоставьте `/v1/decisions` с `decisions`, а `/v1/systemone` — с `systemOne`.

Без этого отображения запросы получают тип `completions` по умолчанию. Запрос Decisions завершается ошибкой `failed to parse Completions request`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 4000
routes:
- backends:
  - ai:
      name: openai
      provider:
        openAI: {}
  policies:
    ai:
      routes:
        "/v1/decisions": "decisions"
        "/v1/systemone": "systemOne"
        "/v1/chat/completions": "completions"
        "*": "passthrough"
    backendAuth:
      key: "$OPENAI_API_KEY"
```

{{% reuse "agw-docs/snippets/review-table.md" %}}

| Параметр | Описание |
|---------|-------------|
| `policies.ai.routes."/v1/decisions"` | Обрабатывает запросы по этому пути как запросы Decisions. |
| `policies.ai.routes."/v1/systemone"` | Обрабатывает запросы по этому пути как запросы SystemOne. Провайдер OpenAI получает их в формате Decisions. О преобразовании полей см. [«Запросы SystemOne API к OpenAI Decisions API»](#systemone-to-decisions). |
| `policies.ai.routes."*"` | Передаёт запросы по всем другим путям без изменений. |

> [!TIP]
> Подробнее о маршрутизации моделей и режимах конфигурации см. [Маршрутизация моделей и псевдонимы]({{< link-hextra path="/documentation/llm/about/" >}}).

## Отправка запроса Decisions {#send-a-decisions-request}

Отправьте запрос с входными данными и списком вопросов к конечной точке `/v1/decisions`. Замените `<decisions-model>` моделью OpenAI с поддержкой Decisions API.

```sh
curl http://localhost:4000/v1/decisions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "<decisions-model>",
    "input": [{"role": "user", "content": [{"type": "input_text", "text": "The package was left in the rain and the box is soaked through."}]}],
    "questions": [{"type": "predicate", "name": "visible_damage", "instructions": "Does the customer report visible damage to the package?"}]
  }'
```

Пример вывода:

```json
{
  "model": "<decisions-model>",
  "answers": [
    {"type": "predicate", "name": "visible_damage", "probability": 0.64}
  ],
  "usage": {"input_tokens": 156, "output_tokens": 0, "total_tokens": 156}
}
```

Чтобы задать тот же вопрос в SystemOne, передайте входные данные в `state`, а вопросы — в отображении с именами в качестве ключей.

Тип вопроса `noul` в SystemOne соответствует `predicate` в Decisions. Оба возвращают вероятность истинности утверждения.

```sh
curl http://localhost:4000/v1/systemone \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "<decisions-model>",
    "state": [{"role": "user", "content": "The package was left in the rain and the box is soaked through."}],
    "questions": {"visible_damage": {"type": "noul", "instructions": "Does the customer report visible damage to the package?"}}
  }'
```

Пример вывода:

```json
{
  "model": "<decisions-model>",
  "answers": {"visible_damage": {"type": "noul", "noul": 0.64}},
  "usage": {"input_tokens": 156, "output_tokens": 0}
}
```

## Проверка учёта токенов {#verify-token-tracking}

После завершения запроса убедитесь, что {{< reuse "agw-docs/snippets/agentgateway.md" >}} записал использование токенов в метрики.

```sh
curl -s http://localhost:15020/metrics | grep 'agentgateway_gen_ai_client_token_usage_sum.*gen_ai_operation_name="decisions"'
```

Пример вывода:

```console
agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type="input",gen_ai_operation_name="decisions",gen_ai_system="openai",gen_ai_request_model="<decisions-model>",...} 156.0
agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type="output",gen_ai_operation_name="decisions",gen_ai_system="openai",gen_ai_request_model="<decisions-model>",...} 0.0
```

Подробнее о метриках LLM см. [Наблюдение за трафиком]({{< link-hextra path="/documentation/llm/observability/#view-llm-metrics" >}}).
