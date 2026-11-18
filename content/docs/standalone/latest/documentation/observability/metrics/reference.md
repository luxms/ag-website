---
title: Справочник метрик
weight: 50
description: "Изучите метрики, доступные в agentgateway."
aliases:
  - ../../../reference/observability/metrics/
---

> [!NOTE]
> Счётчики и гистограммы появляются в выводе только после первого запроса соответствующего типа. Например, `agentgateway_mcp_requests_total` отсутствует до получения трафика MCP. Это стандартное поведение Prometheus: счётчики и гистограммы не инициализируются заранее.

## XDS

Эти метрики отслеживают взаимодействие с сервером управления XDS. Они регистрируются только при работе agentgateway с плоскостью управления в режиме Kubernetes и отсутствуют на конечной точке метрик автономного процесса.

| Метрика | Тип | Единица | Описание |
| --- | --- | --- | --- |
| `agentgateway_xds_connection_terminations_total` | Counter | — | Общее число завершённых соединений с сервером xds (нестабильная метрика). |
| `agentgateway_xds_message_bytes_total` | Counter | bytes | Общее число полученных байтов (нестабильная метрика). |
| `agentgateway_xds_message_total` | Counter | — | Общее число полученных сообщений (нестабильная метрика). |

## HTTP

| Метрика | Тип | Единица | Описание |
| --- | --- | --- | --- |
| `agentgateway_request_duration_seconds` | Histogram | seconds | Длительность HTTP-запросов в секундах. |
| `agentgateway_request_processing_seconds` | Histogram | seconds | Время от получения HTTP-запроса до отправки основного исходящего вызова в секундах. |
| `agentgateway_requests_total` | Counter | — | Общее число отправленных HTTP-запросов. |
| `agentgateway_response_bytes_total` | Counter | bytes | Общее число полученных байтов HTTP-ответов. |
| `agentgateway_response_processing_seconds` | Histogram | seconds | Время от получения ответа на основной исходящий вызов до отправки HTTP-ответа в секундах. |
| `agentgateway_retries_total` | Counter | — | Общее число повторных попыток запросов. |

## TCP

| Метрика | Тип | Единица | Описание |
| --- | --- | --- | --- |
| `agentgateway_downstream_connections_total` | Counter | — | Общее число установленных клиентских соединений. |
| `agentgateway_downstream_received_bytes_total` | Counter | bytes | Общее число полученных байтов TCP по меткам соединений. |
| `agentgateway_downstream_sent_bytes_total` | Counter | bytes | Общее число отправленных байтов TCP по меткам соединений. |
| `agentgateway_tls_handshake_duration_seconds` | Histogram | seconds | Длительность установления входящего соединения TLS/HTTPS в секундах. |
| `agentgateway_upstream_connect_duration_seconds` | Histogram | seconds | Длительность установления соединения с вышестоящим сервисом в секундах. |

## MCP

| Метрика | Тип | Единица | Описание |
| --- | --- | --- | --- |
| `agentgateway_mcp_requests_total` | Counter | — | Общее число запросов MCP. |

## LLM

Эти метрики соответствуют [семантическим соглашениям OpenTelemetry для генеративного ИИ](https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-metrics/).

| Метрика | Тип | Единица | Описание |
| --- | --- | --- | --- |
| `agentgateway_cost_catalog_lookups_total` | Counter | — | Общее число обращений к каталогу стоимости моделей по статусу определения. |
| `agentgateway_gen_ai_client_cost_usd_total` | Counter | usd | Накопленная стоимость запросов генеративного ИИ в USD. |
| `agentgateway_gen_ai_client_token_usage` | Histogram | — | Число токенов, использованных на запрос. |
| `agentgateway_gen_ai_server_request_duration` | Histogram | — | Длительность запроса генеративного ИИ в секундах. Неудачные операции имеют `error_type="_OTHER"`; для успешных метка отсутствует. |
| `agentgateway_gen_ai_server_time_per_output_token` | Histogram | — | Время генерации каждого выходного токена запроса. |
| `agentgateway_gen_ai_server_time_to_first_token` | Histogram | — | Время генерации первого токена запроса. |
| `agentgateway_gen_ai_server_inter_chunk_latency` | Histogram | seconds | Интервал между последовательными выходными фрагментами потока, измеряемый для каждого фрагмента после первого. Показывает распределение пауз внутри ответа в отличие от среднего на запрос в `time_per_output_token`. |
| `agentgateway_guardrail_checks_total` | Counter | — | Общее число проверок защитных правил. |

## Прочие метрики {#misc}

Следующие метрики отражают состояние самого процесса agentgateway и появляются при каждом запуске независимо от трафика.

| Метрика | Тип | Единица | Описание |
| --- | --- | --- | --- |
| `agentgateway_build_info` | Info | — | Сведения о сборке agentgateway. |
| `agentgateway_config_synchronized` | Gauge | — | Успешность последней загрузки или перезагрузки конфигурации и синхронизации с конфигурацией на диске. |
| `agentgateway_upstream_call_duration_seconds` | Histogram | seconds | Длительность исходящих вызовов agentgateway в секундах. |
| `agentgateway_tokio_num_workers` | Gauge | — | Число рабочих потоков асинхронной среды выполнения. |
| `agentgateway_tokio_num_alive_tasks` | Gauge | — | Число активных задач асинхронной среды выполнения. |
| `agentgateway_tokio_global_queue_depth` | Gauge | — | Число задач, запланированных в глобальной очереди асинхронной среды выполнения. |


