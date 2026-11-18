---
title: Perplexity
weight: 20
icon: /integrations/providers/bw/perplexity.svg
description: Направляйте трафик LLM из agentgateway к моделям, доступным через Perplexity.
---

Настройте Perplexity как провайдера LLM в agentgateway.

> [!NOTE]
> Отправляйте запросы к `/v1/responses` или `/v1/messages`. Запросы Messages преобразуются в OpenAI Responses — единственный формат, отправляемый провайдером `perplexity` в Perplexity. Запросы к `/v1/chat/completions` завершаются ошибкой. Для отправки Chat Completions в Perplexity используйте [собственного провайдера]({{< link-hextra path="/integrations/llm/providers/custom/" >}}) с форматом `completions` и `baseUrl: https://api.perplexity.ai/v1`.

## Конфигурация {#configuration}

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: "*"
    provider: perplexity
    params:
      apiKey: "$PERPLEXITY_API_KEY"
```

{{% reuse "agw-docs/snippets/review-table.md" %}}

| Параметр | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления с входящими запросами. Когда клиент отправляет `"model": "<name>"`, запрос направляется этому провайдеру. Используйте `*` для любого имени модели. |
| `provider` | Провайдер LLM. Укажите `perplexity`. |
| `params.model` | Необязательно. Если поле задано, эта модель используется для всех запросов. Иначе модель должна быть указана в запросе. |
| `params.apiKey` | Ваш ключ API Perplexity. Для ссылки на переменные окружения используйте синтаксис `$VAR_NAME`. |
| `params.baseUrl` | Необязательно. Переопределяет базовый URL провайдера. По умолчанию: `https://api.perplexity.ai/v1`. |

## Пример запроса {#example-request}

После запуска agentgateway с конфигурацией Perplexity отправьте запрос OpenAI Responses к конечной точке `/v1/responses`:

```bash
curl -X POST http://localhost:4000/v1/responses \
  -H "Content-Type: application/json" \
  -d '{
    "model": "perplexity/sonar",
    "input": "Hello from Perplexity!"
  }'
```
