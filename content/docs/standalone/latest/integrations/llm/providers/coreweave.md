---
title: CoreWeave Serverless Inference
weight: 20
icon: /integrations/providers/bw/coreweave.svg
description: Направляйте трафик LLM agentgateway к открытым моделям и пользовательским адаптерам LoRA в CoreWeave Serverless Inference.
---

Настройте [CoreWeave Serverless Inference](https://docs.coreweave.com/products/inference/serverless) как провайдер LLM в agentgateway. Провайдер `coreweave` отправляет запросы Chat Completions в API CoreWeave Serverless Inference по адресу `https://api.inference.wandb.ai/v1`.

CoreWeave Serverless Inference обслуживает открытые модели из [списка моделей CoreWeave](https://docs.coreweave.com/products/inference/serverless/models) и пользовательские адаптеры LoRA, загруженные в вашу команду CoreWeave. Имена моделей используют формат Hugging Face `<vendor>/<model>`, например `meta-llama/Llama-3.1-8B-Instruct`. У адаптеров LoRA именем модели служит URI `wandb-artifact:///`. См. [«Подключение пользовательского адаптера LoRA»](#lora).

Перед отправкой в CoreWeave agentgateway преобразует запросы Messages и Responses в Chat Completions. В преобразуемых запросах Responses передавайте историю разговора в `input` на каждом шаге. Для запросов с изображениями используйте `/v1/chat/completions`, поскольку при преобразовании Responses изображения теряются.

## Перед началом {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Получите ключ API в [настройках CoreWeave](https://forge.coreweave.com/settings).

## Конфигурация {#configuration}

Добавить модель можно в веб-интерфейсе или в файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить модель в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие шаги.

1. Задайте ключ API в переменной окружения `COREWEAVE_API_KEY`. При сохранении модели веб-интерфейс проверяет, что переменная задана.

   ```sh
   export COREWEAVE_API_KEY='<your-api-key>'
   ```

2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Откройте **LLM** > **Models**, например по адресу [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
4. В списке **Provider** выберите **CoreWeave Serverless Inference**.
5. Оставьте значение `coreweave/*` по умолчанию в поле **Incoming model match**.
6. В **Provider API key** выберите **Env var** и введите `COREWEAVE_API_KEY`.
7. В **Outgoing model** оставьте **Strip coreweave/**. Этот вариант удаляет префикс `coreweave/` перед пересылкой запроса. Чтобы отправлять все запросы одной модели, выберите **Explicit** и введите имя модели. Этот вариант задаёт `params.model`.
8. Нажмите **Save model**.

{{< reuse "agw-docs/standalone/llm/providers/ui-add-model-notes.md" >}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "coreweave/*"
    provider: coreweave
    params:
      apiKey: "$COREWEAVE_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("coreweave/")
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Настройка | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления во входящих запросах. Когда клиент отправляет `"model": "<name>"`, запрос направляется этому провайдеру. Шаблон `coreweave/*` соответствует любому имени модели, начинающемуся с `coreweave/`. |
| `provider` | Провайдер LLM. Укажите `coreweave`. |
| `params.model` | Необязательное поле. Если оно задано, модель используется для всех запросов. Иначе модель указывается в запросе. |
| `params.apiKey` | Ваш ключ API CoreWeave. Ссылка на переменную окружения задаётся в виде `$VAR_NAME`. |
| `params.baseUrl` | Необязательное поле. Переопределяет базовый URL провайдера. По умолчанию `https://api.inference.wandb.ai/v1`. |
| `transformation.model` | Удаляет префикс `coreweave/` перед пересылкой запроса, чтобы провайдер получил собственное имя модели. Имена CoreWeave включают поставщика, например `meta-llama/Llama-3.1-8B-Instruct`. |
{{% /tab %}}
{{< /tabs >}}

## Пример запроса {#example-request}

После запуска agentgateway с конфигурацией из предыдущего раздела отправьте запрос в формате OpenAI к конечной точке `/v1/chat/completions`.

```bash
curl -X POST http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "coreweave/meta-llama/Llama-3.1-8B-Instruct",
    "messages": [{"role": "user", "content": "Hello from CoreWeave!"}]
  }'
```

## Привязка потребления к проекту Forge {#attribute-usage-to-a-forge-project}

По умолчанию CoreWeave относит потребление к проекту `inference` вашей команды по умолчанию. Чтобы отнести потребление к другому проекту, добавьте следующие параметры в запись модели и замените `my-team/my-project` на свою команду и проект Forge.

```yaml
requestHeaders:
  set:
    OpenAI-Project: my-team/my-project
```

## Подключение пользовательского адаптера LoRA {#lora}

CoreWeave Serverless Inference может обслуживать адаптер LoRA поверх поддерживаемой базовой модели. Загрузите адаптер в свою команду CoreWeave как артефакт `lora`. Затем передавайте URI артефакта в качестве имени модели. Agentgateway передаёт URI в CoreWeave без изменений, поэтому каждому адаптеру не нужна отдельная запись модели.

1. Обучите или экспортируйте адаптер LoRA в формате PEFT для базовой модели с поддержкой LoRA. Список базовых моделей и максимальный ранг LoRA для каждой модели см. в [документации по подключению своих адаптеров LoRA](https://docs.coreweave.com/products/inference/serverless/lora).

2. Загрузите адаптер как артефакт `lora`. В `wandb.base_model` укажите базовую модель, в `storage_region` — `coreweave-us`. Полный пример см. в [руководстве по созданию адаптера LoRA](https://docs.coreweave.com/products/inference/serverless/tutorials/creating-lora).

   ```python
   import wandb

   run = wandb.init(entity="my-team", project="my-project")

   artifact = wandb.Artifact(
       "my_lora",
       type="lora",
       metadata={"wandb.base_model": "meta-llama/Llama-3.1-8B-Instruct"},
       storage_region="coreweave-us",
   )
   artifact.add_dir("<path-to-lora-weights>")
   run.log_artifact(artifact)
   ```

3. Отправьте запрос с URI артефакта в качестве имени модели. Формат URI: `wandb-artifact:///<team>/<project>/<artifact-name>:<alias-or-version>`. Добавьте префикс `coreweave/`, чтобы запрос соответствовал модели `coreweave/*`.

   ```bash
   curl -X POST http://localhost:4000/v1/chat/completions \
     -H "Content-Type: application/json" \
     -d '{
       "model": "coreweave/wandb-artifact:///my-team/my-project/my_lora:latest",
       "messages": [{"role": "user", "content": "Say hello."}]
     }'
   ```

### Развёртывание новой версии адаптера {#roll-out-a-new-adapter-version}

Присвойте имя модели каждой закреплённой версии артефакта. В этом примере версия `v4` доступна как `support-agent`, а клиенты могут попробовать версию `v5` как `support-agent-preview`. Замените пути и версии артефактов на свои.

```yaml
llm:
  models:
  - name: support-agent
    provider: coreweave
    params:
      apiKey: "$COREWEAVE_API_KEY"
      model: "wandb-artifact:///my-team/my-project/my_lora:v4"
  - name: support-agent-preview
    provider: coreweave
    params:
      apiKey: "$COREWEAVE_API_KEY"
      model: "wandb-artifact:///my-team/my-project/my_lora:v5"
```

Получите оба имени запросом `GET /v1/models` и отправьте запрос Chat Completions с `"model": "support-agent-preview"`, чтобы проверить `v5`. Чтобы сделать её основной, укажите `v5` в `support-agent`. Чтобы вернуться к прежней версии, восстановите `v4`. Клиенты продолжают использовать `support-agent`.

Встроенный каталог моделей содержит цены базовых моделей CoreWeave. В нём нет URI артефактов LoRA, поэтому agentgateway не рассчитывает стоимость запросов к LoRA, если не добавить URI в пользовательский каталог моделей.

## Настройки ответа и кэширование префиксов {#response-settings}

Для запросов Chat Completions agentgateway передаёт [настройки ответа CoreWeave](https://docs.coreweave.com/products/inference/serverless/response-settings/json-mode), в том числе режим JSON и структурированный вывод (`response_format`), вызовы инструментов (`tools` и `tool_choice`) и потоковую передачу (`stream`). Для потоковых запросов agentgateway задаёт `stream_options.include_usage`, чтобы учитывать потребление токенов.

CoreWeave автоматически кэширует префиксы промптов для поддерживаемых моделей. Если ответ использует кэш, CoreWeave сообщает число кэшированных токенов в `usage.prompt_tokens_details.cached_tokens`. Agentgateway учитывает их как прочитанные из кэша и рассчитывает стоимость по цене чтения из кэша в каталоге моделей.

CoreWeave может использовать кэшированный префикс для любого запроса с тем же префиксом и значением `cache_salt`. Все запросы через agentgateway используют один и тот же ключ API CoreWeave. Чтобы разделить кэши клиентов, задайте `cache_salt` отдельно для каждого клиента. Используйте финальное преобразование, чтобы agentgateway задавал `cache_salt` после преобразования запросов Messages и Responses в Chat Completions. Преобразование до конвертации не сохраняет `cache_salt`.

В следующем примере `cache_salt` задаётся по утверждению `sub` из JWT клиента. Настройка аутентификации описана в разделе [«Аутентификация JWT»]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}). При использовании виртуальных ключей можно использовать `apiKey.user`.

```yaml
llm:
  models:
  - name: "coreweave/*"
    provider: coreweave
    params:
      apiKey: "$COREWEAVE_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("coreweave/")
    finalTransformation:
      cache_salt: '"tenant-" + jwt.sub'
```

## Использование пользовательского провайдера в прежних версиях {#custom-provider}

Версии agentgateway без встроенного провайдера `coreweave` могут подключаться к CoreWeave Serverless Inference через [пользовательского провайдера]({{< link-hextra path="/integrations/llm/providers/custom/" >}}). Объявите только формат `completions`: CoreWeave поддерживает только Chat Completions API.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "coreweave/*"
    provider:
      custom:
        formats:
        - type: completions
    params:
      apiKey: "$COREWEAVE_API_KEY"
      baseUrl: "https://api.inference.wandb.ai/v1"
    transformation:
      model: llmRequest.model.stripPrefix("coreweave/")
```
