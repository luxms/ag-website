---
title: Переранжирование
weight: 45
description: Отправляйте запросы переранжирования через agentgateway с помощью Rerank API, совместимого с Cohere.
---

Rerank API (`/v2/rerank`) оценивает соответствие списка документов запросу и возвращает наиболее релевантные результаты в порядке ранжирования.

## Об API {#about}

Agentgateway поддерживает Rerank API, совместимый с Cohere. Используйте переранжирование, если у вас уже есть набор документов-кандидатов, например из поиска по ключевым словам или векторного поиска, и модель должна упорядочить их по релевантности запросу.

Agentgateway также распознаёт `/v1/rerank` как маршрут переранжирования, но совместимой с Cohere конечной точкой является `/v2/rerank`.

## Настройка типа маршрута {#route-type-configuration}

В упрощённой конфигурации `llm` agentgateway автоматически назначает запросам `/v2/rerank` тип маршрута `rerank`, поэтому явно настраивать маршрут не требуется.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: cohere
    params:
      apiKey: "$COHERE_API_KEY"
```

Для явной настройки типа маршрута используйте формат `gateways` и `routes` и задайте тип `rerank` в отображении `policies.ai.routes`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 4000
routes:
- backends:
  - ai:
      name: cohere
      provider:
        custom:
          formats:
          - type: rerank
      hostOverride: api.cohere.ai:443
  policies:
    ai:
      routes:
        "/v2/rerank": "rerank"
    backendAuth:
      key: "$COHERE_API_KEY"
```

> [!NOTE]
> Подробнее о маршрутизации моделей и режимах конфигурации см. [Маршрутизация моделей и псевдонимы]({{< link-hextra path="/documentation/llm/about/" >}}).

## Использование API {#using-the-api}

Отправьте запрос к конечной точке `/v2/rerank` с поисковым запросом и документами-кандидатами. Ответ ранжирует документы по релевантности.

{{< tabs >}}
{{% tab name="Curl" %}}

```shell
curl 'http://localhost:4000/v2/rerank' \
--header 'Content-Type: application/json' \
--data '{
  "model": "rerank-v3.5",
  "query": "What does agentgateway do?",
  "documents": [
    "agentgateway routes, secures, and observes agent and LLM traffic.",
    "A bicycle drivetrain transfers power from pedals to wheels.",
    "Vector databases store embeddings for semantic search."
  ],
  "top_n": 2
}'
```

{{% /tab %}}
{{% tab name="Другие" %}}

[Другие интеграции с клиентами LLM]({{< link-hextra path="/integrations/llm/clients/" >}}).

{{% /tab %}}
{{< /tabs >}}

Подробнее о настройке Cohere см. руководство [Провайдер Cohere]({{< link-hextra path="/integrations/llm/providers/cohere/" >}}) guide.
