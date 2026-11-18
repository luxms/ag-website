---
title: Decisions
weight: 34
description: Направляйте запросы OpenAI Decisions и TypeSafe SystemOne через agentgateway и учитывайте токены.
---

Направляйте запросы OpenAI Decisions и TypeSafe SystemOne API через {{< reuse "agw-docs/snippets/agentgateway.md" >}} для учёта токенов и наблюдаемости.

## Об API {#about}

OpenAI Decisions API (`/v1/decisions`) отвечает на список вопросов о входных данных. Каждый вопрос представляет собой предикат, выбор или оценку. Ответ содержит по одному результату на вопрос.

TypeSafe SystemOne API (`/v1/systemone`) использует другой формат для тех же типов вопросов. {{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} преобразует запросы и ответы между этими форматами с учётом клиента и провайдера.

Учитывайте следующие особенности запросов Decisions и SystemOne.

| Особенность | Описание |
| -- | -- |
| Модель | В запросе необходимо указать модель, если провайдер не задаёт модель по умолчанию. |
| Телеметрия | Оба формата используют имя операции `decisions`. Если ответ содержит поля использования, телеметрия фиксирует модель и использование токенов. |
| Политики | Защитные проверки запросов и ответов и политика `prompts` не применяются к запросам Decisions или SystemOne. |

### Поддерживаемые провайдеры {#supported-providers}

Следующие провайдеры принимают запросы Decisions и SystemOne. Остальные отклоняют их.

| Провайдер | Запросы Decisions (`/v1/decisions`) | Запросы SystemOne (`/v1/systemone`) |
|----------|--------------------------------------|--------------------------------------|
| [`openAI`]({{< link-hextra path="/integrations/llm/providers/openai/" >}}) | Отправляются в исходном формате. | Преобразуются в формат Decisions. |
| [`typesafe`]({{< link-hextra path="/integrations/llm/providers/typesafe/" >}}) | Преобразуются в формат SystemOne. | Отправляются в исходном формате. |
| [`azure`]({{< link-hextra path="/integrations/llm/providers/azure/" >}}) с типом ресурса `foundry` | Преобразуются в формат SystemOne. | Отправляются в исходном формате. |
| [`custom`]({{< link-hextra path="/integrations/llm/providers/custom/" >}}) с `decisions`, без `systemOne` | Отправляются в исходном формате. | Преобразуются в формат Decisions. |
| [`custom`]({{< link-hextra path="/integrations/llm/providers/custom/" >}}) с `systemOne`, без `decisions` | Преобразуются в формат SystemOne. | Отправляются в исходном формате. |

Если собственный провайдер объявляет оба формата, каждый запрос использует исходный формат.

### Требования к собственным провайдерам {#custom-provider-requirements}

Провайдер `custom` должен объявить `decisions` или `systemOne` в `formats`. Если `formats` не задан или содержит только другие форматы, обе конечные точки возвращают `400`. Ошибка содержит формат запроса и провайдера:

```console
failed to process LLM request: unsupported conversion: from Decisions to provider custom
```

В версии 1.6 не было типов маршрутов Decisions и SystemOne. Конфигурация `llm` передавала оба пути провайдеру без изменений. После обновления добавьте поддерживаемый сервером формат в `formats`, чтобы продолжить обслуживать эти запросы.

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
| `policies.ai.routes."/v1/systemone"` | Обрабатывает запросы по этому пути как запросы SystemOne. Провайдер OpenAI получает их после преобразования в формат Decisions. |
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
