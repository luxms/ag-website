[Arize AX](https://arize.com/docs/ax) — платформа наблюдаемости ИИ, которая принимает трассировки OpenTelemetry и отображает входные и выходные данные LLM, модели и использование токенов. Agentgateway может экспортировать данные непосредственно в Arize AX через OTLP/HTTP или OTLP/gRPC без отдельного OpenTelemetry Collector.

## Перед началом работы {#before-you-begin}

1. [Пройдите быстрый старт с LLM]({{< link-hextra path="/documentation/quickstart/llm/" >}}).
2. **Учётная запись Arize**: Создайте [учётную запись Arize](https://app.arize.com/auth/join).
3. **Ключ API и Space ID Arize**: Получите ключ API и Space ID на платформе Arize.

## Получение ключа API и Space ID Arize {#get-your-arize-api-key-and-space-id}

1. Войдите в [панель Arize](https://app.arize.com/).
2. Перейдите в **Settings** > **API Keys** > **Service Keys** и нажмите **New Service Key**.
3. В **Account Role** выберите **Member**. Добавьте организацию, затем пространства, к которым сервисный ключ должен иметь доступ.
4. Создайте сервисный ключ и скопируйте ключ API сервиса, например `ak-5245b124-1ef5-5514-...`.
5. Скопируйте Space ID в base64 для пространства, принимающего трассировки, например `U3BhY2U6TbN4WkU6wshdaf==`. Space ID отличается от имени пространства и идентификатора организации.
6. Задайте следующие переменные среды в среде запуска agentgateway. Не добавляйте значения в файл конфигурации agentgateway и не сохраняйте их в системе контроля версий.
   ```sh
   export ARIZE_API_KEY="<your-api-key>"
   export ARIZE_SPACE_ID="<your-space-id>"
   ```

   Для OTLP/HTTP agentgateway отправляет ключ API и Space ID в заголовках запроса `arize-api-key` и `arize-space-id`. Для OTLP/gRPC он отправляет их в заголовках метаданных `api_key` и `space_id`.

## Выбор конечной точки Arize {#choose-an-arize-endpoint}

Используйте хост коллектора для своего региона Arize AX.

| Регион | Хост коллектора |
|--------|----------------|
| США | `otlp.arize.com` |
| Региональный, США | `otlp.us-central-1a.arize.com` |
| ЕС | `otlp.eu-west-1a.arize.com` |
| Канада | `otlp.ca-central-1a.arize.com` |

Сохраните хост коллектора своего региона в переменной среды. Следующие примеры используют коллектор США.

```sh
export ARIZE_HOST="otlp.arize.com"
```

## Настройка экспорта трассировок {#configure-trace-export}

Обновите файл конфигурации agentgateway, созданный в разделе [Перед началом работы](#before-you-begin), добавив Arize AX как бэкенд трассировки. Выберите протокол OTLP/HTTP или OTLP/gRPC и добавьте необходимые пользовательские атрибуты трассировки. Имена заголовков аутентификации зависят от протокола.

{{< tabs >}}
{{% tab name="OTLP/HTTP" %}}

Для OTLP/HTTP используйте заголовки `arize-api-key` и `arize-space-id`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: ${ARIZE_HOST}:443
    protocol: http
    randomSampling: true
    clientSampling: true
    policies:
      backendTLS: {}
      requestHeaderModifier:
        set:
          arize-api-key: ${ARIZE_API_KEY}
          arize-space-id: ${ARIZE_SPACE_ID}
    resources:
      service.name: '"agentgateway"'
      openinference.project.name: '"agentgateway"'
    attributes:
      span.name: '"openai.chat"'
      openinference.span.kind: '"LLM"'
      llm.system: "llm.provider"
      llm.model_name: "coalesce(llm.responseModel, llm.requestModel)"
      llm.input_messages: >-
        flattenRecursive(llm.prompt.map(c, {"message": c}))
      llm.output_messages: >-
        flattenRecursive(llm.completion.map(c, {
          "role": "assistant",
          "content": c
        }))
      llm.token_count.prompt: "llm.inputTokens"
      llm.token_count.completion: "llm.outputTokens"
      llm.token_count.total: "llm.totalTokens"
```

{{% /tab %}}
{{% tab name="OTLP/gRPC" %}}

Для OTLP/gRPC используйте заголовки метаданных `api_key` и `space_id`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: ${ARIZE_HOST}:443
    protocol: grpc
    randomSampling: true
    clientSampling: true
    policies:
      backendTLS: {}
      requestHeaderModifier:
        set:
          api_key: ${ARIZE_API_KEY}
          space_id: ${ARIZE_SPACE_ID}
    resources:
      service.name: '"agentgateway"'
      openinference.project.name: '"agentgateway"'
    attributes:
      span.name: '"openai.chat"'
      openinference.span.kind: '"LLM"'
      llm.system: "llm.provider"
      llm.model_name: "coalesce(llm.responseModel, llm.requestModel)"
      llm.input_messages: >-
        flattenRecursive(llm.prompt.map(c, {"message": c}))
      llm.output_messages: >-
        flattenRecursive(llm.completion.map(c, {
          "role": "assistant",
          "content": c
        }))
      llm.token_count.prompt: "llm.inputTokens"
      llm.token_count.completion: "llm.outputTokens"
      llm.token_count.total: "llm.totalTokens"
```

{{% /tab %}}
{{< /tabs >}}

Значения в `resources` и `attributes` — выражения CEL. Дополнительные кавычки вокруг статических значений, например `'"agentgateway"'`, заставляют выражение CEL возвращать строку. Заголовки аутентификации — обычные значения заголовков, не требующие кавычек CEL.

Измените `openinference.project.name`, если хотите, чтобы трассировки отображались в другом проекте Arize. Arize создаёт проект при получении первой трассировки.

## Необязательно: добавление атрибутов ресурсов {#optional-add-resource-attributes}

Agentgateway поддерживает пользовательские атрибуты ресурсов OpenTelemetry через `frontendPolicies.tracing.resources`. Они добавляются к каждому экспортируемому спану и помогают фильтровать и группировать трассировки в Arize AX.

Добавьте атрибуты, например `model_id`, `model_version` или `deployment.environment.name`, в раздел `resources` конфигурации OTLP/HTTP или OTLP/gRPC.

```yaml
frontendPolicies:
  tracing:
    host: ${ARIZE_HOST}:443
    resources:
      service.name: '"agentgateway"'
      openinference.project.name: '"agentgateway"'
      model_id: '"gpt-4o-production"'
      model_version: '"2026-08-27"'
      deployment.environment.name: '"production"'
```

Значения ресурсов — статические выражения CEL, инициализируемые вместе с трассировщиком и применяемые ко всем запросам. Если agentgateway направляет запросы к нескольким моделям, используйте атрибут спана `llm.model_name` из предыдущей конфигурации OTLP/HTTP или OTLP/gRPC для записи модели каждого запроса вместо задания единого значения ресурса `model_id`.

Подробнее см. [Добавление атрибутов спанов и ресурсов]({{< link-hextra path="/documentation/observability/traces/setup/#add-attributes" >}}).

## Проверка интеграции {#verify-the-integration}

1. Запустите agentgateway с обновлённой конфигурацией.
2. Отправьте запрос LLM через agentgateway. Следующий пример предполагает, что agentgateway работает локально на порту `4000`, а OpenAI-совместимый провайдер и модель `{{< reuse "agw-docs/snippets/openai-model.md" >}}` настроены.
   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H 'content-type: application/json' \
     -d '{
       "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
       "messages": [
         {
           "role": "user",
           "content": "Reply with exactly: Arize tracing works"
         }
       ]
     }'
   ```
3. Найдите запрос в журналах agentgateway и скопируйте его `trace.id`. Успешный запрос выглядит примерно так:
   ```text
   info request gateway=default/default route=internal/llm:request http.status=200 trace.id=4d50f6d1cb4099a1a22e50b6d339d5f2 span.id=a3f2ae9119406264 protocol=llm gen_ai.provider.name=openai
   ```
4. В Arize AX откройте **Tracing Projects**, выберите проект из поля `openinference.project.name` и найдите идентификатор трассировки. Экспорт выполняется пакетами, поэтому подождите несколько секунд до появления трассировки.

{{< reuse-image src="img/arize-ax-agentgateway-trace.png" srcDark="img/arize-ax-agentgateway-trace.png" alt="Arize AX с трассировкой openai.chat agentgateway, входными и выходными данными, задержкой, стоимостью и количеством токенов" caption="Трассировка LLM agentgateway в Arize AX." >}}

## Устранение неполадок экспорта трассировок {#troubleshoot-trace-export}

- Используйте имена заголовков, соответствующие выбранному протоколу: с дефисами для OTLP/HTTP и с подчёркиваниями для OTLP/gRPC.
- Убедитесь, что `ARIZE_API_KEY` и `ARIZE_SPACE_ID` заданы в среде процесса, запускающего agentgateway.
- Убедитесь, что хост коллектора соответствует региону Arize и `openinference.project.name` задан.
- При проверке задайте `randomSampling: true`, чтобы agentgateway начинал трассировку каждого запроса.

Подробнее об аутентификации Arize и экспорте OpenTelemetry см. [документацию Arize AX по ручному инструментированию](https://arize.com/docs/ax/instrument/manual-instrumentation).
