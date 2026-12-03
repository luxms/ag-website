---
title: Обзор
weight: 1
description: Обзор поддерживаемых провайдеров LLM и их возможностей.
next: /llm/providers
prev: /llm
---

Agentgateway интегрируется с различными провайдерами больших языковых моделей (LLM). Это позволяет использовать сервисы ИИ через единый интерфейс, сохраняя свободу выбора провайдера.

{{< reuse "agw-docs/snippets/about-llm.md" >}}

## Поддерживаемые провайдеры {#supported-providers}

Agentgateway поддерживает нативных провайдеров LLM, провайдеров, совместимых с OpenAI, и модели в собственной инфраструктуре.

### Нативные провайдеры {#native-providers}

{{< reuse "agw-docs/snippets/llm-comparison.md" >}}

### Встроенные провайдеры {#first-class-providers}

Для многих провайдеров есть отдельные интеграции с заданными базовыми URL и форматами запросов:
- [Baseten]({{< link-hextra path="/integrations/llm/providers/baseten/" >}})
- [Cerebras]({{< link-hextra path="/integrations/llm/providers/cerebras/" >}})
- [GitHub Copilot]({{< link-hextra path="/integrations/llm/providers/copilot/" >}})
- [DeepInfra]({{< link-hextra path="/integrations/llm/providers/deepinfra/" >}})
- [xAI (Grok)]({{< link-hextra path="/integrations/llm/providers/xai/" >}})
- [Cohere]({{< link-hextra path="/integrations/llm/providers/cohere/" >}})
- [Together AI]({{< link-hextra path="/integrations/llm/providers/togetherai/" >}})
- [Groq]({{< link-hextra path="/integrations/llm/providers/groq/" >}})
- [DeepSeek]({{< link-hextra path="/integrations/llm/providers/deepseek/" >}})
- [Mistral]({{< link-hextra path="/integrations/llm/providers/mistral/" >}})
- [Hugging Face]({{< link-hextra path="/integrations/llm/providers/huggingface/" >}})
- [OpenRouter]({{< link-hextra path="/integrations/llm/providers/openrouter/" >}})
- [Fireworks AI]({{< link-hextra path="/integrations/llm/providers/fireworks/" >}})
- [Meta]({{< link-hextra path="/integrations/llm/providers/meta/" >}})
- [Perplexity]({{< link-hextra path="/integrations/llm/providers/perplexity/" >}})
- [Nebius Token Factory]({{< link-hextra path="/integrations/llm/providers/nebius/" >}})
- [CoreWeave Serverless Inference]({{< link-hextra path="/integrations/llm/providers/coreweave/" >}})
- [TypeSafe]({{< link-hextra path="/integrations/llm/providers/typesafe/" >}})

### Решения в собственной инфраструктуре {#self-hosted-solutions}

Запускайте модели локально или в собственной инфраструктуре:
- [Ollama]({{< link-hextra path="/integrations/llm/providers/ollama/" >}})
- [vLLM]({{< link-hextra path="/integrations/llm/providers/custom/" >}})
- [LM Studio]({{< link-hextra path="/integrations/llm/providers/custom/" >}})

### Собственные провайдеры {#custom-providers}

