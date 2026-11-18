---
title: Наблюдаемость
weight: 67
description: "Наблюдайте за agentgateway с помощью метрик, распределённых трассировок и журналов доступа."
prev: /docs/integrations
next: /docs/operations
disableCards: true
aliases:
  - ../integrations/observability/
  - ../reference/observability/
---

Agentgateway предоставляет три вида данных наблюдаемости: **метрики**, **распределённые трассировки** и **журналы доступа**. Используйте их отдельно или совместно с такими инструментами, как Prometheus и Grafana, чтобы отслеживать состояние трафика, производительность LLM и использование инструментов MCP.

{{< cards >}}
  {{< card path="/documentation/observability/metrics/" title="Метрики" subtitle="Совместимая с Prometheus конечная точка метрик запросов, LLM, MCP и соединений" >}}
  {{< card path="/documentation/observability/traces/" title="Трассировки" subtitle="Распределённая трассировка OTLP с семантическими соглашениями OpenTelemetry для трафика LLM и MCP" >}}
  {{< card path="/documentation/observability/access-logs/" title="Журналы доступа" subtitle="Структурированные журналы запросов с фильтрацией CEL, дополнительными полями и экспортом OTLP" >}}
{{< /cards >}}

## Наблюдаемость по типам трафика {#observability-by-traffic-type}

Для разных типов трафика доступны дополнительные поля в соответствующих видах данных наблюдаемости.

- **Трафик LLM**: число токенов, имена моделей, провайдер, стоимость, время до первого токена и время на выходной токен доступны во всех трёх видах данных. См. [Наблюдение за трафиком LLM]({{< link-hextra path="/documentation/llm/observability/" >}}).
- **Трафик MCP**: идентификатор сеанса, метод, сервер и ресурс доступны в трассировках и метриках. См. [Наблюдение за трафиком MCP]({{< link-hextra path="/documentation/mcp/mcp-observability/" >}}).

## Внешние платформы наблюдаемости LLM {#external-llm-observability-platforms}

Специализированные платформы наблюдаемости LLM с журналированием промптов, отслеживанием стоимости и оценкой, например Langfuse, Langsmith и Phoenix, описаны в разделе [Интеграции наблюдаемости LLM]({{< link-hextra path="/integrations/llm/observability/" >}}).
