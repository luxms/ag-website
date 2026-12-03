{{% steps %}}

### Шаг 1. Настройте учётные данные провайдера {#step-1-set-up-provider-credentials}

Настройте учётные данные выбранного провайдера. Варианты для рабочей среды описаны в [справочнике провайдеров]({{< link-hextra path="/integrations/llm/providers/" >}}).

> [!NOTE]
> Каждый шаг содержит вкладку для каждого поддерживаемого интерфейсом провайдера. Все вкладки не помещаются на экране: прокрутите полосу вправо, чтобы увидеть остальные. Порядок совпадает со списком **Provider** в интерфейсе.

{{< tabs >}}
{{% tab name="OpenAI" %}}
```sh
export OPENAI_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="Anthropic" %}}
```sh
export ANTHROPIC_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="Gemini" %}}
```sh
export GEMINI_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="Vertex AI" %}}
Выполните аутентификацию через Google Application Default Credentials:

```sh
gcloud auth application-default login
```
{{% /tab %}}
{{% tab name="Amazon Bedrock" %}}
Настройте учётные данные AWS из окружения:

```sh
aws configure
```
{{% /tab %}}
{{% tab name="Azure" %}}
```sh
export AZURE_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="GitHub Copilot" %}}
```sh
export GH_COPILOT_TOKEN='<your-token>'
```
{{% /tab %}}
{{% tab name="Собственный провайдер" %}}
```sh
export CUSTOM_PROVIDER_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="Baseten" %}}
```sh
export BASETEN_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="Cerebras" %}}
```sh
export CEREBRAS_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="Cohere" %}}
```sh
export COHERE_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="DeepInfra" %}}
```sh
export DEEPINFRA_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="DeepSeek" %}}
```sh
export DEEPSEEK_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="Fireworks AI" %}}
```sh
export FIREWORKS_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="Groq" %}}
```sh
export GROQ_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="Hugging Face" %}}
```sh
export HUGGINGFACE_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="Mistral AI" %}}
```sh
export MISTRAL_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="Ollama" %}}
Ollama не требует ключа API. Убедитесь, что Ollama работает:

```sh
ollama serve
```
{{% /tab %}}
{{% tab name="OpenRouter" %}}
```sh
export OPENROUTER_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="Together AI" %}}
```sh
export TOGETHER_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{% tab name="xAI" %}}
```sh
export XAI_API_KEY='<your-api-key>'
```
{{% /tab %}}
{{< /tabs >}}

### Шаг 2. Запустите agentgateway {#step-2-start-agentgateway}

Модель будет добавлена через интерфейс на следующих шагах, поэтому agentgateway можно запустить без файла конфигурации. При запуске `agentgateway` без указания конфигурации он создаёт базовую конфигурацию по пути `~/.config/agentgateway/config.yaml` и автоматически использует её.

```sh
agentgateway
```

Пример вывода:

```
info  app  serving UI at http://localhost:4000/ui
```

### Шаг 3. Включите LLM {#step-3-enable-llm}

