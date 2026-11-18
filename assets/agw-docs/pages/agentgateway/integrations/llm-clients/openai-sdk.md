Вызывайте настроенных провайдеров LLM из кода приложения через agentgateway с помощью OpenAI SDK для Python, Node.js или Go.

Agentgateway предоставляет API, совместимый с OpenAI. Укажите адрес agentgateway как базовый URL SDK и отправляйте запросы OpenAI Chat Completions. Agentgateway направляет запрос провайдеру, соответствующему полю `model`, и преобразует его, если провайдер использует другой API, например Anthropic, Amazon Bedrock или Vertex AI. Поддержку API по провайдерам см. в разделе [Обзор LLM]({{< link-hextra path="/documentation/llm/about/" >}}).

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

{{< reuse "agw-docs/snippets/llm-client-setup-callout.md" >}}

## Пример конфигурации agentgateway {#example-agentgateway-configuration}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Настройте agentgateway через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
{{< reuse "agw-docs/standalone/llm/clients/ui-openai-port-3000.md" >}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/openai-sdk-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/openai-sdk-config.md" >}}
{{% /version %}}

## Python

1. Установите OpenAI SDK в проект Python.

   ```sh
   pip install openai
   ```

2. Создайте и запустите следующий скрипт для отправки запроса через agentgateway.

   ```python
   from openai import OpenAI

   client = OpenAI(
       base_url="http://localhost:3000/v1",
       api_key="anything",  # placeholder if gateway has no auth
   )

   response = client.chat.completions.create(
       model="gpt-4o-mini",
       messages=[{"role": "user", "content": "Hello!"}],
   )
   print(response.choices[0].message.content)
   ```

SDK также можно настроить через переменные окружения.

```sh
export OPENAI_BASE_URL=http://localhost:3000/v1
export OPENAI_API_KEY=anything
```

Затем инициализируйте клиент без аргументов.

```python
from openai import OpenAI

client = OpenAI()  # picks up OPENAI_BASE_URL and OPENAI_API_KEY from env
```

## Node.js

1. Установите OpenAI SDK в проект Node.js.

   ```sh
   npm install openai
   ```

2. Создайте и запустите следующий скрипт для отправки запроса через agentgateway.

   ```javascript
   import OpenAI from "openai";

   const client = new OpenAI({
     baseURL: "http://localhost:3000/v1",
     apiKey: "anything",
   });

   const response = await client.chat.completions.create({
     model: "gpt-4o-mini",
     messages: [{ role: "user", content: "Hello!" }],
   });
   console.log(response.choices[0].message.content);
   ```

## Go

1. Добавьте OpenAI Go SDK в модуль.

   ```sh
   go get github.com/openai/openai-go/v3
   ```

2. Создайте и запустите следующую программу для отправки запроса через agentgateway.

   ```go
   package main

   import (
   	"context"
   	"fmt"

   	"github.com/openai/openai-go/v3"
   	"github.com/openai/openai-go/v3/option"
   )

   func main() {
   	client := openai.NewClient(
   		option.WithBaseURL("http://localhost:3000/v1"),
   		option.WithAPIKey("anything"),
   	)

   	resp, err := client.Chat.Completions.New(context.Background(), openai.ChatCompletionNewParams{
   		Model:    "gpt-4o-mini",
   		Messages: []openai.ChatCompletionMessageParamUnion{openai.UserMessage("Hello!")},
   	})
   	if err != nil {
   		panic(err)
   	}
   	fmt.Println(resp.Choices[0].Message.Content)
   }
   ```

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" %}}
## Вызов нескольких провайдеров {#call-more-than-one-provider}

Добавьте для каждого провайдера запись модели с префиксом провайдера. Код SDK остаётся прежним, меняется только значение `model`.

В следующем файле конфигурации agentgateway задайте `OPENAI_API_KEY` и `ANTHROPIC_API_KEY` реальными ключами провайдеров. Примеры SDK используют фиктивные значения ключей.

```yaml
# yaml-language-server: $schema=https://agentgateway.dev/schema/config
llm:
  port: 3000
  models:
  - name: "openai/*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("openai/")
  - name: "anthropic/*"
    provider: anthropic
    params:
      apiKey: "$ANTHROPIC_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("anthropic/")
```

```python
messages = [{"role": "user", "content": "Hello!"}]
client.chat.completions.create(model="openai/gpt-4o-mini", messages=messages)
client.chat.completions.create(model="anthropic/claude-sonnet-4-5", messages=messages)
```

Agentgateway удаляет префикс и направляет запрос соответствующему провайдеру. Другие способы именования описаны в разделе [Несколько провайдеров LLM]({{< link-hextra path="/integrations/llm/providers/multiple-llms/" >}}).

## Переход с LiteLLM SDK {#migrate-from-the-litellm-sdk}

Конфигурация предыдущего раздела принимает `openai/gpt-4o-mini` и `anthropic/claude-sonnet-4-5`, поэтому эти строки моделей LiteLLM можно сохранить. Другие строки требуют соответствующей конфигурации шлюза. Пример показывает перенос вызовов Chat Completions. Параметры отдельных провайдеров и прочие возможности LiteLLM проверяйте отдельно. Замените вызов `litellm` на OpenAI SDK и перенесите ключи API из приложения в конфигурацию agentgateway раздела [Вызов нескольких провайдеров](#call-more-than-one-provider).

До перехода, с LiteLLM:

```python
from litellm import completion

response = completion(
    model="anthropic/claude-sonnet-4-5",
    messages=[{"role": "user", "content": "Hello!"}],
)
print(response.choices[0].message.content)
```

После перехода, с agentgateway:

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:3000/v1", api_key="anything")

response = client.chat.completions.create(
    model="anthropic/claude-sonnet-4-5",
    messages=[{"role": "user", "content": "Hello!"}],
)
print(response.choices[0].message.content)
```

Для асинхронных вызовов замените `acompletion` на `AsyncOpenAI`:

```python
import asyncio
from openai import AsyncOpenAI

async_client = AsyncOpenAI(base_url="http://localhost:3000/v1", api_key="anything")

async def main():
    response = await async_client.chat.completions.create(
        model="anthropic/claude-sonnet-4-5",
        messages=[{"role": "user", "content": "Hello!"}],
    )
    print(response.choices[0].message.content)

asyncio.run(main())
```

| LiteLLM SDK | OpenAI SDK с agentgateway |
|---|---|
| `completion(...)` | `client.chat.completions.create(...)` |
| `await acompletion(...)` | `await async_client.chat.completions.create(...)` |
| `stream=True` | `stream=True` |
| `embedding(...)` | `client.embeddings.create(...)`. См. [Векторные представления]({{< link-hextra path="/documentation/llm/api-types/embeddings/" >}}). |
| `num_retries=3` | `OpenAI(..., max_retries=3)` на клиенте или [политика повторных попыток]({{< link-hextra path="/documentation/configuration/resiliency/retries/" >}}) в agentgateway |
| `Router(..., fallbacks=[...])` | [Виртуальная модель с переключением при отказе]({{< link-hextra path="/documentation/llm/virtual-models/#failover-routing" >}}). Клиент отправляет имя виртуальной модели. |
| `completion_cost(...)` | Agentgateway рассчитывает стоимость запроса по [каталогу цен моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}) и записывает стоимость в долларах США в журналы доступа, трассировки и метрики. |
| Ключи провайдеров, например `ANTHROPIC_API_KEY`, в окружении приложения | `params.apiKey` каждой модели в конфигурации agentgateway |

При резервном переключении LiteLLM неудачный запрос переходит к следующей модели. В agentgateway запрос, вызвавший исключение бэкенда из активного набора, возвращает ошибку, а последующие идут следующей группе приоритета. OpenAI Python SDK по умолчанию дважды повторяет такой запрос (`max_retries=2`), и повторная попытка достигает модели этой группы. Если задано `max_retries=0`, настройте политику повторных попыток в agentgateway.

Если вы также используете прокси LiteLLM, преобразуйте его конфигурацию по руководству [Переход с LiteLLM]({{< link-hextra path="/documentation/configuration/import/" >}}).
{{% /version %}}

## Аутентификация с JWT {#authenticate-with-a-jwt}

Настройте {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[политику `jwtAuth`]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[политику `jwtAuth`]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}){{< /version >}} в agentgateway. Задайте `mode: strict`, чтобы требовать действительный токен для каждого запроса.

Получите JWT access token для API шлюза у провайдера идентификации. Токен должен соответствовать правилам проверки политики, включая заданные требования к издателю и аудитории. Задайте `AGENTGATEWAY_JWT` в окружении приложения самим токеном без префикса `Bearer `.

Передайте токен как ключ API SDK. SDK отправляет `Authorization: Bearer <token>`.

```python
import os
from openai import OpenAI

jwt_token = os.environ["AGENTGATEWAY_JWT"]
client = OpenAI(
    base_url="http://localhost:3000/v1",
    api_key=jwt_token,
)
```

Этот токен аутентифицирует вызывающую сторону в agentgateway. Храните ключи API провайдеров в конфигурации agentgateway. После истечения токена получите новый и обновите клиент SDK перед следующими запросами.
