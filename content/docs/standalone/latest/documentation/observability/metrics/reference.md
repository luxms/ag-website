---
title: Справочник метрик
weight: 50
description: "Изучите метрики, доступные в agentgateway."
aliases:
  - ../../../reference/observability/metrics/
---

> [!NOTE]
> Счётчики и гистограммы появляются в выводе только после первого запроса соответствующего типа. Например, `agentgateway_mcp_requests_total` отсутствует до получения трафика MCP. Это стандартное поведение Prometheus: счётчики и гистограммы не инициализируются заранее.

## Метрики плоскости передачи данных {#data-plane-metrics}

Метрики XDS отражают взаимодействие с управляющим сервером XDS. Agentgateway регистрирует их только в режиме Kubernetes с плоскостью управления, поэтому на конечной точке метрик автономного процесса они отсутствуют.

Метрики LLM следуют [семантическим соглашениям OpenTelemetry для генеративного ИИ](https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-metrics/).

{{< reuse "agw-docs/snippets/metrics-data-plane-latest.md" >}}

### Результаты запросов MCP {#mcp-request-outcomes}

{{< reuse "agw-docs/pages/observability/metrics/dataplane-mcp-outcome.md" >}}

## Метрики среды выполнения и процесса {#runtime-and-process-metrics}

{{< reuse "agw-docs/pages/observability/metrics/dataplane-runtime.md" >}}
