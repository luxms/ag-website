---
title: TypeSafe
weight: 20
icon: /integrations/providers/bw/typesafe.svg
description: Направляйте трафик LLM из agentgateway в TypeSafe Jev с помощью встроенной преднастройки провайдера.
---

Используйте TypeSafe Jev как провайдера LLM в agentgateway. Преднастройка `typesafe` использует TypeSafe API и формат провайдера SystemOne для запросов OpenAI Decisions API.

Встроенный провайдер принимает только запросы OpenAI Decisions и TypeSafe SystemOne. Другие запросы к модели TypeSafe, например Chat Completions, Responses и Messages, завершаются ошибкой.

## Конфигурация {#configuration}

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: jev-latest
    visibility: internal
    provider: typesafe
    params:
      apiKey: "$TYPESAFE_API_KEY"
  virtualModels:
  - name: guardrail
    routing:
      weighted:
        targets:
        - model: jev-latest
          weight: 100
```

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

| Параметр | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления с входящими запросами или назначениями виртуальной модели. |
| `visibility` | Задайте `internal`, если клиенты не должны вызывать модель TypeSafe напрямую. |
| `provider` | Провайдер LLM. Укажите `typesafe`. |
| `params.apiKey` | Ключ API TypeSafe. Для ссылки на переменные окружения используйте синтаксис `$VAR_NAME`. |
| `params.baseUrl` | Необязательно. Переопределяет базовый URL провайдера. По умолчанию используется `https://api.typesafe.ai/v1`. |
| `virtualModels[].routing.weighted.targets[].model` | Модель TypeSafe, на которую ссылается виртуальная модель. |

## Дальнейшие действия {#next-steps}

После запуска agentgateway с конфигурацией из раздела «Конфигурация» отправляйте запросы OpenAI Decisions API виртуальной модели. Настроенный провайдер TypeSafe преобразует запросы в нативный API `/v1/systemone` перед отправкой в TypeSafe. Полный процесс защитных проверок с этим провайдером описан в разделе [Jev]({{< link-hextra path="/integrations/llm/guardrails/jev/" >}}).
