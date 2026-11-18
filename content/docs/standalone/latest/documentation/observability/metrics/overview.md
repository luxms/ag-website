---
title: Просмотр и настройка метрик
weight: 10
description: "Просматривайте метрики agentgateway для анализа трафика, LLM, MCP и соединений."
---

Agentgateway предоставляет совместимую с Prometheus конечную точку метрик на порту 15020. Метрики автоматически собираются для каждого запроса, проходящего через шлюз.

## Просмотр метрик {#view-metrics}

По умолчанию конечная точка метрик доступна на порту `15020`.

```sh
curl http://localhost:15020/metrics
```

Метрики используют префикс `agentgateway_` и формат [OpenMetrics](https://openmetrics.io/). Обзор доступных метрик см. в [справочнике метрик]({{< link-hextra path="/documentation/observability/metrics/reference/" >}}).


Инструкции по настройке сбора метрик agentgateway с помощью Prometheus см. в разделе [Prometheus]({{< link-hextra path="/documentation/observability/metrics/prometheus/" >}}).

## Формат метрик {#metrics-format}

{{< reuse "agw-docs/snippets/metrics-format.md" >}}

## Добавление пользовательских меток метрик {#add-custom-metric-labels}

Вы можете дополнить все метрики пользовательскими метками, вычисляемыми с помощью выражений [CEL]({{< link-hextra path="/reference/cel/" >}}). Метки добавляются к каждой метрике, содержащей метки идентификатора маршрута.

Следующий пример добавляет две метки ко всем метрикам:
- `env: '"production"'`: Добавляет статическую метку. Внешние одинарные кавычки относятся к YAML, внутренние двойные — к строковому литералу CEL. В результате к каждой метрике добавляется `env="production"`.
- `user_id: 'request.headers["x-user-id"]'`: Добавляет динамическую метку. Выражение CEL читает заголовок `x-user-id` входящего запроса, поэтому `user_id` в метрике указывает отправителя запроса.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  metrics:
    fields:
      add: 
        env: '"production"'
        user_id: 'request.headers["x-user-id"]'
```


## Исключение метрик {#remove-metrics}

Чтобы уменьшить число уникальных рядов или объём хранения, исключите отдельные метрики по имени:

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  metrics:
    remove:
      - agentgateway_upstream_call_duration_seconds
```

Имена метрик можно указывать с суффиксами `_total` и `unit` или без них. Agentgateway автоматически сопоставляет все варианты.