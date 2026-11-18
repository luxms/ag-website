---
title: Gemini
weight: 33
description: Отправляйте запросы через agentgateway в нативном формате передачи Gemini, включая потоковую передачу и подсчёт токенов.
---

Нативный Gemini API (`models/{model}:generateContent`) — формат передачи данных, используемый SDK Gemini и Vertex AI.

## Об API {#about}

[Gemini API](https://aistudio.google.com/api-reference/generate-content) адресует модель через путь запроса `models/{model}:generateContent`, а не через его тело. Клиент на основе SDK Gemini или Vertex AI отправляет этот формат напрямую, поэтому для его подключения к agentgateway не нужен слой совместимости с OpenAI.

Этот формат используют два типа маршрутов:

| Тип маршрута | Конечные точки |
|------------|-----------|
| `generateContent` | `models/{model}:generateContent` и `models/{model}:streamGenerateContent` |
| `geminiCountTokens` | `models/{model}:countTokens` |

Поскольку имя модели берётся из пути, любая модель Gemini работает без отдельной записи в конфигурации. Форма `tunedModels/{model}` также сохраняется.

Нативные запросы Gemini направляются только бэкендам семейства Gemini:

- Gemini API
- Vertex AI с моделью Gemini
- Собственный провайдер, заявляющий поддержку формата `generateContent`

Нативный запрос Gemini, направленный другому провайдеру, отклоняется с ошибкой неподдерживаемого преобразования.

> [!NOTE]
> Проверки промптов применяются к `generateContent` и `streamGenerateContent`. Они пропускаются для `geminiCountTokens`, который считает токены и не обращается к модели. Настройки рассуждений в `generationConfig.thinkingConfig`, возвращаемые части рассуждений и `thoughtsTokenCount` передаются без изменений.

## Настройка типа маршрута {#route-type-configuration}

В упрощённой конфигурации `llm` agentgateway сопоставляет три суффикса путей Gemini с типами маршрутов, поэтому явно настраивать маршруты не требуется.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: gemini
    params:
      apiKey: "$GEMINI_API_KEY"
```

В формате `gateways` и `routes` задайте типы маршрутов в отображении `policies.ai.routes`. В этом формате оно обязательно: трафик без совпадения обрабатывается как Chat Completions, и разбор запроса Gemini завершается ошибкой.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 4000
routes:
- backends:
  - ai:
      name: gemini
      provider:
        gemini: {}
  policies:
    ai:
      routes:
        ":generateContent": "generateContent"
        ":streamGenerateContent": "generateContent"
        ":countTokens": "geminiCountTokens"
    backendAuth:
      key: "$GEMINI_API_KEY"
```

Ключи сопоставляются с суффиксами путей, поэтому начальное двоеточие соответствует суффиксу метода Gemini независимо от префикса версии, отправленного клиентом.

> [!NOTE]
> Подробнее о маршрутизации моделей и режимах конфигурации см. [Маршрутизация моделей и псевдонимы]({{< link-hextra path="/documentation/llm/about/" >}}).

## Использование API {#using-the-api}

Отправьте запрос к `models/{model}` с суффиксом метода Gemini. Agentgateway передаёт тело без изменений и возвращает клиенту ответ в формате Gemini.

{{< tabs >}}
{{% tab name="Curl" %}}

```shell
curl -X POST 'http://localhost:4000/v1beta/models/gemini-2.5-flash:generateContent' \
  -H 'Content-Type: application/json' \
  -d '{
    "contents": [
      {
        "role": "user",
        "parts": [{"text": "Say hello"}]
      }
    ]
  }'
```

{{% /tab %}}
{{% tab name="Другие" %}}

[Другие интеграции с клиентами LLM]({{< link-hextra path="/integrations/llm/clients/" >}}).

{{% /tab %}}
{{< /tabs >}}

Чтобы оценить размер запроса до отправки, используйте суффикс `:countTokens` с тем же телом.

```shell
curl -X POST 'http://localhost:4000/v1beta/models/gemini-2.5-flash:countTokens' \
  -H 'Content-Type: application/json' \
  -d '{
    "contents": [
      {
        "role": "user",
        "parts": [{"text": "How many tokens are in this request?"}]
      }
    ]
  }'
```

## Потоковая передача {#streaming}

Потоковая передача использует суффикс `:streamGenerateContent` и требует параметр запроса `alt=sse`.

```shell
curl -N 'http://localhost:4000/v1beta/models/gemini-2.5-flash:streamGenerateContent?alt=sse' \
  -H 'Content-Type: application/json' \
  -d '{
    "contents": [
      {
        "role": "user",
        "parts": [{"text": "Count to five"}]
      }
    ]
  }'
```

Без `alt=sse` Gemini API передаёт поток в виде массива JSON вместо событий сервера. Agentgateway не может разбирать такой ответ по частям. Чтобы избежать ошибки в процессе получения ответа, agentgateway отклоняет запрос до обращения к провайдеру.

```json
{
  "error": {
    "code": 400,
    "message": "streamGenerateContent requires alt=sse; the JSON-array streaming variant is not supported",
    "status": "INVALID_ARGUMENT"
  }
}
```

Настройки провайдеров Gemini описаны в руководствах [Gemini]({{< link-hextra path="/integrations/llm/providers/gemini/" >}}) и [Vertex AI]({{< link-hextra path="/integrations/llm/providers/vertex/" >}}).
