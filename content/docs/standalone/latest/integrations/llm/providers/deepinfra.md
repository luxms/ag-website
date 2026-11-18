---
title: DeepInfra
weight: 20
icon: /integrations/providers/bw/deepinfra.svg
description: Направляйте трафик LLM из agentgateway к моделям DeepInfra.
---

Настройте DeepInfra как провайдера LLM в agentgateway.

## Конфигурация {#configuration}

Добавьте модель через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить модель в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают ту же модель, что и вкладка **Файл конфигурации**.

1. Задайте ключ API в переменной окружения `DEEPINFRA_API_KEY`. При сохранении модели веб-интерфейс проверяет наличие этой переменной.

   ```sh
   export DEEPINFRA_API_KEY='<your-api-key>'
   ```

2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
4. В списке **Provider** выберите **DeepInfra**.
5. Оставьте значение по умолчанию `deepinfra/*` в поле **Incoming model match**.
6. В поле **Provider API key** выберите **Env var** и введите `DEEPINFRA_API_KEY`.
7. В поле **Outgoing model** оставьте **Strip deepinfra/**. Этот вариант удаляет префикс `deepinfra/` перед отправкой запроса. Чтобы направлять все запросы к одной модели, выберите **Explicit** и введите имя модели. Этот вариант задаёт `params.model`.

   {{< reuse-image src="img/ui-llm-add-model-deepinfra-prefix.png" srcDark="img/ui-llm-add-model-deepinfra-prefix-dark.png" alt="Панель добавления модели с провайдером DeepInfra, шаблоном deepinfra/* для входящих запросов и ключом API из переменной окружения DEEPINFRA_API_KEY" >}}

8. Нажмите **Save model**.

{{< reuse "agw-docs/standalone/llm/providers/ui-add-model-notes.md" >}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "deepinfra/*"
    provider: deepinfra
    params:
      apiKey: "$DEEPINFRA_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("deepinfra/")
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Параметр | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления с входящими запросами. Когда клиент отправляет `"model": "<name>"`, запрос направляется этому провайдеру. Шаблон `deepinfra/*` соответствует любому имени с префиксом `deepinfra/`. |
| `provider` | Провайдер LLM. Укажите `deepinfra`. |
| `params.model` | Необязательно. Если поле задано, эта модель используется для всех запросов. Иначе модель должна быть указана в запросе. |
| `params.apiKey` | Ваш ключ API DeepInfra. Для ссылки на переменные окружения используйте синтаксис `$VAR_NAME`. |
| `params.baseUrl` | Необязательно. Переопределяет базовый URL провайдера. По умолчанию: `https://api.deepinfra.com/v1/openai`. |
| `transformation.model` | Удаляет префикс `deepinfra/` из имени модели перед отправкой запроса, чтобы провайдер получил собственное имя модели. |
{{% /tab %}}
{{< /tabs >}}

## Пример запроса {#example-request}

После запуска agentgateway с конфигурацией из предыдущего раздела отправьте совместимый с OpenAI запрос к конечной точке `v1/chat/completions`:

```bash
curl -X POST http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "deepinfra/meta-llama/Llama-3.3-70B-Instruct-Turbo",
    "messages": [{"role": "user", "content": "Hello from DeepInfra!"}]
  }'
```
