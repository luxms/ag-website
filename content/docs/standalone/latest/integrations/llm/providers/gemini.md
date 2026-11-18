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
