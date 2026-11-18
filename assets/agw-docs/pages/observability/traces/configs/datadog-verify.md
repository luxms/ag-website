## Проверка трассировок LLM в Datadog {#verify-llm-traces-in-datadog}

Оба варианта экспортируют трассировки LLM, поэтому проверяйте их одинаково.

Откройте **AI Observability > Applications** и выберите `agentgateway`. Сводка показывает вызовы LLM, использование токенов, длительность, ошибки и трассировки за выбранный интервал времени.



{{< reuse-image src="img/datadog/agent-observability-overview.jpg" alt="Обзор Datadog Agent Observability для приложения agentgateway с долей ошибок, длительностью, использованием токенов, вызовами LLM и общим числом трассировок." >}}

Откройте **AI Observability > Traces** и найдите `ml_app:agentgateway`. Изучите спан, чтобы проверить модель, количество токенов, ошибки, временные характеристики и родительско-дочерние связи трассировки. Подождите несколько минут для обработки. Сам по себе успешный ответ OTLP или трассировка в APM не подтверждает приём в Agent Observability.




{{< reuse-image src="img/datadog/agent-observability-span.jpg" alt="Спан Datadog Agent Observability для agentgateway с синтетической моделью и тегами стоимости и времени agentgateway." >}}
