---
title: Наблюдение за трафиком
weight: 80
description: Собирайте метрики, журналы и трассировки LLM, включая тела запросов и ответов и использование токенов, через OpenTelemetry.
---

Записывайте промпты, учитывайте стоимость и получайте полный след аудита: просматривайте метрики, журналы и трассировки LLM, включая запросы, ответы и использование токенов, через OpenTelemetry.

## Перед началом работы {#before-you-begin}

Выполните руководство по LLM, например [Управление виртуальными ключами]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}). В нём вы отправляете запрос LLM и получаете ответ. Этот пример запроса и ответа можно использовать для проверки метрик, журналов и трассировок.

## Просмотр метрик LLM {#view-llm-metrics}

Конечная точка метрик agentgateway предоставляет метрики LLM, например число токенов, использованных в запросе или ответе.

1. Откройте [конечную точку метрик](http://localhost:15020/metrics) agentgateway.
2. Найдите метрику `agentgateway_gen_ai_client_token_usage`. Это [гистограмма](https://prometheus.io/docs/concepts/metric_types/#histogram), содержащая сведения о запросе и ответе LLM:
   * `gen_ai_token_type`: Относится ли метрика к запросу (`input`) или ответу (`output`).
   * `gen_ai_operation_name`: Имя выполненной операции.
   * `gen_ai_system`: Провайдер LLM запроса или ответа.
   * `gen_ai_request_model`: Модель запроса.
   * `gen_ai_response_model`: Модель ответа.


Подробнее см. [Семантические соглашения метрик генеративного ИИ](https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-metrics/) в документации OpenTelemetry.

## Поля использования токенов {#token-usage-fields}

Провайдеры LLM по-разному учитывают токены чтения и записи кэша промптов в числе входных токенов ответа. Agentgateway нормализует счётчики, чтобы смысл полей не зависел от провайдера.

| Поле | Что сообщает |
|-------|-----------------|
| `llm.inputTokens` | Общее число входных токенов, включая чтение и создание кэша. |
| `llm.totalTokens` | Нормализованное число входных токенов плюс выходные. |
| `llm.providerInputTokens` | Входной счётчик ровно в том виде, как его передал провайдер. |
| `llm.providerTotalTokens` | Общий счётчик ровно в том виде, как его передал провайдер. |
| `llm.cachedInputTokens` | Входные токены, прочитанные провайдером из кэша. |
| `llm.cacheCreationInputTokens` | Входные токены, записанные провайдером в кэш. |

Поле журнала и спана `gen_ai.usage.input_tokens` и ряд `input` метрики `agentgateway_gen_ai_client_token_usage` сообщают нормализованный счётчик.

Anthropic и Amazon Bedrock исключают кэшированные токены из передаваемого числа входных токенов. Это относится и к моделям Claude в Google Vertex AI, GitHub Copilot и Azure AI Foundry. OpenAI, Azure OpenAI и Google Gemini включают кэшированные токены. Для провайдеров, которые исключают их, `llm.inputTokens` больше `llm.providerInputTokens`, когда работает кэширование промптов. Чтобы получить точное число токенов, учтённых провайдером при выставлении счёта, используйте `llm.providerInputTokens` или `llm.providerTotalTokens`.

> [!WARNING]
> Не добавляйте `llm.cachedInputTokens` или `llm.cacheCreationInputTokens` к `llm.inputTokens`. Кэшированные токены уже входят в нормализованный счётчик, и сложение учитывает их дважды.

## Просмотр фактической стоимости {#view-realized-costs}

При настройке [каталога цен моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}) agentgateway рассчитывает фактическую стоимость каждого запроса LLM в долларах США и предоставляет её через средства наблюдаемости:

* **Журналы**: каждая строка запроса LLM содержит `agw.ai.usage.cost.total`. Добавьте разбивку стоимости или применённые ставки через поля CEL `llm.cost` и `llm.costRates`.
* **Метрики**: счётчик `agentgateway_cost_catalog_lookups_total` отслеживает обращения по `status` (`Exact`, `Unpriced`, `Missing` или `NoCatalog`), провайдеру и модели. Это позволяет проверить, что каталог определяет цены вашего трафика.
* **Трассировки**: атрибуты стоимости добавляются к спану запроса.

Настройку каталога и полный список полей стоимости см. в разделе [Стоимость моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}).

Для сводки трафика LLM из базы журнала запросов в терминале [настройте базу]({{< link-hextra path="/documentation/observability/access-logs/database/" >}}) и [установите agctl]({{< link-hextra path="/documentation/operations/agctl/" >}}). Затем выполните следующую команду.

