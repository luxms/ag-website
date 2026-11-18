---
title: Политики ИИ (LLM)
weight: 19
description: "Настройте политики для управления поведением моделей ИИ и обработкой промптов."
---

Применяется к: {{< badge content="Бэкенд" path="/documentation/configuration/backends/">}} (только бэкенды ИИ)

Agentgateway предоставляет несколько политик для управления поведением модели ИИ (LLM).
Подробнее о подключении к провайдерам LLM см. в разделе [Использование LLM]({{< link-hextra path="/documentation/llm" >}}).

|Политика| Описание                                                                                            |
|---|----------------------------------------------------------------------------------------------------|
|`defaults`| Задаёт значения параметров запроса по умолчанию, например `temperature: 0.7`.             |
|`overrides`| Задаёт переопределяющие значения параметров запроса.                                             |
|`prompts`| Добавляет дополнительные промпты в начало или конец запросов.                                                  |
|`routes`| Управляет типом запроса LLM: OpenAI Completions, OpenAI Decisions, Anthropic Messages или Embeddings. |
|`promptGuard`| Авторизует запросы на основе их промптов.                                                         |
|`modelAliases`| Задаёт псевдонимы имён моделей.                                                                 |
|`promptCaching`| Автоматически добавляет маркеры кэширования промпта в запросы. См. [Кэширование промптов](#prompt-caching).          |

## Кэширование промптов {#prompt-caching}

Политика `promptCaching` добавляет в запросы маркеры кэширования, чтобы провайдер мог повторно использовать закэшированный префикс промпта. Она работает с Anthropic, моделями Claude на Vertex AI, а также Claude 3 и новее и моделями Nova на Amazon Bedrock.

Задайте `promptCaching` для модели в `llm.models` или в блоке `policies.ai` маршрута либо бэкенда ИИ.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "anthropic/*"
    provider: anthropic
    params:
      apiKey: "$ANTHROPIC_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("anthropic/")
    promptCaching:
      cacheTools: true
```

`promptCaching: {}` использует значения по умолчанию: `cacheSystem: true`, `cacheMessages: true`, `cacheTools: false` и `minTokens: 1024`.

- `cacheSystem` помечает системный промпт. `cacheMessages` помечает последнее сообщение перед текущей репликой. Для смещения маркера дальше назад задайте `cacheMessageOffset`. `cacheTools` помечает последнее определение инструмента.
- `minTokens` действует только для системного промпта. Agentgateway оценивает число токенов как число слов, умноженное на 1,3.
- Если запрос уже содержит маркеры кэширования промпта, политика не добавляет новые.
- Для моделей Bedrock Nova политика игнорирует `cacheTools`: Nova не поддерживает точки кэширования в определениях инструментов.

## Порядок определения модели {#llm-model-resolution-standalone}

Модель, передаваемая провайдеру, определяется до выбора его маршрутов, форматов запроса, подсчёта токенов и преобразования ответа. Исходно берётся модель клиентского запроса. Если задано поле `model` провайдера, например `provider.openAI.model`, его значение заменяет исходное. Затем применяются `defaults`, `overrides` и `transformations`, после них — `modelAliases`. Итоговая модель определяет особенности работы провайдера, например маршрутизацию Claude в Azure Foundry, выбор конечной точки Bedrock или пути Vertex Gemini.

После определения запрос должен содержать модель. Если клиент не передал `model`, задайте поле `model` провайдера или добавьте модель через политику `defaults`, `overrides` либо `transformations`.

> [!NOTE]
> Этот порядок относится к бэкендам ИИ. В упрощённой конфигурации `llm.models` запрос обязан содержать `model`: agentgateway использует его для выбора модели. Запрос без `model` завершается статусом `400` и кодом `missing_model`, даже если у модели задано `params.model`.