1. Откройте [интерфейс agentgateway](http://localhost:4000/ui/).
2. При первом запуске открывается мастер **Welcome to Agentgateway**. Нажмите **Enable LLM**, затем **Continue**.

   {{< reuse-image src="img/ui-welcome-wizard.png" srcDark="img/ui-welcome-wizard-dark.png" >}}

Открывается главная страница **Gateway Overview** со строками **LLM**, **MCP** и **Traffic**.

### Шаг 4. Добавьте модель {#step-4-add-a-model}

В разделе **LLM** навигации нажмите **Models**, затем **Add model**. Следуйте вкладке вашего провайдера.

{{< tabs >}}
{{% tab name="OpenAI" %}}
1. В **Incoming model match** введите `{{< reuse "agw-docs/snippets/openai-model.md" >}}`.
2. В **Provider** выберите **OpenAI**.
3. В **Provider API key** выберите **Env var** и введите `OPENAI_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model.png" srcDark="img/ui-llm-add-model-dark.png" >}}
{{% /tab %}}
{{% tab name="Anthropic" %}}
1. В **Incoming model match** введите `claude-haiku-4-5`.
2. В **Provider** выберите **Anthropic**.
3. В **Provider API key** выберите **Env var** и введите `ANTHROPIC_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-anthropic.png" >}}
{{% /tab %}}
{{% tab name="Gemini" %}}
1. В **Incoming model match** введите `gemini-2.5-flash`.
2. В **Provider** выберите **Gemini**.
3. В **Provider API key** выберите **Env var** и введите `GEMINI_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-gemini.png" >}}
{{% /tab %}}
{{% tab name="Vertex AI" %}}
1. В **Incoming model match** введите `gemini-2.5-flash`.
2. В **Provider** выберите **Vertex AI**.
3. Оставьте **Google credentials** равным **ADC**.
4. В **Vertex project** введите идентификатор проекта Google Cloud. В **Vertex region** введите `us-central1` или свой регион.
5. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-vertex.png" >}}
{{% /tab %}}
{{% tab name="Amazon Bedrock" %}}
1. В **Incoming model match** введите `amazon.nova-lite-v1:0`.
2. В **Provider** выберите **Amazon Bedrock**.
3. Оставьте **AWS credentials** равным **Ambient**.
4. В **AWS region** введите `us-west-2` или свой регион.
5. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-bedrock.png" >}}
{{% /tab %}}
{{% tab name="Azure" %}}
1. В **Incoming model match** введите `gpt-4.1`.
2. В **Provider** выберите **Azure**.
3. В **Azure credentials** выберите **API key**. Затем выберите **Env var** и введите `AZURE_API_KEY`.
4. В **Azure resource name** введите имя ресурса Azure OpenAI.
5. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-azure.png" >}}
{{% /tab %}}
{{% tab name="GitHub Copilot" %}}
1. В **Incoming model match** введите `gpt-4.1`.
2. В **Provider** выберите **GitHub Copilot**.
3. В **Provider API key** выберите **Env var** и введите `GH_COPILOT_TOKEN`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-copilot.png" >}}
{{% /tab %}}
{{% tab name="Собственный провайдер" %}}
1. В **Incoming model match** введите `my-model`.
2. В **Provider** выберите **Custom**.
3. В **Provider API key** выберите **Env var** и введите `CUSTOM_PROVIDER_API_KEY`.
4. В **Base URL** введите базовый URL провайдера, например `https://llm.example.com/v1`. Оставьте **Chat completions** выбранным.
5. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-custom.png" >}}
{{% /tab %}}
{{% tab name="Baseten" %}}
1. В **Incoming model match** введите `openai/gpt-oss-120b`.
2. В **Provider** выберите **Baseten**.
3. В **Provider API key** выберите **Env var** и введите `BASETEN_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-baseten.png" >}}
{{% /tab %}}
{{% tab name="Cerebras" %}}
1. В **Incoming model match** введите `gpt-oss-120b`.
2. В **Provider** выберите **Cerebras**.
3. В **Provider API key** выберите **Env var** и введите `CEREBRAS_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-cerebras.png" >}}
{{% /tab %}}
{{% tab name="Cohere" %}}
1. В **Incoming model match** введите `command-a-03-2025`.
2. В **Provider** выберите **Cohere**.
3. В **Provider API key** выберите **Env var** и введите `COHERE_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-cohere.png" >}}
{{% /tab %}}
{{% tab name="DeepInfra" %}}
1. В **Incoming model match** введите `Qwen/Qwen3-32B`.
2. В **Provider** выберите **DeepInfra**.
3. В **Provider API key** выберите **Env var** и введите `DEEPINFRA_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-deepinfra.png" >}}
{{% /tab %}}
{{% tab name="DeepSeek" %}}
1. В **Incoming model match** введите `deepseek-v4-flash`.
2. В **Provider** выберите **DeepSeek**.
3. В **Provider API key** выберите **Env var** и введите `DEEPSEEK_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-deepseek.png" >}}
{{% /tab %}}
{{% tab name="Fireworks AI" %}}
1. В **Incoming model match** введите `accounts/fireworks/models/gpt-oss-120b`.
2. В **Provider** выберите **Fireworks AI**.
3. В **Provider API key** выберите **Env var** и введите `FIREWORKS_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-fireworks.png" >}}
{{% /tab %}}
{{% tab name="Groq" %}}
1. В **Incoming model match** введите `llama-3.1-8b-instant`.
2. В **Provider** выберите **Groq**.
3. В **Provider API key** выберите **Env var** и введите `GROQ_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-groq.png" >}}
{{% /tab %}}
{{% tab name="Hugging Face" %}}
1. В **Incoming model match** введите `Qwen/Qwen3-32B`.
2. В **Provider** выберите **Hugging Face**.
3. В **Provider API key** выберите **Env var** и введите `HUGGINGFACE_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-huggingface.png" >}}
{{% /tab %}}
{{% tab name="Mistral AI" %}}
1. В **Incoming model match** введите `mistral-small-latest`.
2. В **Provider** выберите **Mistral AI**.
3. В **Provider API key** выберите **Env var** и введите `MISTRAL_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-mistral.png" >}}
{{% /tab %}}
{{% tab name="Ollama" %}}
1. В **Incoming model match** введите `llama3.2`.
2. В **Provider** выберите **Ollama**.
3. Оставьте **Provider API key** равным **Unset**.
4. В **Base URL** укажите `http://localhost:11434/v1` или URL сервера Ollama.
5. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-ollama.png" >}}
{{% /tab %}}
{{% tab name="OpenRouter" %}}
1. В **Incoming model match** введите `anthropic/claude-haiku-4.5`.
2. В **Provider** выберите **OpenRouter**.
3. В **Provider API key** выберите **Env var** и введите `OPENROUTER_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-openrouter.png" >}}
{{% /tab %}}
{{% tab name="Together AI" %}}
1. В **Incoming model match** введите `meta-llama/Llama-3.3-70B-Instruct-Turbo`.
2. В **Provider** выберите **Together AI**.
3. В **Provider API key** выберите **Env var** и введите `TOGETHER_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-togetherai.png" >}}
{{% /tab %}}
{{% tab name="xAI" %}}
1. В **Incoming model match** введите `grok-4.3`.
2. В **Provider** выберите **xAI**.
3. В **Provider API key** выберите **Env var** и введите `XAI_API_KEY`.
4. Нажмите **Save model**.

{{< reuse-image src="img/ui-llm-add-model-xai.png" >}}
{{% /tab %}}
{{< /tabs >}}

### Шаг 5. Отправьте запрос chat completion {#step-5-send-a-chat-completion-request}

Из другого терминала отправьте запрос к конечной точке chat completions.

{{< tabs >}}
{{% tab name="OpenAI" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: OpenAI through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Anthropic" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "claude-haiku-4-5",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Anthropic through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Gemini" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "gemini-2.5-flash",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Gemini through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Vertex AI" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "gemini-2.5-flash",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Vertex AI through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Amazon Bedrock" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "amazon.nova-lite-v1:0",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Amazon Bedrock through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Azure" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "gpt-4.1",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Azure through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="GitHub Copilot" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "gpt-4.1",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: GitHub Copilot through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Собственный провайдер" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "my-model",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Custom through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Baseten" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "openai/gpt-oss-120b",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Baseten through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Cerebras" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "gpt-oss-120b",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Cerebras through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Cohere" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "command-a-03-2025",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Cohere through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="DeepInfra" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "Qwen/Qwen3-32B",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: DeepInfra through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="DeepSeek" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "deepseek-v4-flash",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: DeepSeek through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Fireworks AI" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "accounts/fireworks/models/gpt-oss-120b",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Fireworks AI through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Groq" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "llama-3.1-8b-instant",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Groq through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Hugging Face" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "Qwen/Qwen3-32B",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Hugging Face through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Mistral AI" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "mistral-small-latest",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Mistral AI through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Ollama" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "llama3.2",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Ollama through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="OpenRouter" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "anthropic/claude-haiku-4.5",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: OpenRouter through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="Together AI" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "meta-llama/Llama-3.3-70B-Instruct-Turbo",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: Together AI through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{% tab name="xAI" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "grok-4.3",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: xAI through agentgateway works"
      }
    ]
  }'
```
{{% /tab %}}
{{< /tabs >}}

Тот же запрос можно отправить со встроенной площадки.

{{< tabs >}}
{{% tab name="OpenAI" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `{{< reuse "agw-docs/snippets/openai-model.md" >}}`.
3. В **User message** введите `Reply with exactly: OpenAI through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Anthropic" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `claude-haiku-4-5`.
3. В **User message** введите `Reply with exactly: Anthropic through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Gemini" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `gemini-2.5-flash`.
3. В **User message** введите `Reply with exactly: Gemini through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Vertex AI" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `gemini-2.5-flash`.
3. В **User message** введите `Reply with exactly: Vertex AI through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Amazon Bedrock" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `amazon.nova-lite-v1:0`.
3. В **User message** введите `Reply with exactly: Amazon Bedrock through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Azure" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `gpt-4.1`.
3. В **User message** введите `Reply with exactly: Azure through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="GitHub Copilot" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `gpt-4.1`.
3. В **User message** введите `Reply with exactly: GitHub Copilot through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Собственный провайдер" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `my-model`.
3. В **User message** введите `Reply with exactly: Custom through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Baseten" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `openai/gpt-oss-120b`.
3. В **User message** введите `Reply with exactly: Baseten through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Cerebras" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `gpt-oss-120b`.
3. В **User message** введите `Reply with exactly: Cerebras through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Cohere" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `command-a-03-2025`.
3. В **User message** введите `Reply with exactly: Cohere through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="DeepInfra" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `Qwen/Qwen3-32B`.
3. В **User message** введите `Reply with exactly: DeepInfra through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="DeepSeek" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `deepseek-v4-flash`.
3. В **User message** введите `Reply with exactly: DeepSeek through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Fireworks AI" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `accounts/fireworks/models/gpt-oss-120b`.
3. В **User message** введите `Reply with exactly: Fireworks AI through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Groq" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `llama-3.1-8b-instant`.
3. В **User message** введите `Reply with exactly: Groq through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Hugging Face" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `Qwen/Qwen3-32B`.
3. В **User message** введите `Reply with exactly: Hugging Face through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Mistral AI" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `mistral-small-latest`.
3. В **User message** введите `Reply with exactly: Mistral AI through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Ollama" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `llama3.2`.
3. В **User message** введите `Reply with exactly: Ollama through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="OpenRouter" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `anthropic/claude-haiku-4.5`.
3. В **User message** введите `Reply with exactly: OpenRouter through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="Together AI" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `meta-llama/Llama-3.3-70B-Instruct-Turbo`.
3. В **User message** введите `Reply with exactly: Together AI through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{% tab name="xAI" %}}
1. Откройте [площадку LLM](http://localhost:4000/ui/llm/playground/).
2. В **Model** выберите `grok-4.3`.
3. В **User message** введите `Reply with exactly: xAI through agentgateway works`.
4. Нажмите **Send**.
{{% /tab %}}
{{< /tabs >}}

Примеры успешных запросов на площадке:

{{< tabs >}}
{{% tab name="OpenAI" %}}
{{< reuse-image src="img/ui-llm-playground.png" srcDark="img/ui-llm-playground-dark.png" >}}
{{% /tab %}}
{{% tab name="Anthropic" %}}
{{< reuse-image src="img/ui-llm-playground-anthropic.png" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /steps %}}
