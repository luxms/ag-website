## Основные атрибуты HTTP {#core-http-attributes}

{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" %}}
| Атрибут | Описание |
|-----------|-------------|
| `gateway` | Имя шлюза |
| `listener` | Имя слушателя |
| `route` | Имя маршрута |
| `endpoint` | Адрес конечной точки бэкенда |
| `protocol` | Протокол бэкенда (например, `llm`, `mcp`, `http`) |
| `http.method` | Метод HTTP-запроса |
| `http.host` | Хост запроса |
| `http.path` | Путь запроса со строкой запроса |
| `http.status` | Код состояния ответа |
| `http.version` | Версия HTTP, например `HTTP/1.1` |
| `src.addr` | Исходные адрес и порт клиента |
| `url.scheme` | Схема запроса, например `http` или `https` |
| `network.protocol.version` | Версия протокола HTTP, например `1.1` или `2` |
| `trace.id` | Идентификатор трассировки исходящего спана |
| `span.id` | Идентификатор исходящего спана |
| `duration` | Длительность запроса |
{{% /version %}}
{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" %}}
Спан запроса использует [имена семантических соглашений OpenTelemetry](https://opentelemetry.io/docs/specs/semconv/http/http-spans/) для атрибутов HTTP. Журналы доступа stdout сохраняют прежние имена `http.method`, `http.host`, `http.path`, `http.version`, `http.status` и `src.addr`. То же относится к дочерним спанам исходящих вызовов, например [спанам вызовов политик](#policy-child-spans). Для удаления атрибута спана запроса используйте имя из этой таблицы, например `client.address`.

| Атрибут | Описание |
|-----------|-------------|
| `gateway` | Имя шлюза |
| `listener` | Имя слушателя |
| `route` | Имя маршрута |
| `endpoint` | Адрес конечной точки бэкенда |
| `protocol` | Протокол бэкенда (например, `llm`, `mcp`, `http`) |
| `http.request.method` | Метод HTTP-запроса |
| `server.address` | Хост запроса |
| `server.port` | Порт запроса. Задаётся только при наличии порта в authority запроса. |
| `url.scheme` | Схема запроса, например `http` или `https` |
| `url.path` | Путь запроса без строки запроса |
| `url.query` | Строка запроса. Задаётся только при её наличии. |
| `http.response.status_code` | Код состояния ответа |
| `network.protocol.version` | Версия протокола HTTP, например `1.1` или `2` |
| `client.address` | IP-адрес клиента |
| `trace.id` | Идентификатор трассировки исходящего спана |
| `span.id` | Идентификатор исходящего спана |
| `duration` | Длительность запроса |
{{% /version %}}

## Условные атрибуты {#conditional-attributes}

Эти атрибуты появляются только при использовании соответствующей функции или типа трафика.

| Атрибут | Когда присутствует | Описание |
|-----------|-------------|-------------|
| `grpc.status` | Трафик gRPC | Код состояния gRPC из ответа |
| `tls.sni` | Соединения TLS без HTTP-заголовка `Host` | Значение TLS SNI соединения |
| `src.identity` | Трафик mTLS | Удостоверение клиентского сертификата |
| `jwt.sub` | Аутентификация JWT | Утверждение `sub` токена JWT |
| `route_rule` | У маршрута есть именованное правило | Имя правила выбранного маршрута |
| `error` | Ошибки прокси | Сообщение об ошибке прокси |
| `reason` | Ответы прокси без обращения к серверу | Причина ответа (например, ограничение частоты или отказ авторизации) |
| `retry.attempt` | Была повторная попытка | Номер повторной попытки |

## Атрибуты генеративного ИИ (LLM) {#generative-ai-attributes-llm}

Эти атрибуты соответствуют [семантическим соглашениям OTel для спанов генеративного ИИ](https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-spans/).

| Атрибут | Описание |
|-----------|-------------|
| `gen_ai.operation.name` | Тип операции, например `chat` или `embeddings` |
| `gen_ai.provider.name` | Провайдер LLM (например, `openai`) |
| `gen_ai.request.model` | Запрошенная модель |
| `gen_ai.response.model` | Модель, сформировавшая ответ |{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}
| `gen_ai.response.id` | Идентификатор ответа провайдера |
| `gen_ai.response.finish_reasons` | Причины завершения, указанные провайдером, по одной на каждый вариант ответа |{{< /version >}}
| `gen_ai.usage.input_tokens` | Число входных токенов |
| `gen_ai.usage.output_tokens` | Число выходных токенов |{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
| `gen_ai.usage.audio_seconds` | Длительность аудио в секундах для запросов транскрипции и перевода |{{< /version >}}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Запросы LLM, обслуживаемые маршрутизацией моделей, также содержат `agw.ai.original_model`. Маршрутизация моделей обслуживает {{< conditional-text include-if="kubernetes" >}}ресурсы `{{< reuse "agw-docs/snippets/agentgatewaymodel.md" >}}`{{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}конфигурацию `llm.models`, включая виртуальные модели{{< /conditional-text >}}. Атрибут сохраняет имя модели от клиента, а `gen_ai.request.model` — модель, переданную провайдеру после маршрутизации. Вместе они показывают, какая цель обслужила запрос виртуальной модели. Журналы доступа содержат тот же атрибут, включая запросы с ошибкой маршрутизации, например к несуществующей модели.
{{% /version %}}

{{% version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" %}}
### Имена операций {#operation-names}

Атрибут `gen_ai.operation.name` определяется типом маршрута, а для `detect` — путём запроса. Журналы доступа, метка метрик `gen_ai_operation_name` и база журналов запросов используют одинаковые значения.

| Значение | Тип маршрута | Путь запроса для маршрута `detect` |
|-------|------------|----------------------------------|
| `chat` | OpenAI Chat Completions, OpenAI Responses и Anthropic Messages | `/v1/chat/completions`, `/v1/responses` или `/v1/messages` |
| `generate_content` | Gemini `generateContent` и `streamGenerateContent` | Путь Gemini или Vertex AI `:generateContent` либо `:streamGenerateContent` |
| `embeddings` | OpenAI Embeddings | `/v1/embeddings` |
| `rerank` | Rerank | `/v1/rerank` или `/v2/rerank` |
| `realtime` | OpenAI Realtime | Нет |
| `decisions` | Decisions и SystemOne | `/v1/decisions` или `/v1/systemone` |
| `count_tokens` | Подсчёт токенов Anthropic и Gemini | `/v1/messages/count_tokens` или путь Gemini либо Vertex AI `:countTokens` |
| `image_generation` | Нет | `/v1/images/generations`, `/v1/images/edits` или `/v1/images/variations` |
| `ocr` | Нет | `/v1/ocr` |
| `transcription` | Нет | `/v1/audio/transcriptions` или `/v1/audio/translations` |
| `speech` | Нет | `/v1/audio/speech` |
| `compaction` | Нет | `/v1/responses/compact` |
| `unknown` | Нет | Любой другой путь |

Маршруты сквозной передачи не добавляют `gen_ai.operation.name`.
{{% /version %}}

## Атрибуты MCP {#mcp-attributes}

| Атрибут | Описание |
|-----------|-------------|
| `mcp.method.name` | Метод MCP (например, `tools/call`) |
| `mcp.target` | Имя MCP-сервера |
| `mcp.session.id` | Идентификатор сеанса MCP |
| `mcp.resource.type` | Тип запрашиваемого ресурса |
| `mcp.resource.uri` | URI запрашиваемого ресурса |
| `gen_ai.tool.name` | Имя вызванного инструмента (только для вызовов инструментов) |
| `mcp.error.code` | Код ошибки при неудаче запроса |
| `mcp.error.message` | Сообщение об ошибке при неудаче запроса |

## Дочерние спаны вызовов политик {#policy-child-spans}

При исходящих вызовах сервисов политик, например внешней авторизации (ext_authz), ограничения частоты, защитных правил или обмена токенами OAuth, каждый вызов становится дочерним спаном внутри родительского спана запроса.

Каждый дочерний спан политики содержит следующие атрибуты:

| Атрибут | Описание |
|-----------|-------------|
| `agentgateway.outbound.kind` | Всегда `Policy` для спанов вызовов политик. |
| `agentgateway.outbound.subtype` | Тип политики: `ext_authz`, `ext_proc`, `guardrail`, `rate_limit` или `oidc`. |
| `http.method` | HTTP-метод исходящего вызова. Для gRPC-вызовов политик всегда `POST`. |
| `http.host` | Имя хоста сервиса политик. |
| `http.path` | Путь метода gRPC для вызова политики. |
| `http.status` | Код состояния HTTP-ответа. Задаётся при успехе. |
| `error.type` | Строка типа ошибки. Задаётся при сбое вместе со статусом ошибки спана. |

> [!NOTE]
> Настройки `filter`, `attributes` и `remove` действуют на дочерние спаны политик иначе, чем на родительский спан запроса:
> - **`filter`**: Действует на всю трассировку. При исключении родительского спана исключаются все дочерние спаны политик. Выборочная фильтрация отдельных спанов политик недоступна.
> - **`attributes`**: Добавляются только к родительскому спану запроса. Дочерние спаны политик имеют фиксированный набор атрибутов, на который настройка `attributes` не влияет.
> - **`remove`**: Удаляет атрибуты только из родительского спана запроса. Фиксированные атрибуты дочерних спанов политик удалить нельзя.