Используйте [собственного провайдера]({{< link-hextra path="/integrations/llm/providers/custom/" >}}) для провайдеров без прямой поддержки, например vLLM или LM Studio. Agentgateway поддерживает все распространённые форматы LLM и обычно может интегрироваться с любым провайдером. Если нужного нет, [создайте задачу](https://github.com/agentgateway/agentgateway/issues/new).

## Использование API {#using-the-api}

Agentgateway предоставляет несколько конечных точек API, включая [OpenAI Chat Completions](https://developers.openai.com/api/reference/chat-completions/overview), [Anthropic Messages](https://platform.claude.com/docs/en/api/messages) и другие. В зависимости от API запроса и выбранного провайдера agentgateway передаёт запрос без изменений или преобразует его.

Единый API позволяет подключать клиентов к любому провайдеру независимо от используемого ими API.

Ниже приведены базовые примеры работы с Chat Completions API.
> [!NOTE]
> Подробные настройки типов конечных точек API, включая Chat Completions и OpenAI Realtime API, см. в разделе [Типы API]({{< link-hextra path="/documentation/llm/api-types/" >}}).

{{< tabs >}}
{{% tab name="Curl" %}}

```shell
curl 'http://localhost:4000/v1/chat/completions' \
--header 'Content-Type: application/json' \
--data ' {
  "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
  "messages": [
    {
      "role": "user",
      "content": "Tell me a story"
    }
  ]
}
'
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

response = client.chat.completions.create(model="gpt-4o-mini", messages = [
    {
        "role": "user",
        "content": "this is a test request, write a short poem"
    }
])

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
{{< /tabs >}}

### Строки параметров в преобразованных запросах {#query-strings-on-converted-requests}

Строка параметров клиента относится к формату API, вызванному клиентом. Для Chat Completions, Messages, Responses и Gemini она сохраняется, если провайдер получает тот же формат, и удаляется при преобразовании в другой. Например, запрос Messages к `/v1/messages?beta=true`, преобразованный в Chat Completions для провайдера Gemini, поступает провайдеру без `?beta=true`.

Исключения:

- Запрос Amazon Bedrock к конечной точке Runtime всегда удаляет строку параметров клиента, поскольку Runtime обслуживает только Bedrock API.
- Встроенный провайдер с `params.hostOverride` без `params.pathPrefix` получает путь и строку параметров клиента без изменений. Префикс пути провайдера отличается от `llm.pathPrefix`, задающего базовый путь клиентских запросов.
- Запрос по пути, передаваемому без преобразования формата, сохраняет строку параметров клиента.

## Маршрутизация моделей и псевдонимы {#model-routing-and-aliases}

Маршрутизация моделей настраивается в разделе `llm` файла конфигурации agentgateway. Раздел `llm` предлагает упрощённый подход, ориентированный на модели, по сравнению с `gateways` и `routes`. Подробнее об этих подходах см. [Режимы конфигурации LLM]({{< link-hextra path="/documentation/llm/configuration-modes/" >}}).
Конфигурации моделей в этом разделе располагаются в `llm.models`.

Agentgateway сопоставляет входное имя модели и направляет запрос настроенной модели. Исходящее имя может совпадать с входным, преобразовываться или быть заданным статически.

{{< reuse "agw-docs/snippets/model-exposure-patterns-tip.md" >}}

| Поле | Назначение |
|-------|---------|
| `models.name` | Имя модели для сопоставления с входящими клиентскими запросами. Agentgateway сравнивает его с полем `model` тела запроса. Шаблон `*` соответствует любому имени. |
| `params.model` | Имя модели, отправляемое провайдеру. Если задано, переопределяет модель запроса; иначе модель запроса передаётся без изменений. |
| `transformation.model` | Выражение CEL для имени модели провайдера, например `llmRequest.model.stripPrefix("openai/")`. Выполняется после `params.model` и переопределяет его значение. |

Agentgateway распознаёт стандартные пути API LLM, например `/v1/chat/completions`, `/v1/messages`, `/v1/responses`, `/v1/systemone`, `/v1/audio/transcriptions`, `/v1/audio/translations`, `/v1/audio/speech` и `/v1/models`, только при точном совпадении пути запроса. Пути провайдеров, в которых указана модель, например пути Gemini и Vertex AI с `:generateContent`, сопоставляются с шаблоном. Путь подсчёта токенов Claude в Vertex AI, `/{version}/projects/{project}/locations/{location}/publishers/anthropic/models/count-tokens:rawPredict`, также сопоставляется с шаблоном. Запрос обрабатывается как запрос Anthropic для подсчёта токенов, а модель определяется по телу запроса. Запрос к другому пути, например `/other/v1/messages` или `/v1/messages/extra`, не отклоняется. Agentgateway выбирает модель по телу запроса и передаёт запрос провайдеру в режиме сквозной передачи без преобразования формата и переопределения `params.model`.

Чтобы обслуживать стандартные пути LLM под базовым путём, задайте `llm.pathPrefix`. Например, `pathPrefix: /tenant-a` позволяет вызывать `/tenant-a/v1/chat/completions`. Шлюз удаляет `/tenant-a` перед маршрутизацией моделей и отправкой провайдеру, а для путей вне префикса возвращает `404`. Префикс должен начинаться с `/` и не может содержать параметры или фрагмент. Допускается только один префикс, завершающая косая черта игнорируется.

Если выбранная модель меняет имя модели провайдера, шлюз переписывает его перед отправкой. Это относится и к телам JSON, и к multipart-данным формы, например `/v1/audio/transcriptions`. В multipart-запросах поля файлов и прочие поля сохраняются, а каждое поле формы `model` переписывается.

{{< reuse "agw-docs/pages/agentgateway/llm/model-exposure-patterns.md" >}}
