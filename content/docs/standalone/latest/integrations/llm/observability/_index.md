---
title: Наблюдаемость
weight: 40
description: Отправляйте телеметрию LLM в Axiom, Braintrust, Datadog, Langfuse, LangSmith и другие платформы наблюдаемости.
---

Agentgateway может отправлять телеметрию LLM в специализированные платформы наблюдаемости для журналирования промптов, отслеживания стоимости, ведения аудита и мониторинга производительности.

## Как это работает {#how-it-works}

Agentgateway экспортирует телеметрию LLM через OpenTelemetry, откуда её можно переслать в платформы наблюдаемости для LLM. Эти платформы предоставляют следующие возможности.

- **Журналирование промптов и ответов** — полная запись запросов и ответов
- **Отслеживание использования токенов** — контроль стоимости по моделям и пользователям
- **Анализ задержек** — отслеживание времени ответа и поиск узких мест
- **Оценка** — выставление оценок и анализ результатов LLM
- **Управление промптами** — ведение версий и управление промптами

## Конфигурация {#configuration}

Включите трассировку OpenTelemetry с атрибутами, специфичными для LLM.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: localhost:4317
    protocol: grpc
    randomSampling: true

gateways:
  default:
    port: 3000
routes:
- backends:
  - ai:
      name: openai
      provider:
        openAI:
          model: gpt-4o-mini
  policies:
    backendAuth:
      key: "$OPENAI_API_KEY"
```

Agentgateway автоматически включает следующие атрибуты трассировки LLM:

| Атрибут | Описание |
|-----------|-------------|
| `gen_ai.operation.name` | Тип операции, например `chat` или `embeddings`. Все значения см. в разделе [Имена операций]({{< link-hextra path="/documentation/observability/traces/attribute-reference/#operation-names" >}}) |
| `gen_ai.request.model` | Имя запрошенной модели |
| `gen_ai.response.model` | Фактически использованная модель |
| `gen_ai.usage.input_tokens` | Количество входных токенов, включая токены, прочитанные из кэша промптов или записанные в него. См. [Поля использования токенов]({{< link-hextra path="/documentation/llm/observability/#token-usage-fields" >}}). |
| `gen_ai.usage.output_tokens` | Количество выходных токенов |
| `gen_ai.provider.name` | Провайдер LLM (openai, anthropic и т. д.) |

Полный набор метрик, трассировок и панель мониторинга описаны в
[руководстве по наблюдаемости с Datadog]({{< link-hextra path="/integrations/llm/observability/datadog/" >}}).
