[Axiom](https://axiom.co/) — платформа наблюдаемости, принимающая трассировки, журналы и метрики OpenTelemetry. Agentgateway может экспортировать трассировки и журналы доступа непосредственно в Axiom через OpenTelemetry Protocol (OTLP) HTTP. OpenTelemetry Collector опрашивает конечную точку Prometheus agentgateway и пересылает метрики в Axiom.

## Перед началом работы {#before-you-begin}

1. [Пройдите быстрый старт с LLM]({{< link-hextra path="/documentation/quickstart/llm/" >}}).
2. Установите Docker, если планируете экспортировать метрики.
3. Создайте [учётную запись Axiom](https://app.axiom.co/).

## Создание наборов данных и токена API Axiom {#create-the-axiom-datasets-and-api-token}

Axiom требует отдельный набор данных для каждого сигнала OpenTelemetry. Создайте два набора Events для трассировок и журналов доступа и один набор Metrics для метрик. Затем создайте токен API, который может отправлять данные во все три набора.

1. Войдите в [панель Axiom](https://app.axiom.co/).
2. Перейдите в **Settings** > **Datasets and views** и нажмите **New dataset**.
3. Создайте следующие наборы данных. Можно использовать другие имена.

   | Пример имени | Тип | Сигнал |
   |--------------|------|--------|
   | `agentgateway-traces` | Events | Трассировки |
   | `agentgateway-logs` | Events | Журналы доступа |
   | `agentgateway-metrics` | Metrics | Метрики |

4. Перейдите в **Settings** > **API tokens** и нажмите **New API token**.
5. Задайте токену имя, выберите **Basic** и предоставьте право приёма данных для всех трёх наборов.
6. Создайте токен и сразу скопируйте его. Axiom больше не покажет этот токен.

   {{< reuse-image src="img/axiom-agentgateway-api-token.jpg" srcDark="img/axiom-agentgateway-api-token.jpg" alt="Настройки токена API Axiom с правом приёма только для наборов журналов, метрик и трассировок agentgateway" caption="Токен API Axiom типа Basic с доступом к трём наборам телеметрии agentgateway." >}}

7. Сохраните токен и имена наборов данных в переменных среды. Не сохраняйте эти значения в системе контроля версий.

   ```sh
   export AXIOM_API_TOKEN="<your-api-token>"
   export AXIOM_TRACES_DATASET="agentgateway-traces"
   export AXIOM_LOGS_DATASET="agentgateway-logs"
   export AXIOM_METRICS_DATASET="agentgateway-metrics"
   ```

8. Задайте домен приёма данных Axiom. Следующий пример использует конечную точку API Axiom Cloud. Если наборы данных используют [периферийное развёртывание](https://axiom.co/docs/restapi/introduction#base-domain), вместо этого задайте его базовый домен. Укажите только имя хоста, без схемы вроде `https://` и без пути в конце.

   ```sh
   export AXIOM_DOMAIN="api.axiom.co"
   ```

> [!IMPORTANT]
> Agentgateway подставляет ссылки `${...}` в файле конфигурации из собственной среды при запуске процесса и завершается с ошибкой, если указанная переменная не задана. Экспортируйте переменные в том же терминале, из которого запускается agentgateway, либо задайте их другим способом, например в модуле systemd или Docker `--env-file`.

## Экспорт трассировок и журналов доступа {#export-traces-and-access-logs}

Добавьте следующий раздел `frontendPolicies` в конфигурацию agentgateway. Axiom выбирает целевой набор данных из заголовка `x-axiom-dataset`; трассировки и журналы доступа поступают в разные наборы, поэтому каждый экспортёр задаёт собственное значение этого заголовка.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: ${AXIOM_DOMAIN}:443
    protocol: http
    randomSampling: true
    clientSampling: true
    policies:
      backendTLS: {}
      requestHeaderModifier:
        set:
          Authorization: Bearer ${AXIOM_API_TOKEN}
          x-axiom-dataset: ${AXIOM_TRACES_DATASET}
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
  accessLog:
    otlp:
      host: ${AXIOM_DOMAIN}:443
      protocol: http
      policies:
        backendTLS: {}
        requestHeaderModifier:
          set:
            Authorization: Bearer ${AXIOM_API_TOKEN}
            x-axiom-dataset: ${AXIOM_LOGS_DATASET}
      fields:
        add:
          llm.input_messages: >-
            flattenRecursive(llm.prompt.map(c, {"message": c}))
          llm.output_messages: >-
            flattenRecursive(llm.completion.map(c, {
              "role": "assistant",
              "content": c
            }))
```

Перед запуском agentgateway изучите следующие поля.

| Поле | Описание |
|-------|-------------|
| `host` | Хост и порт приёма Axiom в формате `hostname:port`. Axiom принимает OTLP/HTTP на порту `443`. |
| `protocol` | Вариант протокола OTLP. Задайте `http`, поскольку Axiom принимает OTLP поверх HTTP. |
| `randomSampling` | Определяет, как часто agentgateway начинает новую трассировку. Значение `true` трассирует каждый запрос, что удобно при проверке интеграции. Уменьшите значение для рабочего трафика. |
| `clientSampling` | Определяет, учитывает ли agentgateway решение о выборке, отправленное клиентом. |
| `policies.backendTLS` | Включает TLS для соединения с Axiom. Пустой объект использует настройки по умолчанию. |
| `policies.requestHeaderModifier.set` | Заголовки, которые agentgateway отправляет с каждым запросом экспорта. Axiom требует заголовки `Authorization` и `x-axiom-dataset`. |
| `resources` | Атрибуты ресурсов, применяемые ко всем экспортируемым спанам, например `service.name`. Каждое значение — выражение Common Expression Language (CEL), поэтому строковый литерал заключается в кавычки дважды. |
| `attributes` и `fields.add` | Дополнительные пары ключ-значение для каждого спана или записи журнала доступа. Каждое значение — выражение CEL. |

Ни один экспортёр не задаёт поле `path`, поэтому agentgateway использует стандартные пути OTLP/HTTP: `/v1/traces` для трассировок и `/v1/logs` для журналов доступа. Axiom ожидает оба этих пути.

Атрибуты `llm.input_messages` и `llm.output_messages` экспортируют промпт и ответ модели. Чтение `llm.prompt` и `llm.completion` заставляет agentgateway анализировать тела запросов и ответов, поэтому исключите эти атрибуты, если не хотите экспортировать содержимое сообщений.

## Экспорт метрик {#export-metrics}

Agentgateway предоставляет метрики Prometheus на порту `15020`. Запустите OpenTelemetry Collector, который опрашивает эту конечную точку и экспортирует метрики в Axiom через OTLP/HTTP.

В отличие от трассировок и журналов доступа, для метрик Axiom требует заголовок `x-axiom-metrics-dataset`.

1. Создайте файл `otel-collector-config.yaml`.

   ```yaml
   receivers:
     prometheus/agentgateway:
       config:
         scrape_configs:
         - job_name: agentgateway
           scrape_interval: 10s
           static_configs:
           - targets:
             - host.docker.internal:15020

   processors:
     memory_limiter:
       check_interval: 1s
       limit_mib: 256
     batch: {}

   exporters:
     otlphttp/axiom:
       endpoint: https://${env:AXIOM_DOMAIN}
       headers:
         Authorization: Bearer ${env:AXIOM_API_TOKEN}
         x-axiom-metrics-dataset: ${env:AXIOM_METRICS_DATASET}

   service:
     pipelines:
       metrics:
         receivers: [prometheus/agentgateway]
         processors: [memory_limiter, batch]
         exporters: [otlphttp/axiom]
   ```

   Ссылки `${env:...}` остаются в файле, а коллектор подставляет их значения из собственной среды при запуске. Следующий шаг передаёт три переменные в контейнер.

2. Запустите OpenTelemetry Collector. Запись `host-gateway` позволяет контейнеру опрашивать процесс agentgateway, работающий на хосте.

   ```sh
   docker run --rm --name axiom-metrics-collector \
     --add-host=host.docker.internal:host-gateway \
     -v "$PWD/otel-collector-config.yaml:/etc/otelcol-contrib/config.yaml:ro" \
     -e AXIOM_DOMAIN \
     -e AXIOM_API_TOKEN \
     -e AXIOM_METRICS_DATASET \
     otel/opentelemetry-collector-contrib:0.166.0
   ```

Для рабочего развёртывания проверьте ограничения ресурсов коллектора, пакетирование и модель развёртывания с учётом ожидаемого объёма телеметрии.

## Необязательно: добавление атрибутов ресурсов {#optional-add-resource-attributes}

Добавьте атрибуты ресурсов в `frontendPolicies.tracing.resources` для фильтрации и группировки трассировок в Axiom. Значения ресурсов — статические выражения CEL, применяемые ко всем экспортируемым спанам.

```yaml
frontendPolicies:
  tracing:
    host: ${AXIOM_DOMAIN}:443
    resources:
      service.name: '"agentgateway"'
      deployment.environment.name: '"production"'
      service.version: '"2.1.0"'
```

Для значений отдельных запросов, например выбранной модели, используйте атрибуты спанов вместо статического атрибута ресурса. Подробнее см. [Добавление атрибутов спанов и ресурсов]({{< link-hextra path="/documentation/observability/traces/setup/#add-attributes" >}}).

## Проверка интеграции {#verify-the-integration}

1. Запустите agentgateway с обновлённой конфигурацией в терминале, где экспортированы переменные `AXIOM_*`.
2. Отправьте запрос LLM через agentgateway. Следующий пример предполагает, что agentgateway работает локально на порту `4000`, а OpenAI-совместимый провайдер и модель `{{< reuse "agw-docs/snippets/openai-model.md" >}}` настроены.

   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H 'content-type: application/json' \
     -d '{
       "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
       "messages": [
         {
           "role": "user",
           "content": "Reply with exactly: Axiom observability works"
         }
       ]
     }'
   ```

3. Найдите запрос в журналах agentgateway и скопируйте его `trace.id`. Успешный запрос выглядит примерно так:

   ```text
   info request gateway=default/default route=internal/llm:request http.status=200 trace.id=4d50f6d1cb4099a1a22e50b6d339d5f2 span.id=a3f2ae9119406264 protocol=llm gen_ai.provider.name=openai
   ```

4. В Axiom проверьте каждый сигнал.

   - Нажмите **Stream**, выберите набор Events для трассировок и откройте событие с нужным идентификатором трассировки. Нажмите **Find trace**, чтобы открыть временную диаграмму трассировки после распознавания Axiom набора как набора трассировок OpenTelemetry. Axiom также автоматически создаёт для набора панель **OpenTelemetry Traces**.
   - Нажмите **Stream**, выберите набор Events для журналов доступа и найдите запись с тем же идентификатором трассировки.
   - Нажмите **Query**, выберите набор метрик и запросите метрику agentgateway, например `agentgateway_gen_ai_client_token_usage`. Представление **Stream** не поддерживает наборы Metrics.

{{< reuse-image src="img/axiom-agentgateway-trace-details.jpg" srcDark="img/axiom-agentgateway-trace-details.jpg" alt="Сведения о событии трассировки Axiom с идентификатором трассировки agentgateway, моделью OpenAI, использованием токенов и входными и выходными данными LLM" caption="Трассировка LLM agentgateway в Axiom с атрибутами запроса и ответа." >}}

{{< reuse-image src="img/axiom-agentgateway-metrics-query.jpg" srcDark="img/axiom-agentgateway-metrics-query.jpg" alt="Axiom Query Builder с результатами метрики использования токенов клиента генеративного ИИ agentgateway" caption="Запрос метрик использования токенов LLM agentgateway в Axiom." >}}

Agentgateway и коллектор экспортируют данные пакетами, поэтому подождите несколько секунд до появления новых данных. Автоматические панели и распознавание набора трассировок могут занять больше времени, чем приём событий.

## Устранение неполадок интеграции {#troubleshoot-the-integration}

- Убедитесь, что токен API типа Basic имеет право приёма данных для всех трёх наборов.
- Убедитесь, что наборы трассировок и журналов доступа имеют тип Events, а набор метрик — Metrics.
- Используйте `x-axiom-dataset` для трассировок и журналов доступа и `x-axiom-metrics-dataset` для метрик.
- Убедитесь, что `AXIOM_DOMAIN` содержит только имя хоста приёма, без схемы вроде `https://` и без пути в конце.
- Убедитесь, что переменные `AXIOM_*` экспортированы в среде запуска agentgateway. Agentgateway подставляет ссылки `${...}` в файле конфигурации при запуске и завершается с ошибкой, если переменная не задана.
- При проверке задайте `randomSampling: true`, чтобы agentgateway начинал трассировку каждого запроса.
- Перед запуском коллектора убедитесь в доступности конечной точки метрик agentgateway.

  ```sh
  curl http://localhost:15020/metrics
  ```

- Проверьте вывод agentgateway на ошибки экспортёров трассировок OTLP или журналов доступа.
- Проверьте вывод коллектора на ошибки сбора или экспорта метрик.

Подробнее см. [документацию Axiom по OpenTelemetry](https://axiom.co/docs/send-data/opentelemetry).

## Очистка {#cleanup}

1. Остановите коллектор метрик, нажав `Ctrl+C`. Если он запущен в фоне, удалите контейнер.

   ```sh
   docker rm -f axiom-metrics-collector
   ```

2. Удалите файл конфигурации коллектора.

   ```sh
   rm otel-collector-config.yaml
   ```

3. Удалите разделы `frontendPolicies.tracing` и `frontendPolicies.accessLog` из файла конфигурации agentgateway и перезапустите agentgateway.
4. Удалите переменные среды Axiom.

   ```sh
   unset AXIOM_API_TOKEN AXIOM_DOMAIN AXIOM_TRACES_DATASET AXIOM_LOGS_DATASET AXIOM_METRICS_DATASET
   ```
