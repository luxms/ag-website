---
title: GitHub Copilot
weight: 20
icon: /integrations/providers/bw/copilot.svg
description: Направляйте трафик LLM из agentgateway к моделям, доступным через GitHub Copilot.
---

Настройте GitHub Copilot как провайдера LLM в agentgateway.

> [!NOTE]
> Эта страница описывает отправку запросов в GitHub Copilot API. Об использовании agentgateway как конечной точки модели для расширения Copilot в VS Code см. [GitHub Copilot как клиент]({{< link-hextra path="/integrations/llm/clients/github-copilot/" >}}).

## Перед началом работы {#before-you-begin}

Подготовьте учётные данные GitHub Copilot, принимаемые Copilot API, для учётной записи с доступом к нужным моделям. Agentgateway не получает, не обменивает и не обновляет эти данные. Произвольный персональный токен доступа GitHub может не подойти.

По умолчанию agentgateway самостоятельно находит учётные данные в переменной окружения или файлах инструментов GitHub Copilot и GitHub CLI. Порядок поиска описан в разделе [Аутентификация бэкенда GitHub Copilot]({{< link-hextra path="/documentation/configuration/security/backend-authn/providers/copilot/" >}}). Чтобы указать учётные данные явно, задайте `params.apiKey`.

## Конфигурация {#configuration}

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: "*"
    provider: copilot
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Параметр | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления с входящими запросами. Когда клиент отправляет `"model": "<name>"`, запрос направляется этому провайдеру. Используйте `*` для любого имени модели. |
| `provider` | Провайдер LLM. Укажите строку `copilot`. Форма отображения `copilot: {}` недопустима в `llm.models`. |
| `params.model` | Необязательно. Если поле задано, эта модель используется для всех запросов. Иначе модель должна быть указана в запросе. |
| `params.apiKey` | Необязательно. Учётные данные вместо найденных agentgateway. Для ссылки на переменные окружения используйте синтаксис `$VAR_NAME`. |
| `params.baseUrl` | Необязательно. Переопределяет базовый URL провайдера. По умолчанию: `https://api.githubcopilot.com`. Agentgateway ищет учётные данные только для стандартного бэкенда, поэтому при переопределении задайте `params.apiKey`. |

Чтобы передать учётные данные из переменной окружения вместо автоматического поиска, задайте `params.apiKey`.

```yaml
llm:
  models:
  - name: "*"
    provider: copilot
    params:
      apiKey: "$GH_COPILOT_TOKEN"
```

Провайдер также задаёт протокольные заголовки, ожидаемые Copilot API, например `editor-version` и `x-initiator`. Полный список см. в разделе [Аутентификация бэкенда GitHub Copilot]({{< link-hextra path="/documentation/configuration/security/backend-authn/providers/copilot/#what-agentgateway-sends" >}}). Для настройки Copilot на маршруте вместо `llm.models` используйте способ `backendAuth: copilot`, описанный на той же странице.

## Пример запроса {#example-request}

После запуска agentgateway с конфигурацией из предыдущего раздела отправьте запрос Chat Completions к `/v1/chat/completions`. Используйте модель, доступную вашей учётной записи Copilot.

```bash
curl -X POST http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4.1",
    "messages": [{"role": "user", "content": "Hello from GitHub Copilot!"}]
  }'
```

Чтобы получить эмбеддинги, отправьте запрос к `/v1/embeddings` с моделью эмбеддингов Copilot, например `text-embedding-3-small`. Поле `input` принимает строку или массив строк. Перед отправкой запроса на конечную точку Copilot `/embeddings` agentgateway помещает строку в массив и добавляет в ответ отсутствующие поля OpenAI `object` и `model`.

```bash
curl -X POST http://localhost:4000/v1/embeddings \
  -H "Content-Type: application/json" \
  -d '{
    "input": "Hello from GitHub Copilot!",
    "model": "text-embedding-3-small"
  }'
```

Чтобы обрабатывать задачи классификации с моделью `microsoft-decision-1`, отправьте запрос [Decisions API]({{< link-hextra path="/documentation/llm/api-types/decisions/" >}}) к `/v1/decisions` или нативный запрос SystemOne к `/v1/systemone`. Agentgateway преобразует запросы и ответы между `/v1/decisions` и конечной точкой Copilot `/v1/systemone`, а запросы к `/v1/systemone` передаёт без изменений.

```bash
curl -X POST http://localhost:4000/v1/decisions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "microsoft-decision-1",
    "input": "I was charged twice for my subscription.",
    "questions": [
      {
        "name": "billing",
        "type": "predicate",
        "instructions": "Is this a billing issue?"
      }
    ]
  }'
```

```bash
curl -X POST http://localhost:4000/v1/systemone \
  -H "Content-Type: application/json" \
  -d '{
    "model": "microsoft-decision-1",
    "state": "I was charged twice for my subscription.",
    "questions": {
      "billing": {
        "type": "noul",
        "instructions": "Is this a billing issue?"
      }
    }
  }'
```

## Форматы запросов {#request-formats}

Модели Copilot принимают разные форматы API. Agentgateway выбирает отправляемый в Copilot формат по имени модели и преобразует запрос клиента, если тот использует другой формат.

| Имя модели | Форматы, отправляемые agentgateway |
|------------|---------------------------------|
| `claude-*` | Messages, передаваемый без изменений в `/v1/messages`, и Chat Completions. |
| `gpt-3*`, `gpt-4*`, `gemini-*` | Chat Completions. |
| `gpt-5.4`, `gpt-5-mini` | Chat Completions и Responses. |
| Другие `gpt-*`, `grok-*`, `mai-*` | Responses. |
| `microsoft-decision-*` | SystemOne, запросы отправляются на `/v1/systemone`. |
| `text-embedding-*` | Embeddings, запросы отправляются на `/embeddings`. |
| Любое другое имя | Chat Completions. |

Теги каталога моделей имеют приоритет над этими встроенными правилами.

Например, запрос Responses к `gpt-4.1` преобразуется в Chat Completions, запрос Decisions к `microsoft-decision-1` — в SystemOne, а запрос Messages к модели `claude-*` передаётся без преобразования. Запрос Chat Completions завершается ошибкой для моделей, принимающих только Responses, например `gpt-5`, а также для моделей `microsoft-decision-1` и `text-embedding-*`.

## Устранение неполадок {#troubleshoot}

| Симптом | Причина и решение |
|---------|----------------------|
| Запрос возвращает `500` с `backend authentication failed`. В журналах указано `Copilot token not found`. | Agentgateway не нашёл учётные данные. Задайте `GH_COPILOT_TOKEN`, выполните `gh auth login` или задайте `params.apiKey`. Конфигурация проходит `--validate-only`, поскольку поиск выполняется при каждом запросе. |
| Запрос возвращает `400` с `unsupported conversion: from Completions to provider copilot`. | Модель не принимает формат API запроса. Ошибка перечисляет поддерживаемые форматы. Отправьте запрос в одном из них. |
| GitHub отклоняет учётные данные. | Срок действия учётных данных истёк, Copilot API не принимает их или у учётной записи нет доступа к модели. Проверьте учётные данные и права учётной записи в GitHub. |
| Запросы к собственному `params.baseUrl` не содержат заголовка `Authorization`. | Agentgateway ищет учётные данные только для стандартного бэкенда. Задайте `params.apiKey`. |
