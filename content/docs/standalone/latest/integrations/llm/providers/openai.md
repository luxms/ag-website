---
title: OpenAI
weight: 10
icon: /integrations/providers/bw/openai.svg
description: Направляйте трафик LLM из agentgateway к моделям GPT от OpenAI.
---

Настройте OpenAI как провайдера LLM в agentgateway.

## Конфигурация {#configuration}

Добавьте модель через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить модель в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают ту же модель, что и вкладка **Файл конфигурации**.

1. Задайте ключ API в переменной окружения `OPENAI_API_KEY`. При сохранении модели веб-интерфейс проверяет наличие этой переменной.

   ```sh
   export OPENAI_API_KEY='<your-api-key>'
   ```

2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
4. В списке **Provider** выберите **OpenAI**.
5. Оставьте значение по умолчанию `openai/*` в поле **Incoming model match**.
6. В поле **Provider API key** выберите **Env var** и введите `OPENAI_API_KEY`.
7. В поле **Outgoing model** оставьте **Strip openai/**. Этот вариант удаляет префикс `openai/` перед отправкой запроса. Чтобы направлять все запросы к одной модели, выберите **Explicit** и введите имя модели. Этот вариант задаёт `params.model`.

   {{< reuse-image src="img/ui-llm-add-model-openai-prefix.png" srcDark="img/ui-llm-add-model-openai-prefix-dark.png" alt="Панель добавления модели с провайдером OpenAI, шаблоном openai/* для входящих запросов и ключом API из переменной окружения OPENAI_API_KEY" >}}

8. Нажмите **Save model**.

Веб-интерфейс записывает провайдера как `openai`, а не `openAI`. Agentgateway принимает оба значения.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "openai/*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("openai/")
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Параметр | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления с входящими запросами. Когда клиент отправляет `"model": "<name>"`, запрос направляется этому провайдеру. Шаблон `openai/*` соответствует любому имени с префиксом `openai/`. |
| `provider` | Провайдер LLM. Для моделей OpenAI укажите `openAI`. |
| `params.model` | Конкретная модель OpenAI. Если поле задано, эта модель используется для всех запросов. Иначе модель должна быть указана в запросе. |
| `params.apiKey` | Ключ API OpenAI для аутентификации. Для ссылки на переменные окружения используйте синтаксис `$VAR_NAME`. |
| `transformation.model` | Удаляет префикс `openai/` из имени модели перед отправкой запроса, чтобы провайдер получил собственное имя модели. |
{{% /tab %}}
{{< /tabs >}}

Отправляйте запросы Decisions API к `/v1/decisions`. Если ответы содержат поля использования OpenAI, телеметрия LLM фиксирует модель и использование токенов. Защитные проверки к этим запросам не применяются.

Поддерживаемые провайдеры, конфигурация и примеры описаны в разделе [Decisions]({{< link-hextra path="/documentation/llm/api-types/decisions/" >}}).

> [!NOTE]
> Для расширенных сценариев маршрутизации по пути или с собственными конечными точками используйте формат конфигурации `gateways` и `routes`. Подробнее см. [Руководство по конфигурации на основе маршрутов]({{< link-hextra path="/documentation/llm/configuration-modes/" >}}).

> [!NOTE]
> О подключении Codex к agentgateway см. [Интеграция Codex]({{< link-hextra path="/integrations/llm/clients/codex" >}}).
