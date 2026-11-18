---
title: Сквозная передача
weight: 50
description: Передавайте запросы провайдеру без преобразования.
---

Тип маршрута `passthrough` передаёт запросы провайдеру LLM как есть, без преобразования между форматами API.

## Об API {#about}

По умолчанию agentgateway распознаёт известные конечные точки, например `/v1/chat/completions`, `/v1/messages` и `/v1/responses`, и преобразует форматы API провайдеров. Тип маршрута `passthrough` передаёт запрос провайдеру бэкенда без изменений.

Используйте сквозную передачу для конечных точек без встроенного преобразования в agentgateway или когда провайдер должен получить запрос ровно в том виде, в каком его отправил клиент. Запрос не интерпретируется как трафик LLM, поэтому к нему не применяются политики LLM: защита промптов, обогащение промптов и ограничения частоты на основе тела запроса.

В упрощённой конфигурации `llm` любой путь, не соответствующий известной конечной точке, автоматически получает тип маршрута `passthrough`.

## Настройка типа маршрута {#route-type-configuration}

Чтобы передавать весь трафик без интерпретации, задайте модели `passthrough: opaque` в упрощённой конфигурации `llm`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
    passthrough: opaque
```

Чтобы использовать сквозную передачу для путей без совпадения в формате `gateways` и `routes`, сопоставьте шаблон пути `*` с типом маршрута `passthrough`.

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
        "/v1/chat/completions": "completions"
        "*": "passthrough"
    backendAuth:
      key: "$OPENAI_API_KEY"
```

## Извлечение телеметрии из сквозного трафика {#extract-telemetry-from-passthrough-traffic}

Чтобы передавать запросы насквозь, по возможности извлекая данные использования токенов и ограничений частоты, задайте `passthrough: detect`. В этом режиме запрос и ответ анализируются для записи телеметрии, но защитные проверки не применяются.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
    passthrough: detect
```

Подробнее о метриках и наблюдаемости LLM см. [Наблюдение за трафиком]({{< link-hextra path="/documentation/llm/observability/" >}}).
