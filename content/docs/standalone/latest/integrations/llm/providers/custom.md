---
title: Собственные провайдеры
weight: 99
description: Настройте agentgateway для провайдеров без встроенной поддержки, использующих формат API LLM.
aliases:
  - ../../../llm/providers/openai-compatible
  - ../../../documentation/llm/providers/openai-compatible
---

Эта страница предназначена для провайдеров, использующих формат API LLM, но не имеющих встроенной поддержки `provider:`. Для встроенных провайдеров, таких как [Baseten]({{< link-hextra path="/integrations/llm/providers/baseten/" >}}), [Cerebras]({{< link-hextra path="/integrations/llm/providers/cerebras/" >}}), [Cohere]({{< link-hextra path="/integrations/llm/providers/cohere/" >}}), [DeepInfra]({{< link-hextra path="/integrations/llm/providers/deepinfra/" >}}), [DeepSeek]({{< link-hextra path="/integrations/llm/providers/deepseek/" >}}), [Fireworks AI]({{< link-hextra path="/integrations/llm/providers/fireworks/" >}}), [GitHub Copilot]({{< link-hextra path="/integrations/llm/providers/copilot/" >}}), [Groq]({{< link-hextra path="/integrations/llm/providers/groq/" >}}), [Hugging Face]({{< link-hextra path="/integrations/llm/providers/huggingface/" >}}), [Meta]({{< link-hextra path="/integrations/llm/providers/meta/" >}}), [Mistral]({{< link-hextra path="/integrations/llm/providers/mistral/" >}}), [OpenRouter]({{< link-hextra path="/integrations/llm/providers/openrouter/" >}}), [Perplexity]({{< link-hextra path="/integrations/llm/providers/perplexity/" >}}), [Together AI]({{< link-hextra path="/integrations/llm/providers/togetherai/" >}}), [TypeSafe]({{< link-hextra path="/integrations/llm/providers/typesafe/" >}}), [xAI]({{< link-hextra path="/integrations/llm/providers/xai/" >}}), и [Ollama]({{< link-hextra path="/integrations/llm/providers/ollama/" >}}), используйте отдельные страницы провайдеров.

> [!NOTE]
> Многие провайдеры предоставляют конечные точки, совместимые с OpenAI или Anthropic. Их _можно_ использовать с `provider: openai`/`provider: anthropic` и собственным `baseUrl`, но предпочтителен `provider: custom`.
>
> Выбор провайдера конкретного поставщика может добавить специфичное для него поведение.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

Также подготовьте следующее.

- Ключ API выбранного провайдера, если вы не подключаетесь к локальной конечной точке, например vLLM или LM Studio.

## Настройка собственного провайдера {#configuring-a-custom-provider}

Для собственного провайдера укажите конечную точку API и список поддерживаемых форматов. Agentgateway автоматически сопоставляет входной формат с поддерживаемыми.

Список `formats` управляет преобразованием запросов. Преобразование Responses удаляет историю расширенных рассуждений без ошибки. Чтобы сохранять её между ходами, объявите `completions` без `responses`.

Объявляйте только форматы, поддерживаемые сервером бэкенда. Например, включайте `responses` только при поддержке `/v1/responses`, а `decisions` — только при поддержке `/v1/decisions`. Преобразования для каждой комбинации `formats` описаны в разделе [Преобразование форматов провайдеров]({{< link-hextra path="/documentation/llm/api-types/messages/#provider-format-conversion" >}}).

Используйте `systemOne` для бэкенда TypeSafe SystemOne с `/v1/systemone`. При `systemOne` запросы OpenAI Decisions с `/v1/decisions` направляются в `/v1/systemone` бэкенда, а его ответ преобразуется в Decisions. Преобразование работает и в обратном направлении: запросы SystemOne с `/v1/systemone` могут направляться бэкенду `decisions`. Если объявлены оба формата, agentgateway предпочитает `systemOne` для запросов SystemOne и `decisions` для Decisions.

Ошибка вроде `failed to parse Messages request` указывает тип маршрута, разбиравший клиентский запрос до преобразования для провайдера. Проверьте, что путь сопоставлен с ожидаемым типом маршрута, а тело соответствует его формату.

Учёт использования в преобразованном ответе следует формату API, вызванного клиентом. Ответы Messages используют соглашения Anthropic: `usage.input_tokens` исключает токены кэша промптов. Chat Completions и Responses используют соглашения OpenAI: основной входной счётчик включает токены кэша. Если совместимый с OpenAI ответ Gemini сообщает токены рассуждений отдельно от `usage.completion_tokens`, преобразованные ответы Messages и Responses включают в `usage.output_tokens` видимый вывод и токены рассуждений.

Список `formats` необязателен. Без него модель принимает только запросы по путям, передаваемым провайдеру без преобразования, например `/v1/ocr`, `/v1/images/generations` и `/v1/responses/compact`. Запрос API LLM отклоняется, поскольку для него нет целевого формата преобразования. Это относится, например, к запросам Chat Completions, Messages и SystemOne.

Следующий пример настраивает провайдера, предоставляющего Chat Completions API по стандартному пути.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить модель в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают ту же модель, что и вкладка **Файл конфигурации**.

1. Задайте ключ API в переменной окружения `PERPLEXITY_API_KEY`. При сохранении модели веб-интерфейс проверяет её наличие.

   ```sh
   export PERPLEXITY_API_KEY='<your-api-key>'
   ```

2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
4. В списке **Provider** выберите **Custom**.
5. Оставьте значение по умолчанию `custom/*` в поле **Incoming model match**.
6. В поле **Provider API key** выберите **Env var** и введите `PERPLEXITY_API_KEY`.
7. В разделе **Custom provider** введите `https://api.perplexity.ai` в поле **Base URL**.
8. В списке **Route formats** оставьте выбранным **Chat completions (/chat/completions)**. Выберите другие поддерживаемые бэкендом форматы и при необходимости переопределите для них путь.
9. В поле **Outgoing model** выберите **Explicit** и введите `llama-3.1-sonar-large-128k-online`.

   {{< reuse-image src="img/ui-llm-add-model-custom-perplexity.png" srcDark="img/ui-llm-add-model-custom-perplexity-dark.png" alt="Панель добавления модели с провайдером Custom, шаблоном custom/* для входящих запросов, ключом API из переменной PERPLEXITY_API_KEY и базовым URL https://api.perplexity.ai" >}}

10. Нажмите **Save model**.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
cat > /tmp/test-custom-provider.yaml << 'EOF'
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "custom/*"
    provider:
      custom:
        formats:
          # Indicate this provider supports the completions API. With no `path` specified, this defaults to <baseUrl>/chat/completions
          - type: completions
          # Indicate this provider supports the messages API, on a custom path /messages-api
          # - type: messages
          #   path: /messages-api
          # All possible APIs:
          # - type: embeddings
          # - type: responses
          # - type: realtime
          # - type: anthropicTokenCount
          # - type: generateContent
          # - type: geminiCountTokens
          # - type: rerank
          # - type: decisions
          # - type: systemOne
    params:
      apiKey: "$CUSTOM_PROVIDER_API_KEY"
      model: example-chat-model
      baseUrl: "https://api.example.com"
EOF
```
{{% /tab %}}
{{< /tabs >}}
