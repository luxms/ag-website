---
title: Gemini
weight: 15
icon: /integrations/providers/bw/gemini.svg
description: Направляйте трафик LLM из agentgateway к моделям Google Gemini.
---

Настройте Google Gemini как провайдера LLM в agentgateway.

## Конфигурация {#configuration}

Добавьте модель через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить модель в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают ту же модель, что и вкладка **Файл конфигурации**.

1. Задайте ключ API в переменной окружения `GEMINI_API_KEY`. При сохранении модели веб-интерфейс проверяет наличие этой переменной.

   ```sh
   export GEMINI_API_KEY='<your-api-key>'
   ```

2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
4. В списке **Provider** выберите **Gemini**.
5. Оставьте значение по умолчанию `gemini/*` в поле **Incoming model match**.
6. В поле **Provider API key** выберите **Env var** и введите `GEMINI_API_KEY`.
7. В поле **Outgoing model** оставьте **Strip gemini/**. Этот вариант удаляет префикс `gemini/` перед отправкой запроса. Чтобы направлять все запросы к одной модели, выберите **Explicit** и введите имя модели. Этот вариант задаёт `params.model`.

   {{< reuse-image src="img/ui-llm-add-model-gemini-prefix.png" srcDark="img/ui-llm-add-model-gemini-prefix-dark.png" alt="Панель добавления модели с провайдером Gemini, шаблоном gemini/* для входящих запросов и ключом API из переменной окружения GEMINI_API_KEY" >}}

8. Нажмите **Save model**.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "gemini/*"
    provider: gemini
    params:
      apiKey: "$GEMINI_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("gemini/")
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Параметр | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления с входящими запросами. Когда клиент отправляет `"model": "<name>"`, запрос направляется этому провайдеру. Шаблон `gemini/*` соответствует любому имени с префиксом `gemini/`. |
| `provider` | Провайдер LLM. Для моделей Google Gemini укажите `gemini`. |
| `params.model` | Конкретная модель Gemini. Если поле задано, эта модель используется для всех запросов. Иначе модель должна быть указана в запросе. |
| `params.apiKey` | Ключ API Gemini для аутентификации. Для ссылки на переменные окружения используйте синтаксис `$VAR_NAME`. |
| `transformation.model` | Удаляет префикс `gemini/` из имени модели перед отправкой запроса, чтобы провайдер получил собственное имя модели. |
{{% /tab %}}
{{< /tabs >}}

{{< reuse "agw-docs/snippets/gemini-reasoning-effort.md" >}}

Для моделей Gemma 4 варианты `none`, `minimal` и `low` используют `thinkingLevel: "minimal"`, а `medium`, `high`, `xhigh` и `max` — `thinkingLevel: "high"`.

## Использование Decisions и SystemOne {#decisions}

Модели Gemini для задач классификации, например `gemini-decision-1`, могут отвечать на запросы OpenAI Decisions (`/v1/decisions`) и TypeSafe SystemOne (`/v1/systemone`). Agentgateway преобразует оба формата в Gemini Decisions API (`/v1beta/decisions`) и возвращает ответы в формате клиента. Преобразование выполняется в пределах возможностей форматов.

В конфигурации `llm` оба пути сопоставляются автоматически. Добавьте запись для модели классификации.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: gemini-decision-1
    provider: gemini
    params:
      apiKey: "$GEMINI_API_KEY"
```

Отправьте запрос Decisions.

```sh
curl "localhost:4000/v1/decisions" -H content-type:application/json -d '{
  "model": "gemini-decision-1",
  "input": [{"role": "user", "content": [{"type": "input_text", "text": "The package was left in the rain and the box is soaked through."}]}],
  "questions": [{"type": "predicate", "name": "visible_damage", "instructions": "Does the customer report visible damage to the package?"}]
}' | jq
```

Пример вывода:

```json
{
  "model": "gemini-decision-1",
  "answers": [
    {"type": "predicate", "name": "visible_damage", "probability": 0.64}
  ],
  "usage": {"input_tokens": 156, "output_tokens": 0, "total_tokens": 156, ...}
}
```

Поддерживаемое содержимое запросов описано в разделе [«Decisions»]({{< link-hextra path="/documentation/llm/api-types/decisions/#supported-providers" >}}).

## Использование структурированного вывода {#structured-outputs}

{{< reuse "agw-docs/snippets/gemini-structured-outputs.md" >}}

```sh
curl "localhost:4000/v1/chat/completions" -H content-type:application/json -d '{
  "model": "gemini/gemini-2.5-flash",
  "messages": [
    {
      "role": "user",
      "content": "Return one calendar event for tomorrow."
    }
  ],
  "response_format": {
    "type": "json_schema",
    "json_schema": {
      "name": "calendar_event",
      "strict": true,
      "schema": {
        "$defs": {
          "CalendarEvent": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
              "name": { "type": "string" },
              "date": { "type": "string" }
            },
            "required": ["name", "date"]
          }
        },
        "type": "object",
        "additionalProperties": false,
        "properties": {
          "event": { "$ref": "#/$defs/CalendarEvent" }
        },
        "required": ["event"]
      }
    }
  }
}' | jq
```

Пример вывода. Поле `content` содержит строку JSON, соответствующую схеме:

```json
{
  "model": "gemini-2.5-flash",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "{\"event\":{\"name\":\"Team sync\",\"date\":\"2026-11-25\"}}"
      },
      "finish_reason": "stop"
    }
  ],
  ...
}
```

## Отправка изображений и файлов в запросах Responses {#responses-images-files}

Для Gemini agentgateway преобразует запрос OpenAI Responses в Chat Completions. Gemini не поддерживает часть `file` в Chat Completions, поэтому изображения и файлы передаются как части `image_url`.

- Для части `input_image` необходимо задать `image_url`.
- В части `input_file` передайте файл как URL данных base64, например `data:application/pdf;base64,<base64>`, в поле `file_data` или `file_url`. Поле `filename` не передаётся.

Преобразование отклоняет файлы только с `file_id`, значения `file_data`, отличные от URL данных, и удалённые URL в `file_url`. Оно также отклоняет изображение или файл в сообщении системной роли, разработчика или ассистента.
