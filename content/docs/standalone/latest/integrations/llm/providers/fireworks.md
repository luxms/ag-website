---
title: Fireworks AI
weight: 20
icon: /integrations/providers/bw/fireworks.svg
description: Направляйте трафик LLM из agentgateway к моделям Fireworks AI.
---

Настройте Fireworks AI как провайдера LLM в agentgateway.

## Конфигурация {#configuration}

Добавьте модель через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить модель в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают ту же модель, что и вкладка **Файл конфигурации**.

1. Задайте ключ API в переменной окружения `FIREWORKS_API_KEY`. При сохранении модели веб-интерфейс проверяет наличие этой переменной.

   ```sh
   export FIREWORKS_API_KEY='<your-api-key>'
   ```

2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
4. В списке **Provider** выберите **Fireworks AI**.
5. Оставьте значение по умолчанию `fireworks/*` в поле **Incoming model match**.
6. В поле **Provider API key** выберите **Env var** и введите `FIREWORKS_API_KEY`.
7. В поле **Outgoing model** оставьте **Strip fireworks/**. Этот вариант удаляет префикс `fireworks/` перед отправкой запроса. Чтобы направлять все запросы к одной модели, выберите **Explicit** и введите имя модели. Этот вариант задаёт `params.model`.

   {{< reuse-image src="img/ui-llm-add-model-fireworks-prefix.png" srcDark="img/ui-llm-add-model-fireworks-prefix-dark.png" alt="Панель добавления модели с провайдером Fireworks AI, шаблоном fireworks/* для входящих запросов и ключом API из переменной окружения FIREWORKS_API_KEY" >}}

8. Нажмите **Save model**.

{{< reuse "agw-docs/standalone/llm/providers/ui-add-model-notes.md" >}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "fireworks/*"
    provider: fireworks
    params:
      apiKey: "$FIREWORKS_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("fireworks/")
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Параметр | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления с входящими запросами. Когда клиент отправляет `"model": "<name>"`, запрос направляется этому провайдеру. Шаблон `fireworks/*` соответствует любому имени с префиксом `fireworks/`. |
| `provider` | Провайдер LLM. Укажите `fireworks`. |
| `params.model` | Необязательно. Если поле задано, эта модель используется для всех запросов. Иначе модель должна быть указана в запросе. |
| `params.apiKey` | Ваш ключ API Fireworks. Для ссылки на переменные окружения используйте синтаксис `$VAR_NAME`. |
| `params.baseUrl` | Необязательно. Переопределяет базовый URL провайдера. По умолчанию: `https://api.fireworks.ai/inference/v1`. |
| `transformation.model` | Удаляет префикс `fireworks/` из имени модели перед отправкой запроса, чтобы провайдер получил собственное имя модели. |
{{% /tab %}}
{{< /tabs >}}

## Пример запроса {#example-request}

После запуска agentgateway с конфигурацией из предыдущего раздела отправьте совместимый с OpenAI запрос к конечной точке `v1/chat/completions`:

```bash
curl -X POST http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "fireworks/accounts/fireworks/models/llama-v3p1-70b-instruct",
    "messages": [{"role": "user", "content": "Hello from Fireworks!"}]
  }'
```
