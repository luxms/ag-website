---
title: Responses
weight: 20
description: Отправляйте запросы через agentgateway с помощью OpenAI Responses API.
---

OpenAI Responses API (`/v1/responses`) — интерфейс OpenAI для многошаговых взаимодействий с моделью с сохранением состояния.

## Об API {#about}

[OpenAI Responses API](https://developers.openai.com/api/reference/resources/responses) — унифицированный интерфейс с поддержкой генерации текста и мультимодального содержимого, встроенных инструментов и состояния многошагового диалога. Agentgateway проксирует запросы к настроенным провайдерам, учитывает использование токенов, формирует метрики наблюдаемости и применяет политики.

Провайдер с поддержкой формата `responses` также обслуживает клиентов, отправляющих формат [Anthropic Messages]({{< link-hextra path="/documentation/llm/api-types/messages/" >}}). Agentgateway преобразует запрос Messages в Responses, а буферизованный или потоковый ответ — обратно. Порядок и ограничения преобразований описаны в разделе [Преобразование форматов провайдеров]({{< link-hextra path="/documentation/llm/api-types/messages/#provider-format-conversion" >}}).

## Инструменты в пространствах имён {#responses-namespaced-tools}

Запросы Responses могут включать инструменты в пространствах имён. Если выбранный провайдер принимает Chat Completions или Bedrock Converse, преобразование разворачивает каждый элемент пространства имён в имя функции формата `namespace__function`. Буферизованные и потоковые ответы преобразуются обратно в формат Responses. Вызовы функций сохраняют исходные поля `namespace` и `name`.

При выборе инструмента-функции можно использовать короткое имя элемента только тогда, когда оно уникально среди инструментов пространств имён. Если функция с одинаковым именем есть в нескольких пространствах, укажите `namespace__function`. Преобразования Chat Completions и Bedrock не могут обеспечить выбор `allowed_tools` или преобразовать собственные элементы пространств имён. Запросы с этими возможностями завершаются ошибкой до обращения к провайдеру.

При разворачивании описания пространств имён копируются в каждый инструмент-функцию. Если общий размер скопированных описаний превышает 8 МиБ на запрос, запрос завершается ошибкой `RequestTooLarge` до обращения к провайдеру.

## Настройка типа маршрута {#route-type-configuration}

В упрощённой конфигурации `llm` agentgateway автоматически назначает запросам `/v1/responses` тип маршрута `responses`, поэтому явно настраивать маршрут не требуется.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```

Для явной настройки типа маршрута используйте формат `gateways` и `routes` и задайте тип `responses` в отображении `policies.ai.routes`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 4000
routes:
- backends:
  - ai:
      name: openai
      provider:
        openAI: {}
  policies:
    ai:
      routes:
        "/v1/responses": "responses"
    backendAuth:
      key: "$OPENAI_API_KEY"
```

> [!NOTE]
> Подробнее о маршрутизации моделей и режимах конфигурации см. [Маршрутизация моделей и псевдонимы]({{< link-hextra path="/documentation/llm/about/" >}}).

## Учёт использования в преобразованных ответах {#usage-in-converted-replies}

Ответы Responses следуют соглашениям OpenAI об учёте использования, даже если agentgateway преобразует ответ провайдера из другого формата. Если провайдер сообщает токены кэша промптов, они включаются в `usage.input_tokens`. При наличии данных показатели кэша также передаются отдельно в `usage.input_tokens_details.cached_tokens` и `usage.input_tokens_details.cache_write_tokens`.

Если совместимый с OpenAI ответ Gemini сообщает токены рассуждений отдельно от `usage.completion_tokens`, преобразованные ответы Responses включают в `usage.output_tokens` и видимый вывод, и токены рассуждений.

Когда модель Gemini возвращает вызов инструмента, agentgateway помещает подпись рассуждения Gemini в поле `encrypted_content` элемента `reasoning` перед элементом `function_call`. Сохраните этот элемент в поле `input` следующего запроса. Agentgateway отправляет подпись обратно в Gemini вместе с вызовом инструмента. Gemini принимает результат инструмента только при наличии подписи.

## Использование API {#using-the-api}

Работа с Responses API полностью совпадает с прямым обращением к OpenAI: меняется только базовый URL. Это позволяет сохранить существующий код и SDK.

Используйте HTTP POST для запросов Responses через agentgateway, поскольку транспорт Responses по WebSocket не поддерживается. В упрощённой конфигурации `llm` запрос перехода на WebSocket к `/v1/responses` возвращает ошибку `405 Method Not Allowed` с кодом `websocket_not_supported`. В формате `routes`, если `policies.ai.routes` сопоставляет `/v1/responses` с `responses`, такой запрос возвращает ошибку `400`.

{{< tabs >}}
{{% tab name="Curl" %}}

```shell
curl 'http://localhost:4000/v1/responses' \
--header 'Content-Type: application/json' \
--data '{
  "model": "gpt-4o-mini",
  "input": "Tell me a story"
}'
```

{{% /tab %}}
{{% tab name="Python" %}}

> [!NOTE]
> Библиотека OpenAI требует параметр `api_key`. В зависимости от конфигурации agentgateway настоящий ключ может требоваться или не требоваться; во втором случае можно указать фиктивное значение.

```python
import openai

client = openai.OpenAI(
    api_key="anything",
    base_url="http://localhost:4000/v1"
)

response = client.responses.create(
    model="gpt-4o-mini",
    input="this is a test request, write a short poem"
)

print(response)
```

{{% /tab %}}
{{% tab name="JavaScript" %}}

```javascript
import OpenAI from "openai";

const openai = new OpenAI({
  apiKey: "anything",
  baseURL: "http://localhost:4000/v1",
});

const response = await openai.responses.create({
  model: "gpt-4o-mini",
  input: "this is a test request, write a short poem"
});

console.log(response);
```

{{% /tab %}}
{{% tab name="Другие" %}}

[Другие интеграции с клиентами LLM]({{< link-hextra path="/integrations/llm/clients/" >}}).

{{% /tab %}}
{{< /tabs >}}