```sh
agctl standalone analytics --by provider,model --since 24h
```

Разбивку по пользователям и группам, временные интервалы и экспорт см. в разделе [Аналитика CLI]({{< link-hextra path="/documentation/llm/cost-controls/dashboard/#cli" >}}).

## Просмотр трассировок {#view-traces}

1. {{< reuse "agw-docs/snippets/jaeger.md" >}}

2. Настройте прокси agentgateway для формирования трассировок и отправки встроенному агенту-сборщику OpenTelemetry.
   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     tracing:
       host: localhost:4317
       protocol: grpc
       randomSampling: true
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   EOF
   ```

3. Запустите прокси agentgateway.
   ```sh
   agentgateway -f config.yaml
   ```

4. Отправьте запрос провайдеру OpenAI. В упрощённом режиме конфигурации LLM слушатель по умолчанию использует порт `4000` (`3000` зарезервирован для MCP), а запросы — совместимый с OpenAI путь `/v1/chat/completions`.
   ```sh
   curl http://localhost:4000/v1/chat/completions \
   --header 'Content-Type: application/json' \
   --data '{
     "model": "gpt-4o",
     "messages": [
       {
         "role": "user",
         "content": "Tell me a short story"
       }
     ]
   }'
   ```

5. Откройте [веб-интерфейс Jaeger](http://localhost:16686/search) и убедитесь, что трассировки запроса LLM видны.


## Просмотр журналов {#view-logs}

Agentgateway записывает каждый запрос в вывод процесса. При настроенной базе журнала запросов каждый запрос LLM также сохраняется в базе, откуда его можно получить через agctl.

### Журналы процесса {#process-logs}

Agentgateway автоматически пишет журнал в stdout. При локальном запуске запись каждого запроса к agentgateway видна в выводе CLI.

Пример успешного запроса к LLM OpenAI:
```
2025-12-12T21:56:02.809082Z	info	request gateway=agentgateway listener=http route=openai endpoint=api.openai.com:443
src.addr=127.0.0.1:60862 http.method=POST http.host=localhost http.path=/openai http.version=HTTP/1.1
http.status=200 protocol=llm gen_ai.operation.name=chat gen_ai.provider.name=openai
gen_ai.request.model=gpt-4o gen_ai.response.model=gpt-4o-2024-08-06
gen_ai.usage.input_tokens=68 gen_ai.usage.output_tokens=298 duration=2488ms
```

Пример запроса, отклонённого ограничением частоты:
```
2025-12-12T21:40:18.687849Z	info	request gateway=agentgateway listener=http route=openai endpoint=api.openai.com:443
src.addr=127.0.0.1:51794 http.method=POST http.host=localhost http.path=/openai http.version=HTTP/1.1
http.status=429 protocol=llm gen_ai.operation.name=chat gen_ai.provider.name=openai
gen_ai.request.model=gpt-4o error=rate limit exceeded duration=206ms
```

### Журналы запросов {#request-logs}

Для поиска запросов LLM в базе и наблюдения за новыми используйте `agctl standalone logs`. Команды требуют [записи журналов в базу]({{< link-hextra path="/documentation/observability/access-logs/database/" >}}) и не меняют уровень журналирования процесса.

```sh
agctl standalone logs --since 1h --provider openai
agctl standalone logs -f --model gpt-4o
```

Пример вывода первой команды:

```text
TIME                 STATUS  DURATION  PROVIDER  MODEL        TOKENS(IN/OUT)  COST       ID
2026-10-20 15:58:05  200     2ms       openai    gpt-4o-mini  1/250           $0.000150  01a15ae4-7924-7147-89b4-8dde2ae7404b
2026-10-20 15:58:05  200     0ms       openai    gpt-4o       1/300           $0.003002  01a15ae4-7939-72dd-b477-2f5648b31f3a
```

Другие фильтры и просмотр подробностей запроса см. в разделе [Просмотр журналов запросов LLM через agctl]({{< link-hextra path="/documentation/observability/access-logs/view/#cli" >}}).

## Дополнительная информация {#learn-more}

- [Обзор наблюдаемости]({{< link-hextra path="/documentation/observability/" >}}) — метрики, трассировки и журналы доступа.
- [Интеграции наблюдаемости LLM]({{< link-hextra path="/integrations/llm/observability/" >}}) — внешние платформы наблюдаемости.
