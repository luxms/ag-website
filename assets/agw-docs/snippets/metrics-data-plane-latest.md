### XDS
| Метрика | Тип | Единица измерения | Описание |
| --- | --- | --- | --- |
| `agentgateway_xds_connection_terminations_total` | Counter | — | Число завершённых подключений к серверу xDS (нестабильная метрика). |
| `agentgateway_xds_message_bytes_total` | Counter | байты | Число полученных байтов (нестабильная метрика). |
| `agentgateway_xds_message_total` | Counter | — | Число полученных сообщений (нестабильная метрика). |
### HTTP
| Метрика | Тип | Единица измерения | Описание |
| --- | --- | --- | --- |
| `agentgateway_request_duration_seconds` | Histogram | секунды | Длительность HTTP-запросов в секундах. |
| `agentgateway_request_processing_seconds` | Histogram | секунды | Время от получения HTTP-запроса до отправки основного исходящего вызова в секундах. |
| `agentgateway_requests_active` | Gauge | — | Число HTTP-запросов к бэкенду, для которых шлюз ожидает полный ответ. |
| `agentgateway_requests_shed_total` | Counter | — | Число входящих запросов, отклонённых из-за лимита одновременно выполняемых запросов. |
| `agentgateway_requests_total` | Counter | — | Общее число отправленных HTTP-запросов. |
| `agentgateway_response_bytes_total` | Counter | байты | Объём полученных HTTP-ответов в байтах. |
| `agentgateway_response_processing_seconds` | Histogram | секунды | Время от получения основного ответа от бэкенда до отправки ответа HTTP в секундах. |
| `agentgateway_retries_total` | Counter | — | Общее число повторных попыток отправки запроса. |
### TCP
| Метрика | Тип | Единица измерения | Описание |
| --- | --- | --- | --- |
| `agentgateway_downstream_connections_shed_total` | Counter | — | Число входящих подключений, закрытых из-за лимита активных подключений. |
| `agentgateway_downstream_connections_total` | Counter | — | Общее число установленных входящих подключений. |
| `agentgateway_downstream_received_bytes_total` | Counter | байты | Число байтов TCP, полученных по входящим соединениям, в разрезе меток подключения. |
| `agentgateway_downstream_sent_bytes_total` | Counter | байты | Число байтов TCP, отправленных по входящим соединениям, в разрезе меток подключения. |
| `agentgateway_tls_handshake_duration_seconds` | Histogram | секунды | Время установления входящего соединения TLS/HTTPS в секундах. |
| `agentgateway_upstream_connect_duration_seconds` | Histogram | секунды | Время установления соединения с бэкендом в секундах. |
### MCP
| Метрика | Тип | Единица измерения | Описание |
| --- | --- | --- | --- |
| `agentgateway_mcp_requests_total` | Counter | — | Общее число запросов MCP. |
### LLM
| Метрика | Тип | Единица измерения | Описание |
| --- | --- | --- | --- |
| `agentgateway_cost_catalog_lookups_total` | Counter | — | Число поисков в каталоге стоимости моделей в разрезе результатов поиска. |
| `agentgateway_gen_ai_client_cost_usd_total` | Counter | USD | Накопленная стоимость запросов к генеративному ИИ в долларах США. |
| `agentgateway_gen_ai_client_token_usage` | Histogram | — | Число токенов, использованных в запросе. |
| `agentgateway_gen_ai_server_inter_chunk_latency` | Histogram | — | Время между последовательными фрагментами вывода для одного запроса. |
| `agentgateway_gen_ai_server_request_duration` | Histogram | — | Длительность запроса к генеративному ИИ в секундах. При ошибке устанавливается метка `error_type="_OTHER"`. У успешных операций эта метка отсутствует. |
| `agentgateway_gen_ai_server_time_per_output_token` | Histogram | — | Время генерации каждого выходного токена запроса. |
| `agentgateway_gen_ai_server_time_to_first_token` | Histogram | — | Время генерации первого токена запроса. |
| `agentgateway_guardrail_checks_total` | Counter | — | Общее число защитных проверок. |
### Прочие {#misc}
| Метрика | Тип | Единица измерения | Описание |
| --- | --- | --- | --- |
| `agentgateway_atenet_router_route_duration_seconds` | Histogram | секунды | Время от получения запроса Substrate до определения конечной точки его обработчика. |
| `agentgateway_build_info` | Info | — | Сведения о сборке agentgateway. |
| `agentgateway_config_synchronized` | Gauge | — | Показывает, завершилась ли последняя загрузка или перезагрузка конфигурации успешно и соответствует ли она файлу на диске. |
| `agentgateway_substrate_request_parking_active` | Gauge | — | Число запросов, ожидающих возможности маршрутизации к актору Substrate. |
| `agentgateway_upstream_call_duration_seconds` | Histogram | секунды | Длительность исходящих вызовов agentgateway в секундах. |
| `agentgateway_upstream_connections_active` | Gauge | — | Число открытых подключений к бэкендам. |
