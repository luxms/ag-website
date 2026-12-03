---
title: Подсчёт токенов
weight: 60
description: Подсчитывайте токены через agentgateway с помощью API подсчёта токенов Anthropic Messages.
---

API подсчёта токенов Anthropic (`/v1/messages/count_tokens`) оценивает число входных токенов запроса Anthropic Messages до отправки модели.

## Об API {#about}

Agentgateway поддерживает конечную точку подсчёта токенов Anthropic Messages с типом маршрута `anthropicTokenCount`. Используйте её, когда клиенту нужно оценить размер запроса до вызова `/v1/messages`: например, для соблюдения бюджета, предотвращения превышения контекстного окна или отображения оценки использования.

## Настройка типа маршрута {#route-type-configuration}

В упрощённой конфигурации `llm` agentgateway автоматически сопоставляет запросы `/v1/messages/count_tokens` с типом маршрута `anthropicTokenCount`. Явная настройка маршрута не требуется. Запросы подсчёта токенов Claude в Vertex AI по пути `/{version}/projects/{project}/locations/{location}/publishers/anthropic/models/count-tokens:rawPredict` также обрабатываются маршрутом типа `anthropicTokenCount`. Модель определяется по телу запроса.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: anthropic
    params:
      apiKey: "$ANTHROPIC_API_KEY"
```

Для явной настройки типа маршрута используйте формат `gateways` и `routes` и задайте тип `anthropicTokenCount` в отображении `policies.ai.routes`. В большинстве конфигураций путь `/v1/messages` также сопоставляется с типом `messages` для непосредственного запроса к модели.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 4000
routes:
- backends:
  - ai:
      name: anthropic
      provider:
        anthropic: {}
  policies:
    ai:
      routes:
        "/v1/messages": "messages"
        "/v1/messages/count_tokens": "anthropicTokenCount"
    backendAuth:
      key: "$ANTHROPIC_API_KEY"
```

> [!NOTE]
> Подробнее о маршрутизации моделей и режимах конфигурации см. [Маршрутизация моделей и псевдонимы]({{< link-hextra path="/documentation/llm/about/" >}}).

## Использование API {#using-the-api}

Отправьте запрос к `/v1/messages/count_tokens` с тем же форматом сообщения, который используется для `/v1/messages`.

{{< tabs >}}
{{% tab name="Curl" %}}

```shell
curl 'http://localhost:4000/v1/messages/count_tokens' \
--header 'Content-Type: application/json' \
--data '{
  "model": "claude-opus-4-6",
  "messages": [
    {
      "role": "user",
      "content": "How many tokens are in this request?"
    }
  ]
}'
```

{{% /tab %}}
{{% tab name="Другие" %}}

[Другие интеграции с клиентами LLM]({{< link-hextra path="/integrations/llm/clients/" >}}).

{{% /tab %}}
{{< /tabs >}}

Возможности Anthropic, такие как Messages, подсчёт токенов, расширенные рассуждения и структурированный вывод, описаны в руководстве [Провайдер Anthropic]({{< link-hextra path="/integrations/llm/providers/anthropic/" >}}) guide.
