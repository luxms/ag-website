---
title: Генерация ответов в чате
weight: 10
description: Отправляйте запросы генерации ответов в чате через agentgateway с помощью OpenAI Chat Completions API.
---

OpenAI Chat Completions API (`/v1/chat/completions`) — основной интерфейс agentgateway для генерации текста и приложений чата.

## Об API {#about}

[OpenAI Chat Completions API](https://developers.openai.com/api/docs/guides/text) — наиболее распространённая конечная точка LLM. Agentgateway проксирует эти запросы настроенным провайдерам, обеспечивая учёт токенов, метрики наблюдаемости и применение политик.

## Настройка типа маршрута {#route-type-configuration}

В упрощённой конфигурации `llm` agentgateway автоматически назначает запросам `/v1/chat/completions` тип маршрута `completions`, поэтому явно настраивать маршрут не требуется.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```

Для явной настройки типа маршрута используйте формат `gateways` и `routes` и задайте тип `completions` в отображении `policies.ai.routes`.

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
        "/v1/chat/completions": "completions"
    backendAuth:
      key: "$OPENAI_API_KEY"
```

> [!NOTE]
> Подробнее о маршрутизации моделей и режимах конфигурации см. [Маршрутизация моделей и псевдонимы]({{< link-hextra path="/documentation/llm/about/" >}}).

## Перенос рассуждений при преобразовании маршрута {#reasoning-carryover-on-a-converted-route}

Для запроса Chat Completions не обязателен провайдер, поддерживающий формат OpenAI Chat Completions. При преобразовании исходящего запроса в формат Anthropic Messages история рассуждений переносится между ходами диалога. Поэтому клиент, повторно передающий свои сообщения ассистента, сохраняет предыдущие рассуждения модели.

При отправке сообщение ассистента с `reasoning_content` и непустым `reasoning_signature` передаётся как подписанный блок `thinking`, расположенный перед текстом и вызовами инструментов. Неподписанное `reasoning_content` опускается, поскольку провайдер отклоняет блок рассуждений без подписи.

При возврате подпись блока рассуждений передаётся как `reasoning_signature` и в буферизованном, и в потоковом ответе, чтобы клиент мог повторно передать ход диалога. Если буферизованный ответ содержит несколько блоков рассуждений, их текст объединяется в одно `reasoning_content`, а `reasoning_signature` не отправляется.

> [!NOTE]
> Передавайте подпись обратно вместе с рассуждениями. Если клиент сохраняет `reasoning_content`, но отбрасывает `reasoning_signature`, на следующем ходе история рассуждений теряется без ошибки или предупреждения.

Об аналогичном поведении в обратном направлении, когда клиент Messages обращается к провайдеру Chat Completions, см. [Преобразование в формат Chat Completions]({{< link-hextra path="/documentation/llm/api-types/messages/#converting-to-the-chat-completions-format" >}}).

> [!NOTE]
> Модели рассуждения Mistral могут возвращать `message.content` или потоковый `delta.content` в виде массива частей `thinking` и `text`. Встроенный [провайдер `mistral`]({{< link-hextra path="/integrations/llm/providers/mistral/" >}}) поддерживает только формат Chat Completions для запросов чата. На маршруте Chat Completions agentgateway передаёт эти части без изменений. Запросы Messages и Responses к этому провайдеру преобразуются в Chat Completions. После преобразования ответа остаются только текстовые части, без блока `thinking` или элемента рассуждения.

## Файлы при преобразовании маршрута {#file-parts-on-a-converted-route}

Когда пользовательское сообщение Chat Completions поступает провайдеру с форматом Messages, встроенный элемент содержимого `file` становится блоком `document` Messages. Задайте `file.file_data` как URI `data:` с base64, например `data:application/pdf;base64,<base64>`. Заголовок документа берётся из `file.filename`. Поле `prompt_cache_breakpoint` у файла преобразуется во временную точку кэширования `cache_control` блока документа.

Преобразование отклоняет файлы, которые невозможно передать встроенными провайдеру Messages. Значения `file_id`, необёрнутая строка base64, удалённый URL или файловый элемент без содержимого вызывают ошибку неподдерживаемого преобразования.

## Учёт использования в преобразованных ответах {#usage-in-converted-replies}

Ответы Chat Completions следуют соглашениям OpenAI об учёте использования, даже если agentgateway преобразует ответ провайдера из другого формата. Если провайдер сообщает токены кэша промптов, они включаются в `usage.prompt_tokens`. При наличии данных показатели кэша также передаются отдельно, например в полях `usage.prompt_tokens_details.cached_tokens`, `usage.prompt_tokens_details.cache_write_tokens`, `usage.cache_read_input_tokens` и `usage.cache_creation_input_tokens`.

Если совместимый с OpenAI ответ Gemini сообщает токены рассуждений отдельно от `usage.completion_tokens`, нормализованный счётчик вывода включает видимый вывод и токены рассуждений. Преобразованные ответы Messages и Responses используют это нормализованное значение в `usage.output_tokens`.

{{< reuse "agw-docs/snippets/chat-completions-streamed-usage.md" >}}

## Использование API {#using-the-api}

Работа с Chat Completions API полностью совпадает с прямым обращением к OpenAI: меняется только базовый URL. Это позволяет сохранить существующий код и SDK.

{{< tabs >}}
{{% tab name="Curl" %}}

```shell
curl 'http://localhost:4000/v1/chat/completions' \
--header 'Content-Type: application/json' \
--data '{
  "model": "gpt-4o-mini",
  "messages": [
    {
      "role": "user",
      "content": "Tell me a story"
    }
  ]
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

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {
            "role": "user",
            "content": "this is a test request, write a short poem"
        }
    ]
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

const response = await openai.chat.completions.create({
  model: "gpt-4o-mini",
  messages: [{ role: "user", content: "this is a test request, write a short poem" }]
});

console.log(response);
```

{{% /tab %}}
{{% tab name="Другие" %}}

[Другие интеграции с клиентами LLM]({{< link-hextra path="/integrations/llm/clients/" >}}).

{{% /tab %}}
{{< /tabs >}}
