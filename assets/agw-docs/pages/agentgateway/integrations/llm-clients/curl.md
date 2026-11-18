Тестируйте agentgateway и взаимодействуйте с ним с помощью curl.

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Установите curl (в macOS и Linux он уже установлен).

{{< reuse "agw-docs/snippets/llm-client-setup-callout.md" >}}

## Пример конфигурации agentgateway {#example-agentgateway-configuration}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Настройте agentgateway через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
{{< reuse "agw-docs/standalone/llm/clients/ui-openai-port-3000.md" >}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/curl-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/curl-config.md" >}}
{{% /version %}}

## Отправка запроса {#send-a-request}

```sh
curl http://localhost:3000/v1/chat/completions \
  -H "content-type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [
      {"role": "user", "content": "Hello, how are you?"}
    ]
  }' | jq
```

Пример вывода:

```json
{
  "id": "chatcmpl-abc123",
  "object": "chat.completion",
  "created": 1677652288,
  "model": "gpt-4o-mini",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "I'm doing well, thank you! How can I help you today?"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 13,
    "completion_tokens": 16,
    "total_tokens": 29
  }
}
```

## Аутентификация {#authentication}

Если agentgateway требует аутентификацию, добавьте заголовок `Authorization`.

```sh
curl http://localhost:3000/v1/chat/completions \
  -H "content-type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [{"role": "user", "content": "Hello"}]
  }' | jq
```

## Потоковые ответы {#streaming-responses}

Используйте флаг `-N`, чтобы отключить буферизацию вывода при потоковой передаче.

```sh
curl http://localhost:3000/v1/chat/completions \
  -N \
  -H "content-type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [{"role": "user", "content": "Write a haiku about the cloud"}],
    "stream": true
  }'
```
