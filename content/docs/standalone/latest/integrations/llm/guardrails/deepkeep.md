---
title: DeepKeep
weight: 20
description: Используйте DeepKeep AI Firewall как внешний сервис защитных проверок через Guardrail Webhook API.
---

Чтобы использовать [DeepKeep](https://www.deepkeep.ai/) как внешний сервис защитных проверок, запустите [адаптер вебхуков DeepKeep для agentgateway](https://github.com/Deepkeepai/deepkeep-integrations/tree/main/integrations/agentgateway). Адаптер предоставляет стандартные пути Guardrail Webhook API, вызываемые agentgateway, и передаёт проверки конечным точкам модерации DeepKeep до и после обращения к модели.

## Запуск адаптера {#run}

Запустите адаптер с настройками подключения к DeepKeep для вашего окружения.

```sh
docker run --rm -p 8000:8000 \
  -e DEEPKEEP_BASE_URL=https://deepkeep.example \
  -e DEEPKEEP_API_KEY=dk_... \
  -e DEEPKEEP_MODEL=your-firewall-id \
  ghcr.io/deepkeepai/agentgateway-deepkeep-webhook:latest
```

## Настройка agentgateway {#configure}

Настройте agentgateway для отправки проверок запросов и ответов адаптеру.

```yaml
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
      apiKey: "$OPENAI_API_KEY"
    guardrails:
      request:
      - webhook:
          target:
            host: localhost:8000
      response:
      - webhook:
          target:
            host: localhost:8000
```

Адаптер сопоставляет действия DeepKeep `block`, `redact`, `modify` и `alert` с действиями Guardrail Webhook API, поддерживаемыми agentgateway.

## Дополнительная информация {#more-information}

- [Собственные вебхуки]({{< link-hextra path="/documentation/llm/prompt-guards/webhooks/" >}}) — контракт вебхука, тайм-аут и настройка `failureMode`.
- [Защита промптов]({{< link-hextra path="/documentation/llm/prompt-guards/overview/" >}}) — встроенные проверки, которые можно запускать вместе с вебхуком.
