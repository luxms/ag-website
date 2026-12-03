---
title: Многоуровневые защитные проверки
weight: 60
description: Объедините проверки промптов в цепочку, чтобы каждый запрос последовательно проходил все проверки для эшелонированной защиты.
---

Настройте несколько последовательных проверок промптов для эшелонированной защиты. Проверки выполняются в порядке их перечисления в конфигурации.

Общие проверки в `llm.policies.guardrails` применяются ко всем моделям. Для выбранной модели к ним добавляются проверки из `llm.models[].guardrails`. Итоговая политика объединяет общие базовые проверки и дополнительные проверки модели.

Пример конфигурации с общими проверками и проверками отдельных моделей:

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    guardrails:
      request:
      # Shared layer 1: Fast regex check for known patterns
      - regex:
          action: reject
          rules:
          - builtin: ssn
          - builtin: creditCard
          - builtin: email
        rejection:
          body: "Request contains PII and cannot be processed"
      response:
      - regex:
          action: mask
          rules:
          - builtin: ssn
          - builtin: creditCard
  models:
  - name: "*"
    provider: openAI
    params:
      model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
      apiKey: "$OPENAI_API_KEY"
    guardrails:
      request:
      # Model layer: OpenAI moderation for harmful content
      - openAIModeration:
          model: omni-moderation-latest
          policies:
            backendAuth:
              key: "$OPENAI_API_KEY"
        rejection:
          body: "Content blocked by moderation policy"
      # Model layer: Custom webhook for domain-specific checks
      - webhook:
          target:
            host: content-safety-webhook.example.com:8000
      response:
      - webhook:
          target:
            host: content-safety-webhook.example.com:8000
```

В этом примере общая политика обнаруживает очевидные персональные данные во всех моделях, а выбранная модель добавляет модерацию и проверки вебхуками. Маскирование ответов регулярными выражениями из общей политики также применяется к модели.
