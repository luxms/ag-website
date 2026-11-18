## Учёт использования в потоковых ответах {#usage-in-streamed-replies}

Потоковые ответы Chat Completions через agentgateway всегда заканчиваются фрагментом с данными использования; отключить его нельзя. При прямом обращении к OpenAI этот фрагмент возвращается только при `stream_options.include_usage: true`. При работе через agentgateway параметр `include_usage` устанавливается в `true` для каждого потокового запроса, даже если клиент задаёт `false`, поскольку счётчики токенов берутся из данных использования.

Убедитесь, что код клиента обрабатывает фрагмент с данными использования. Последний фрагмент содержит `usage`. У провайдеров, совместимых с OpenAI, и Amazon Bedrock в нём пустой массив `choices`, поэтому чтение `choices[0]` из каждого фрагмента вызывает ошибку на последнем. У других провайдеров, например Anthropic и Gemini, фрагмент с `usage` может также содержать элемент `choices`, например вместе с `finish_reason`. Перед чтением `choices[0]` проверяйте, что массив непустой, и читайте `usage` из любого фрагмента, в котором это поле задано.

### Пример потокового ответа {#streamed-reply-example}

Последние фрагменты потокового ответа провайдера, совместимого с OpenAI, выглядят как в следующем примере. Фрагмент с данными использования идёт непосредственно перед `data: [DONE]`, а во всех предыдущих фрагментах задано `usage: null`.

```text
data: {"id":"chatcmpl-123","model":"gpt-4o-mini","choices":[{"index":0,"delta":{"content":"Hello!"},"finish_reason":null}],"usage":null}

data: {"id":"chatcmpl-123","model":"gpt-4o-mini","choices":[{"index":0,"delta":{},"finish_reason":"stop"}],"usage":null}

data: {"id":"chatcmpl-123","model":"gpt-4o-mini","choices":[],"usage":{"prompt_tokens":12,"completion_tokens":3,"total_tokens":15}}

data: [DONE]
```

### Обработка фрагмента с данными использования в коде {#handle-usage-chunk}

Следующие примеры выводят потоковый ответ. Они читают `choices[0]` только при непустом массиве `choices` и выводят счётчики токенов из фрагмента, содержащего `usage`.

{{< tabs >}}
{{% tab name="Python" %}}

```python
import openai

client = openai.OpenAI(
    api_key="anything",
    base_url="http://localhost:4000/v1"
)

stream = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "write a short poem"}],
    stream=True
)

for chunk in stream:
    if chunk.choices:
        print(chunk.choices[0].delta.content or "", end="")
    if chunk.usage:
        # The final chunk carries the token counts.
        print(f"\nTotal tokens: {chunk.usage.total_tokens}")
```

{{% /tab %}}
{{% tab name="JavaScript" %}}

```javascript
import OpenAI from "openai";

const openai = new OpenAI({
  apiKey: "anything",
  baseURL: "http://localhost:4000/v1",
});

const stream = await openai.chat.completions.create({
  model: "gpt-4o-mini",
  messages: [{ role: "user", content: "write a short poem" }],
  stream: true,
});

for await (const chunk of stream) {
  if (chunk.choices.length > 0) {
    process.stdout.write(chunk.choices[0].delta?.content ?? "");
  }
  if (chunk.usage) {
    // The final chunk carries the token counts.
    console.log(`\nTotal tokens: ${chunk.usage.total_tokens}`);
  }
}
```

{{% /tab %}}
{{< /tabs >}}
