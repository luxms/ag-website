---
title: Векторные представления
weight: 35
description: Отправляйте запросы векторизации через agentgateway с помощью Embeddings API, совместимого с OpenAI.
---

Embeddings API (`/v1/embeddings`) создаёт векторные представления текста для поиска, извлечения информации, кластеризации и других семантических задач.

## Об API {#about}

Agentgateway поддерживает Embeddings API, совместимый с OpenAI. Запросы к `/v1/embeddings` направляются настроенному провайдеру с теми же средствами маршрутизации, аутентификации, наблюдаемости и применения политик, что и остальной трафик LLM.

## Настройка типа маршрута {#route-type-configuration}

В упрощённой конфигурации `llm` agentgateway автоматически назначает запросам `/v1/embeddings` тип маршрута `embeddings`, поэтому явно настраивать маршрут не требуется.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```

Для явной настройки типа маршрута используйте формат `gateways` и `routes` и задайте тип `embeddings` в отображении `policies.ai.routes`.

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
        "/v1/embeddings": "embeddings"
    backendAuth:
      key: "$OPENAI_API_KEY"
```

Без записи `embeddings` agentgateway разбирает запрос `/v1/embeddings` как запрос Chat Completions. Запрос завершается ответом `400` с сообщением, содержащим фрагмент ``missing field `messages` ``.

> [!NOTE]
> Подробнее о маршрутизации моделей и режимах конфигурации см. [Маршрутизация моделей и псевдонимы]({{< link-hextra path="/documentation/llm/about/" >}}).

## Использование API {#using-the-api}

Отправьте запрос к конечной точке `/v1/embeddings`. Ответ содержит векторное представление каждого входного элемента.

{{< tabs >}}
{{% tab name="Curl" %}}

```shell
curl 'http://localhost:4000/v1/embeddings' \
--header 'Content-Type: application/json' \
--data '{
  "model": "text-embedding-3-small",
  "input": [
    "agentgateway routes LLM traffic",
    "embeddings turn text into vectors"
  ]
}'
```

{{% /tab %}}
{{% tab name="Другие" %}}

[Другие интеграции с клиентами LLM]({{< link-hextra path="/integrations/llm/clients/" >}}).

{{% /tab %}}
{{< /tabs >}}

## Модели Amazon Bedrock Titan {#titan}

Модели текстовых эмбеддингов Amazon Bedrock Titan принимают одну строку на запрос. Запрос с массивом `input` завершается ответом `400` с сообщением `Titan requires a single string input`. Для запросов к Titan задайте `encoding_format` равным `float`. При `base64` поле ответа `embedding` будет пустым. SDK OpenAI для Python отправляет `base64`, если формат явно не задан.
