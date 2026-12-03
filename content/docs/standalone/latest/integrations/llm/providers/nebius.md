---
title: Nebius Token Factory
weight: 20
icon: /integrations/providers/bw/nebius.svg
description: Направляйте трафик LLM agentgateway к моделям, обслуживаемым Nebius Token Factory.
---

Настройте [Nebius Token Factory](https://tokenfactory.nebius.com/) как провайдер LLM в agentgateway. Провайдер `nebius` отправляет запросы Chat Completions и Embeddings в Nebius.

## Конфигурация {#configuration}

Добавить модель можно в веб-интерфейсе или в файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить модель в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие шаги. Создаётся та же модель, что и на вкладке **Файл конфигурации**.

1. Задайте ключ API в переменной окружения `NEBIUS_API_KEY`. При сохранении модели веб-интерфейс проверяет, что переменная задана.

   ```sh
   export NEBIUS_API_KEY='<your-api-key>'
   ```

2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Откройте **LLM** > **Models**, например по адресу [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
4. В списке **Provider** выберите **Nebius Token Factory**.
5. Оставьте значение `nebius/*` по умолчанию в поле **Incoming model match**.
6. В **Provider API key** выберите **Env var** и введите `NEBIUS_API_KEY`.
7. В **Outgoing model** оставьте **Strip nebius/**. Этот вариант удаляет префикс `nebius/` перед пересылкой запроса. Чтобы отправлять все запросы одной модели, выберите **Explicit** и введите имя модели. Этот вариант задаёт `params.model`.
8. Нажмите **Save model**.

{{< reuse "agw-docs/standalone/llm/providers/ui-add-model-notes.md" >}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "nebius/*"
    provider: nebius
    params:
      apiKey: "$NEBIUS_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("nebius/")
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Настройка | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления во входящих запросах. Когда клиент отправляет `"model": "<name>"`, запрос направляется этому провайдеру. Шаблон `nebius/*` соответствует любому имени модели, начинающемуся с `nebius/`. |
| `provider` | Провайдер LLM. Укажите `nebius`. |
| `params.model` | Необязательное поле. Если оно задано, модель используется для всех запросов. Иначе модель указывается в запросе. |
| `params.apiKey` | Ваш ключ API Nebius. Ссылка на переменную окружения задаётся в виде `$VAR_NAME`. |
| `params.baseUrl` | Необязательное поле. Переопределяет базовый URL провайдера. По умолчанию `https://api.tokenfactory.nebius.com/v1`. |
| `transformation.model` | Удаляет префикс `nebius/` перед пересылкой запроса, чтобы провайдер получил собственное имя модели. Имена Nebius включают поставщика, например `openai/gpt-oss-120b`. |
{{% /tab %}}
{{< /tabs >}}

## Примеры запросов {#example-requests}

После запуска agentgateway с конфигурацией из предыдущего раздела отправьте запрос в формате OpenAI к конечной точке `v1/chat/completions`:

```bash
curl -X POST http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "nebius/openai/gpt-oss-120b",
    "messages": [{"role": "user", "content": "Hello from Nebius!"}]
  }'
```

Чтобы получить эмбеддинги, отправьте запрос с моделью эмбеддингов Nebius к конечной точке `v1/embeddings`:

```bash
curl -X POST http://localhost:4000/v1/embeddings \
  -H "Content-Type: application/json" \
  -d '{
    "model": "nebius/Qwen/Qwen3-Embedding-8B",
    "input": "Hello from Nebius!"
  }'
```
