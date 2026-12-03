---
title: Vertex AI
weight: 15
icon: /integrations/providers/bw/vertex.svg
description: Направляйте трафик LLM из agentgateway к моделям Google Cloud Vertex AI.
---

Настройте Google Cloud Vertex AI как провайдера LLM в agentgateway.

## Аутентификация {#authentication}

Перед использованием Vertex AI как провайдера LLM пройдите аутентификацию через [Application Default Credentials](https://docs.cloud.google.com/docs/authentication/application-default-credentials) Google Cloud. Выберите один из трёх способов:

- `GOOGLE_APPLICATION_CREDENTIALS`
- `application_default_credentials.json`
- Сервер метаданных

## Конфигурация {#configuration}

Добавьте модель через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить модель в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают ту же модель, что и вкладка **Файл конфигурации**.

1. Настройте GCP Application Default Credentials (ADC) в терминале, где запускаете agentgateway.
2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
4. В списке **Provider** выберите **Gemini Enterprise (GCP Vertex)**.
5. В поле **Incoming model match** замените значение по умолчанию `vertex/*` на `gemini-2.5-flash`.
6. Оставьте **ADC** в поле **Google credentials**. Для использования файла ключа сервисной учётной записи выберите **File** и введите путь к нему.
7. Введите `my-project-id` в поле **Vertex project**.
8. В поле **Vertex region** введите или выберите `us-west2`. Если оставить поле пустым, Vertex использует `global`.
9. В поле **Outgoing model** выберите **Explicit** и введите `google/gemini-2.5-flash-lite-preview-06-17`.

   {{< reuse-image src="img/ui-llm-add-model-vertex-explicit.png" srcDark="img/ui-llm-add-model-vertex-explicit-dark.png" alt="Панель добавления модели с провайдером Gemini Enterprise (GCP Vertex), входным именем gemini-2.5-flash, учётными данными ADC, проектом my-project-id, регионом us-west2 и явно заданной исходящей моделью google/gemini-2.5-flash-lite-preview-06-17" >}}

10. Нажмите **Save model**.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: gemini-2.5-flash
    provider: vertex
    params:
      model: google/gemini-2.5-flash-lite-preview-06-17
      vertexProject: my-project-id
      vertexRegion: us-west2
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Параметр | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления с входящими запросами. Когда клиент отправляет `"model": "<name>"`, запрос направляется этому провайдеру. Используйте `*` для любого имени модели. |
| `provider` | Провайдер LLM. Для Google Cloud Vertex AI укажите `vertex`. |
| `params.model` | Конкретная модель Vertex AI. Если поле задано, эта модель используется для всех запросов. Иначе модель должна быть указана в запросе. |
| `params.vertexProject` | Идентификатор проекта Google Cloud. |
| `params.vertexRegion` | Регион Google Cloud. Если не задан, используется `global`. |
| `auth.gcp` | Конфигурация аутентификации Google Cloud. По умолчанию используются Application Default Credentials (ADC). |
{{% /tab %}}
{{< /tabs >}}

{{< reuse "agw-docs/snippets/gemini-reasoning-effort.md" >}}

## Передача содержимого файла по URI {#send-file-content-by-uri}

В запросе Chat Completions, совместимом с OpenAI, можно указать URI `gs://`, `http://` или `https://` в `file_data` или `file_id` элемента содержимого `file`. Запрос к Vertex AI использует `fileData`.

Для подписанных URL HTTP(S) MIME-тип определяется по расширению перед строкой параметров или фрагментом. Если у URI нет распознаваемого расширения, задайте `filename`, `mime_type` или `content_type` в объекте файла.

```json
{
  "model": "gemini-2.5-flash",
  "messages": [
    {
      "role": "user",
      "content": [
        { "type": "text", "text": "Compare these documents." },
        {
          "type": "file",
          "file": {
            "file_id": "https://storage.googleapis.com/my-bucket/report.pdf?X-Goog-Algorithm=GOOG4-RSA-SHA256&X-Goog-Signature=abc"
          }
        },
        {
          "type": "file",
          "file": {
            "filename": "summary.pdf",
            "file_data": "https://example.com/download/123"
          }
        }
      ]
    }
  ]
}
```

## Отправка изображений и файлов в запросах Responses {#responses-images-files}

Для моделей Vertex AI, кроме Claude, agentgateway преобразует запрос OpenAI Responses в Chat Completions. Vertex AI не поддерживает часть `file` в Chat Completions, поэтому изображения и файлы передаются как части `image_url`.

- Для части `input_image` необходимо задать `image_url`. Vertex AI не принимает детализацию изображения `original`, поэтому при преобразовании `detail: "original"` меняется на `high`.
- В части `input_file` передайте файл как URL данных base64, например `data:application/pdf;base64,<base64>`, в поле `file_data` или `file_url`. Поле `filename` не передаётся.

Преобразование отклоняет файлы только с `file_id`, значения `file_data`, отличные от URL данных, и удалённые URL в `file_url`. Оно также отклоняет изображение или файл в сообщении системной роли, разработчика или ассистента. Для отправки файла по URI `gs://` или HTTPS используйте запрос Chat Completions. См. [«Отправка файла по URI»](#send-file-content-by-uri).

## Использование структурированного вывода {#structured-outputs}

{{< reuse "agw-docs/snippets/gemini-structured-outputs.md" >}}

```sh
curl "localhost:4000/v1/chat/completions" -H content-type:application/json -d '{
  "model": "gemini-2.5-flash",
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

## Фильтрация заголовков Anthropic beta {#anthropic-beta-headers}

Vertex AI отклоняет запрос Claude, если заголовок `anthropic-beta` содержит неподдерживаемое значение. Клиенты вроде Claude Code отправляют несколько таких значений. Когда запрос `/v1/messages` или `/v1/messages/count_tokens` доходит до модели Claude в Vertex AI, agentgateway удаляет значения `anthropic-beta`, отсутствующие во встроенном списке разрешений. В списке есть бета-значения, принимаемые Vertex AI, например `context-1m-2025-08-07` и `interleaved-thinking-2025-05-14`.

Чтобы изменить список разрешений, перед запуском agentgateway задайте переменной окружения `AGENTGATEWAY_VERTEX_ANTHROPIC_BETA_HEADERS` список бета-значений через запятую. Он заменяет встроенный список. Добавьте значение `default`, если нужно сохранить встроенный список и дополнить его. Следующий пример сохраняет встроенный список и добавляет одно бета-значение.

```sh
export AGENTGATEWAY_VERTEX_ANTHROPIC_BETA_HEADERS="default,my-new-beta-2026-12-01"
agentgateway -f config.yaml
```

С этой настройкой запрос с `anthropic-beta: my-new-beta-2026-12-01,context-1m-2025-08-07,unsupported-beta` доходит до Vertex AI с заголовком `anthropic-beta: my-new-beta-2026-12-01,context-1m-2025-08-07`.
