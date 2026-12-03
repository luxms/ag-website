---
title: Braintrust
weight: 25
description: Экспортируйте трассировки LLM agentgateway в Braintrust через OTLP/HTTP.
---

[Braintrust](https://www.braintrust.dev/) — платформа наблюдаемости и оценки LLM, принимающая трассировки OpenTelemetry. Agentgateway может экспортировать трассировки LLM непосредственно в Braintrust через OTLP/HTTP, включая модель, использование токенов, задержки и, при необходимости, содержимое промптов и ответов.

## Перед началом работы {#before-you-begin}

1. [Пройдите быстрый старт с LLM]({{< link-hextra path="/documentation/quickstart/llm/" >}}).
2. Создайте учётную запись Braintrust и проект для трассировок agentgateway.
3. Создайте ключ API Braintrust с правом записи в проект.
4. Установите `curl` для шага проверки.

## Подготовка учётных данных Braintrust {#prepare-braintrust-credentials}

1. Откройте [панель Braintrust](https://www.braintrust.dev/app/~/logs), создайте или выберите проект и скопируйте его идентификатор либо точное имя.
2. Создайте ключ API в настройках организации Braintrust. Храните ключ в секрете и предоставьте только доступ, необходимый для записи трассировок.
3. Задайте учётные данные в оболочке, из которой запускается agentgateway. Не записывайте их в файл конфигурации или систему контроля версий.

   ```sh
   export BRAINTRUST_API_KEY="<your-api-key>"
   export BRAINTRUST_PARENT="project_name:<your-project-name>"
   ```

   Используйте `project_id:<your-project-id>`, если предпочитаете обращаться к проекту по идентификатору. Заголовок `x-bt-parent` определяет, где Braintrust сохраняет трассировку.

## Выбор плоскости данных Braintrust {#choose-a-braintrust-data-plane}

Используйте URL API своей организации Braintrust. Путь в конфигурации agentgateway — конечная точка трассировок OTLP.

| Плоскость данных | Хост API | Путь трассировок OTLP |
|------------|----------|-----------------|
| Размещённая в США | `api.braintrust.dev:443` | `/otel/v1/traces` |
| Размещённая в ЕС | `api-eu.braintrust.dev:443` | `/otel/v1/traces` |
| Собственное размещение | Ваш хост API Braintrust | `/otel/v1/traces` |

Для собственного развёртывания замените хост на Universal API URL этой плоскости данных. Базовая конечная точка OTLP Braintrust — `/otel`; ниже agentgateway использует путь для конкретного сигнала `/otel/v1/traces`.

## Настройка экспорта трассировок {#configure-trace-export}

Добавьте политику трассировки в конфигурацию agentgateway. Braintrust принимает OTLP/HTTP и требует TLS, токен Bearer и заголовок `x-bt-parent`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: api.braintrust.dev:443
    protocol: http
    path: /otel/v1/traces
    randomSampling: true
    clientSampling: true
    policies:
      backendTLS: {}
      requestHeaderModifier:
        set:
          Authorization: "Bearer ${BRAINTRUST_API_KEY}"
          x-bt-parent: "${BRAINTRUST_PARENT}"
    resources:
      service.name: '"agentgateway"'
```

Замените `host` на `api-eu.braintrust.dev:443` для плоскости данных ЕС или на хост API собственного развёртывания. Значения в `resources` — выражения CEL; заголовки аутентификации — обычные значения заголовков с подстановкой из среды процесса.

Agentgateway создаёт стандартные атрибуты спанов `gen_ai.*` для операции LLM, провайдера, модели и использования токенов. Braintrust сопоставляет эти атрибуты с соответствующими полями трассировки.

### Запись содержимого промптов и ответов {#capture-prompt-and-response-content}

Тела промптов и ответов могут содержать конфиденциальные данные. Добавляйте поле `attributes` в политику трассировки только тогда, когда ваша политика обработки данных разрешает хранение содержимого сообщений в Braintrust.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: api.braintrust.dev:443
    protocol: http
    path: /otel/v1/traces
    randomSampling: true
    clientSampling: true
    policies:
      backendTLS: {}
      requestHeaderModifier:
        set:
          Authorization: "Bearer ${BRAINTRUST_API_KEY}"
          x-bt-parent: "${BRAINTRUST_PARENT}"
    resources:
      service.name: '"agentgateway"'
    attributes:
      llm.input_messages: >-
        flattenRecursive(llm.prompt.map(c, {"message": c}))
      llm.output_messages: >-
        flattenRecursive(llm.completion.map(c, {
          "role": "assistant",
          "content": c
        }))
```

Обращение к `llm.prompt` или `llm.completion` заставляет agentgateway анализировать тела запросов и ответов. Не добавляйте этот блок, если нужны метаданные и количество токенов без содержимого сообщений.

## Запуск agentgateway с конфигурацией {#run-agentgateway-with-the-configuration}

Запустите agentgateway с обновлённым файлом. Для Docker передавайте учётные данные в контейнер, не записывая их в образ.

```sh
agentgateway -f config.yaml
```

```sh
docker run --rm \
  -p 4000:4000 \
  -v "$PWD/config.yaml:/config.yaml:ro" \
  -e BRAINTRUST_API_KEY \
  -e BRAINTRUST_PARENT \
  {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/standalone/image-tag-default.md" >}} \
  -f /config.yaml
```

## Проверка интеграции {#verify-the-integration}

1. Отправьте запрос через слушатель LLM. Пример предполагает OpenAI-совместимого провайдера и слушатель на порту `4000`.

   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H 'Content-Type: application/json' \
     -d '{
       "model": "gpt-4o-mini",
       "messages": [
         {"role": "user", "content": "Reply with exactly: Braintrust tracing works"}
       ]
     }'
   ```

2. Скопируйте `trace.id` из журнала запросов agentgateway. Успешный запрос LLM содержит `http.status=200`, `protocol=llm` и `trace.id`.

3. Откройте [представление Logs в Braintrust](https://www.braintrust.dev/app/~/logs), выберите проект, указанный в `BRAINTRUST_PARENT`, и подождите несколько секунд для пакетного экспорта.

4. Откройте новую корневую трассировку и проверьте модель, провайдера, использование токенов, задержку и идентификатор трассировки. Если включены необязательные атрибуты, убедитесь, что входные и выходные сообщения отображаются в структурированных полях ввода и вывода.

Представление Logs в Braintrust показывает корневые спаны. Экспортируйте корневой спан каждого запроса: отправка только дочерних спанов не создаёт строку в Logs.

## Устранение неполадок экспорта трассировок {#troubleshoot-trace-export}

- Ответ `403` обычно означает, что ключ API не может записывать в проект, выбранный через `x-bt-parent`. Проверьте права ключа и точное имя или идентификатор проекта.
- Если трассировки не появляются, убедитесь, что хост API соответствует плоскости данных организации и `path` равен `/otel/v1/traces`.
- При проверке задайте `randomSampling: true`. По умолчанию новые трассировки не начинаются, если запрос не содержит входящего контекста трассировки.
- Оставляйте атрибуты промптов и ответов отключёнными, если тело запроса содержит данные, которые не должны покидать прокси.
- Braintrust ограничивает один запрос трассировок OTLP размером 10 МБ. В политике трассировки нет настройки размера пакета, поэтому если экспортёр сообщает HTTP `413`, исключите атрибуты содержимого сообщений или уменьшите `randomSampling`, чтобы экспортировать меньше спанов.

Подробнее см. [интеграцию Braintrust с OpenTelemetry](https://docs.braintrust.dev/integrations/sdk-integrations/opentelemetry/send-traces-and-logs) и [настройку трассировок OpenTelemetry]({{< link-hextra path="/documentation/observability/traces/setup/" >}}).
