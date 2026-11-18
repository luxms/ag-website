---
title: Преобразование запросов
weight: 55
description: Динамически вычисляйте и задавайте поля запросов LLM с помощью выражений CEL.
---

Преобразования запросов LLM позволяют динамически вычислять и задавать поля через выражения {{< gloss "CEL (Common Expression Language)" >}}Common Expression Language (CEL){{< /gloss >}}. Так можно ограничивать токены или условно менять параметры запросов без изменения кода клиента.

Выберите нужное поле по следующей таблице.

| Что изменить | Настройка | Руководство |
| -- | -- | -- |
| Поля тела запроса LLM по именам, отправленным клиентом | `transformation` | [Настройка преобразований запросов LLM](#configure-llm-request-transformations) |
| Поля тела запроса LLM по именам, получаемым провайдером после преобразования | `finalTransformation` | [Преобразование после конвертации для провайдера](#transform-requests-after-provider-conversion) |
| Заголовок в фиксированное значение | `requestHeaders`, не требует CEL | [Пример: заголовок рабочего пространства Anthropic]({{< link-hextra path="/integrations/llm/providers/anthropic/#use-claude-platform-on-aws" >}}) |
| Заголовок в значение, вычисляемое из входного запроса | `requestTransformation` | [Изменение HTTP-запроса к провайдеру](#llm-request-transformation) |
| Полный набор заголовков, всё тело или метаданные запроса | `requestTransformation` с `replace`, `body` или `metadata` | [Изменение HTTP-запроса к провайдеру](#llm-request-transformation) |

Подробнее о CEL см. в следующих источниках:

- [Справочник выражений CEL]({{< link-hextra path="/reference/cel/" >}})
- [Руководство cel.dev](https://cel.dev/tutorials/cel-get-started-tutorial)

> [!NOTE]
> Проверяйте выражения CEL на встроенной [площадке тестирования CEL]({{< link-hextra path="/reference/cel/playground/" >}}) веб-интерфейса agentgateway перед использованием в конфигурации.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

## Настройка преобразований запросов LLM {#configure-llm-request-transformations}

1. Настройте преобразование, ограничивающее `max_tokens` значением 10 независимо от запроса клиента. Используйте веб-интерфейс или файл конфигурации.

   {{< tabs >}}
   {{% tab name="Веб-интерфейс" %}}
   1. Запустите agentgateway с моделью без преобразований.

      ```sh
      cat <<'EOF' > config.yaml
      # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
      llm:
        models:
        - name: "*"
          provider: openAI
          params:
            apiKey: "$OPENAI_API_KEY"
      EOF
      agentgateway -f config.yaml
      ```

   2. Откройте **LLM** > **Models** в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models). Нажмите значок **Edit model** модели `*`.
   3. Раскройте **Advanced** > **Model policies** > **Transformation**.
   4. В разделе **LLM request fields** введите имя поля `max_tokens` и выражение CEL `min(llmRequest.max_tokens, 10)`, затем нажмите **Add**.

      {{< reuse-image src="img/ui-llm-model-transformation.png" srcDark="img/ui-llm-model-transformation-dark.png" alt="Панель редактирования модели с раскрытым Transformation и полем max_tokens, заданным выражением min(llmRequest.max_tokens, 10)" >}}

   5. Нажмите **Save model**.

   Веб-интерфейс записывает отображение `transformation`, показанное на вкладке **Файл конфигурации**. Возможность сохранения зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
   {{% /tab %}}
   {{% tab name="Файл конфигурации" %}}
   1. Создайте файл конфигурации с настройками преобразований LLM.
      ```yaml
      cat <<'EOF' > config.yaml
      # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
      llm:
        models:
        - name: "*"
          provider: openAI
          params:
            apiKey: "$OPENAI_API_KEY"
          transformation:
            max_tokens: "min(llmRequest.max_tokens, 10)"
      EOF
      ```

      | Параметр | Описание |
      | -- | -- |
      | `transformation` | Отображение имён полей запроса LLM в выражения CEL. Ключ задаёт изменяемое поле, значение — выражение для исходного запроса. Переменная `llmRequest` предоставляет исходное тело запроса LLM. |

      > [!NOTE]
      > Преобразования имеют приоритет над `overrides` того же поля. При ошибке вычисления поле незаметно удаляется из запроса.

   2. Запустите agentgateway.
      ```sh
      agentgateway -f config.yaml
      ```
   {{% /tab %}}
   {{< /tabs >}}

2. Отправьте запрос с `max_tokens` больше 1024. Преобразование ограничит его значением 10 перед отправкой провайдеру LLM.
   ```sh
   curl -s 'http://localhost:4000/v1/chat/completions' \
   --header 'Content-Type: application/json' \
   --data '{
     "model": "gpt-3.5-turbo",
     "max_tokens": 5000,
     "messages": [
       {
         "role": "user",
         "content": "Tell me a short story"
       }
     ]
   }' | jq .
   ```

   Пример вывода:
   ```console {hl_lines=[2]}
   {"model":"gpt-3.5-turbo-0125","usage":
   {"prompt_tokens":12,"completion_tokens":10,
   "total_tokens":22,"completion_tokens_details":
   {"reasoning_tokens":0,"audio_tokens":0,
   "accepted_prediction_tokens":0,
   "rejected_prediction_tokens":0},"prompt_tokens_details":
   {"cached_tokens":0,"audio_tokens":0}},"choices":
   [{"message":{"content":"Once upon a time, in a quaint
   village nestled","role":"assistant","refusal":null,
   "annotations":[]},"index":0,"logprobs":null,
   "finish_reason":"length"}],
   "id":"chatcmpl-DHyGUsdgf2P5FidTbZIZFxdVGRfpq",
   "object":"chat.completion","created":1773175606,
   "service_tier":"default","system_fingerprint":null}%
   ```

   Значение `completion_tokens` ответа отражает ограничение генерации в 10 токенов.

## Условное задание полей по заголовкам {#conditionally-set-fields-based-on-headers}

Используйте выражение CEL в поле модели `transformation`, чтобы динамически задавать `max_tokens` по идентичности вызывающей стороны из заголовка. В этом примере администраторам предоставляется больший лимит токенов, чем обычным пользователям.

Настройте преобразование через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Если agentgateway ещё не запущен, запустите его с конфигурацией шага 1 раздела [Настройка преобразований запросов LLM](#configure-llm-request-transformations).
2. Откройте **LLM** > **Models** и нажмите значок **Edit model** модели `*`.
3. Раскройте **Advanced** > **Model policies** > **Transformation**.
4. В разделе **LLM request fields** задайте поле `max_tokens`.
   * Если поле уже есть в списке, нажмите **Remove** рядом с ним.
   * Введите имя поля `max_tokens` и выражение CEL `request.headers['x-user-id'] == 'admin' ? 100 : 10`, затем нажмите **Add**.
5. Нажмите **Save model**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
cat <<'EOF' > config.yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
    transformation:
      max_tokens: "request.headers['x-user-id'] == 'admin' ? 100 : 10"
EOF
```

| Параметр | Описание |
| -- | -- |
| `transformation` | Отображение имён полей запроса LLM в выражения CEL. Ключ задаёт изменяемое поле, значение — выражение для исходного запроса. Используйте `request.headers` для входящих заголовков HTTP и `llmRequest` для исходного тела запроса LLM. |

Если agentgateway работает после предыдущего раздела, он автоматически перезагрузит `config.yaml` при сохранении. Иначе запустите agentgateway.

```sh
agentgateway -f config.yaml
```
{{% /tab %}}
{{< /tabs >}}

Отправьте запрос администратора и проверьте повышенный лимит токенов ответа.

```sh
curl -s http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "x-user-id: admin" \
  -d '{
    "model": "gpt-3.5-turbo",
    "messages": [{"role": "user", "content": "Tell me a story"}]
  }' | jq .
```

Отправьте запрос обычного пользователя и проверьте пониженный лимит ответа.

```sh
curl -s http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "x-user-id: alice" \
  -d '{
    "model": "gpt-3.5-turbo",
    "messages": [{"role": "user", "content": "Tell me a story"}]
  }' | jq .
```

Администратор получает до 100 токенов генерации, обычный пользователь — не более 10.

## Преобразование после конвертации для провайдера {#transform-requests-after-provider-conversion}

Поле `transformation` применяется до преобразования запроса в формат провайдера. При его задании нужно понимать преобразование; поля, добавляемые самой конвертацией, изменить нельзя.

Поле `finalTransformation` применяется после конвертации. Достаточно знать структуру целевого API.

Различие видно по именам полей. Когда клиент отправляет `max_tokens` провайдеру OpenAI, конвертация переименовывает его в `max_completion_tokens`, и провайдер получает следующее тело.

```json
{
  "model": "gpt-3.5-turbo",
  "max_completion_tokens": 5000,
  "messages": [{"role": "user", "content": "Tell me a short story"}]
}
```

Запись `transformation` должна изменять `max_tokens` — имя от клиента. Запись `finalTransformation` должна изменять `max_completion_tokens` — имя, получаемое провайдером.

1. Настройте финальное преобразование, ограничивающее преобразованное поле и удаляющее поле запроса провайдера. Выражение `min()` ограничивает `max_completion_tokens` значением 10. Выражение `fail("remove")` всегда завершается ошибкой, удаляя `reasoning_effort`. Настройте через веб-интерфейс или файл конфигурации.

   {{< tabs >}}
   {{% tab name="Веб-интерфейс" %}}
   1. Если agentgateway ещё не работает, запустите его с моделью без преобразований.

      ```sh
      cat <<'EOF' > config.yaml
      # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
      llm:
        models:
        - name: "*"
          provider: openAI
          params:
            apiKey: "$OPENAI_API_KEY"
      EOF
      agentgateway -f config.yaml
      ```

   2. Откройте **LLM** > **Models** и нажмите значок **Edit model** модели `*`.
   3. Раскройте **Advanced** > **Model policies**. Если в **Transformation** остались записи предыдущего раздела, нажмите **Remove** у каждой.
   4. Раскройте **Final transformation**. В **Provider request fields** добавьте следующие поля, вводя для каждого имя и выражение CEL и нажимая **Add**.
      * `max_completion_tokens`: `min(llmRequest.max_completion_tokens, 10)`
      * `reasoning_effort`: `fail("remove")`

      {{< reuse-image src="img/ui-llm-model-final-transformation.png" srcDark="img/ui-llm-model-final-transformation-dark.png" alt="Панель редактирования модели с раскрытым Final transformation и полями запроса провайдера max_completion_tokens и reasoning_effort" >}}

   5. Нажмите **Save model**.

   Веб-интерфейс записывает отображение `finalTransformation` с вкладки **Файл конфигурации**.
   {{% /tab %}}
   {{% tab name="Файл конфигурации" %}}
   1. Создайте файл конфигурации с финальным преобразованием.

      ```yaml
      cat <<'EOF' > config.yaml
      # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
      llm:
        models:
        - name: "*"
          provider: openAI
          params:
            apiKey: "$OPENAI_API_KEY"
          finalTransformation:
            max_completion_tokens: "min(llmRequest.max_completion_tokens, 10)"
            reasoning_effort: 'fail("remove")'
      EOF
      ```

      | Параметр | Описание |
      | -- | -- |
      | `finalTransformation` | Отображение имён полей запроса провайдера в выражения CEL. Ключ задаёт поле преобразованного запроса, значение — выражение CEL. Записи имеют приоритет над `overrides` того же поля. |

      > [!WARNING]
      > В выражении `finalTransformation` переменная `llmRequest` — **преобразованное** тело, а не исходный клиентский запрос. Чтение отсутствующего поля, например `llmRequest.max_tokens` у OpenAI, вызывает ошибку вычисления. Неудачное выражение удаляет целевое поле, поэтому опечатка незаметно удалит поле, которое вы хотели задать. Подробнее см. [Справочник CEL]({{< link-hextra path="/reference/cel/" >}}).

   2. Если agentgateway работает после предыдущего раздела, он автоматически перезагрузит `config.yaml` при сохранении. Иначе запустите agentgateway.

      ```sh
      agentgateway -f config.yaml
      ```
   {{% /tab %}}
   {{< /tabs >}}

2. Отправьте запрос с `max_tokens` и `reasoning_effort`. Конвертация переименует `max_tokens` в `max_completion_tokens`, затем преобразование ограничит его значением 10 и удалит `reasoning_effort`.

   ```sh
   curl -s 'http://localhost:4000/v1/chat/completions' \
   --header 'Content-Type: application/json' \
   --data '{
     "model": "gpt-3.5-turbo",
     "max_tokens": 5000,
     "reasoning_effort": "high",
     "messages": [
       {
         "role": "user",
         "content": "Tell me a short story"
       }
     ]
   }' | jq .
   ```

   Пример вывода:

   ```console {hl_lines=[2]}
   {"model":"gpt-3.5-turbo-0125","usage":
   {"prompt_tokens":12,"completion_tokens":10,
   "total_tokens":22},"choices":
   [{"message":{"content":"Once upon a time, in a quaint
   village nestled","role":"assistant"},"index":0,
   "finish_reason":"length"}],
   "id":"chatcmpl-DHyGUsdgf2P5FidTbZIZFxdVGRfpq",
   "object":"chat.completion","created":1773175606}%
   ```

   Значение `completion_tokens` отражает ограничение в 10 токенов, подтверждая применение преобразования к конвертированному запросу.

## Изменение HTTP-запроса к провайдеру {#llm-request-transformation}

Используйте `requestTransformation` для изменения HTTP-запроса провайдеру, например заголовков или метаданных. Для фиксированного значения заголовка используйте `requestHeaders` без CEL. Если оба задают один заголовок, отправляется значение `requestHeaders`, поскольку он выполняется после `requestTransformation`.

Выражения `requestTransformation` читают HTTP-запрос, например `request.headers`. Для разобранных тел JSON LLM доступны поля вроде `llmRequest.model`. Также доступно `llm.requestModel` — модель из входного URL или тела до переопределений провайдера. Для отдельных полей тела LLM используйте `transformation` или `finalTransformation`. Любое из них можно задать вместе с `requestTransformation` на одном провайдере или модели.

В веб-интерфейсе нет поля `requestTransformation`. В этом разделе используйте файл конфигурации.

1. Создайте конфигурацию выбора проекта OpenAI по заголовку клиента. Настройка провайдера по умолчанию задаёт `openai-project` на основе `x-team` и удаляет `x-team`, чтобы не передавать его OpenAI. Модель `gpt-4o-batch` задаёт собственный `requestTransformation`, заменяющий стандартный для неё.

   > [!WARNING]
   > `requestTransformation` модели полностью заменяет настройку провайдера, поэтому модель теряет все стандартные параметры, а не только переопределённые. В примере `gpt-4o-batch` повторяет `remove: [x-team]`. Без этой строки её запросы передавали бы `x-team` в OpenAI.

   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     providers:
     - name: openai-prod
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
       defaults:
         requestTransformation:
           set:
             openai-project: '"x-team" in request.headers && request.headers["x-team"] == "research" ? "proj_research" : "proj_default"'
           remove:
           - x-team
     models:
     - name: gpt-4o
       provider:
         reference: openai-prod
       params:
         model: gpt-4o
     - name: gpt-4o-batch
       provider:
         reference: openai-prod
       params:
         model: gpt-4o-mini
       requestTransformation:
         set:
           openai-project: '"proj_batch"'
         remove:
         - x-team
   EOF
   ```

   | Параметр | Описание |
   | -- | -- |
   | `llm.providers[].defaults.requestTransformation` | Преобразование HTTP-запроса для каждой модели, ссылающейся на провайдера без собственного `requestTransformation`. |
   | `llm.models[].requestTransformation` | Преобразование HTTP-запроса одной модели. Полностью заменяет стандартное преобразование провайдера, без объединения. |
   | `set` | Задаваемые заголовки. Каждое значение — выражение CEL. Для фиксированной строки заключите её в кавычки внутри выражения, например `'"proj_batch"'`. |
   | `add` | Добавляемые заголовки. Каждое значение — выражение CEL. |
   | `remove` | Имена удаляемых заголовков. |
   | `replace` | Выражение CEL, возвращающее полный набор заголовков. Применяется перед `add`, `set` и `remove`. |
   | `body` | Выражение CEL, возвращающее новое тело запроса. Замена происходит перед конвертацией в формат провайдера, `transformation` и `finalTransformation`, поэтому тело должно быть корректным запросом API, вызванного клиентом. |
   | `metadata` | Добавляемые метаданные. Каждое значение — выражение CEL. |

2. Если agentgateway работает после предыдущего раздела, он автоматически перезагрузит `config.yaml` при сохранении. Иначе запустите agentgateway.

   ```sh
   agentgateway -f config.yaml
   ```

## Доступные переменные CEL {#available-cel-variables}

В выражениях преобразований CEL доступны следующие переменные.

| Переменная | Описание | Пример |
|----------|-------------|---------|
| `request.headers["name"]` | Значения заголовков запроса | `request.headers["x-user-id"]` |
| `request.path` | Путь запроса | `request.path` возвращает `/` |
| `request.method` | Метод HTTP | `request.method` возвращает `POST` |
| `llmRequest.max_tokens` | Исходный max_tokens запроса | `min(llmRequest.max_tokens, 100)` |
| `llmRequest.model` | Имя запрошенной модели | `llmRequest.model` |

> [!NOTE]
> Смысл `llmRequest` зависит от поля выражения. В `transformation` это исходный запрос клиента. В `finalTransformation` — запрос после конвертации agentgateway в формат провайдера.

Полный список переменных и функций см. в [справочнике CEL]({{< link-hextra path="/reference/cel/" >}}).

## Типичные преобразования {#common-transformation-patterns}

### Ограничение токенов {#cap-token-usage}

Задайте верхний лимит токенов независимо от запроса клиента.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. В **LLM** > **Models** нажмите значок **Edit model** и раскройте **Advanced** > **Model policies** > **Transformation**.
2. В **LLM request fields** введите следующие имя поля и выражение CEL, затем нажмите **Add**.
   * `max_tokens`: `min(llmRequest.max_tokens, 1024)`
3. Нажмите **Save model**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
    transformation:
      max_tokens: "min(llmRequest.max_tokens, 1024)"
```
{{% /tab %}}
{{< /tabs >}}

### Температура по заголовкам {#set-temperature-based-on-headers}

Позвольте клиентам управлять креативностью через заголовок в заданных пределах.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. В **LLM** > **Models** нажмите значок **Edit model** и раскройте **Advanced** > **Model policies** > **Transformation**.
2. В **LLM request fields** введите следующие имя поля и выражение CEL, затем нажмите **Add**.
   * `temperature`: `request.headers['x-creativity'] == 'high' ? 0.9 : 0.1`
3. Нажмите **Save model**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
    transformation:
      temperature: "request.headers['x-creativity'] == 'high' ? 0.9 : 0.1"
```
{{% /tab %}}
{{< /tabs >}}

### Объединение преобразований {#combine-multiple-transformations}

Примените несколько преобразований полей в одной конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. В **LLM** > **Models** нажмите значок **Edit model** и раскройте **Advanced** > **Model policies** > **Transformation**.
2. В **LLM request fields** добавьте следующие поля: для каждого введите имя и выражение CEL, затем нажмите **Add**.
   * `max_tokens`: `request.headers['x-user-tier'] == 'premium' ? 4096 : 256`
   * `temperature`: `request.headers['x-user-tier'] == 'premium' ? 0.8 : 0.3`
3. Нажмите **Save model**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
    transformation:
      max_tokens: "request.headers['x-user-tier'] == 'premium' ? 4096 : 256"
      temperature: "request.headers['x-user-tier'] == 'premium' ? 0.8 : 0.3"
```
{{% /tab %}}
{{< /tabs >}}

## Дальнейшие действия {#next-steps}

- Изучите [выражения CEL]({{< link-hextra path="/reference/cel/" >}}) для сложной логики.
- Настройте [аутентификацию]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}) для использования утверждений JWT в преобразованиях.
