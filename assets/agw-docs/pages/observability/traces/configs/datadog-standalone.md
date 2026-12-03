[Datadog](https://www.datadoghq.com/) собирает метрики и трассировки OpenTelemetry из {{< reuse "agw-docs/snippets/agentgateway.md" >}}. Выберите настройку в зависимости от того, что хотите наблюдать.



| Настройка | Телеметрия | Когда применять |
| --- | --- | --- |
| Полный пример | Метрики прокси, трассировки LLM и панель мониторинга | Для сквозной проверки интеграции или как образец для рабочей среды |
| Прямой экспорт трассировок | Трассировки LLM | Добавление трассировки в существующее развёртывание с минимальным числом компонентов |

Рекомендуется начать с полного примера. Он запускает Datadog Agent
и демонстрационную модель через Docker Compose рядом с установкой {{< reuse "agw-docs/snippets/agentgateway.md" >}}.
Агент собирает метрики прокси и получает трассировки по протоколу
OpenTelemetry (OTLP) через HTTP непосредственно от прокси. При прямом экспорте
прокси отправляет трассировки на размещённую в Datadog конечную точку OTLP.

## Перед началом работы {#before-you-begin}

Для полного примера нужны:

- Работающая установка {{< reuse "agw-docs/snippets/agentgateway.md" >}} на хосте Docker с метриками
  на порту по умолчанию `15020`. Инструкции по установке {{< reuse "agw-docs/snippets/agentgateway.md" >}} см. в разделе
  [Установка]({{< link-hextra path="/documentation/setup/install/" >}}).
- [Docker](https://docs.docker.com/get-docker/) с
  [Docker Compose](https://docs.docker.com/compose/install/) v2 и `curl`.
- Свободные локальные порты `3000` для слушателя LLM в {{< reuse "agw-docs/snippets/agentgateway.md" >}}, `18080` для
  демонстрационной модели и `4318` для приёма OTLP.
- Организация Datadog, ключ API и правильный
  [сайт Datadog](https://docs.datadoghq.com/getting_started/site/).
- Включённый Agent Observability в организации Datadog для просмотра трассировок LLM.

Прямая настройка требует работающей установки {{< reuse "agw-docs/snippets/agentgateway.md" >}} и ключа API Datadog. Если вы ещё не установили {{< reuse "agw-docs/snippets/agentgateway.md" >}} или не настроили провайдера LLM, сначала пройдите [быстрый старт с LLM]({{< link-hextra path="/documentation/quickstart/llm/" >}}).





## Запуск полного примера {#run-the-complete-example}

[Пример Datadog для автономного режима](https://github.com/agentgateway/agentgateway/tree/main/examples/datadog/standalone)
запускает Datadog Agent и демонстрационную модель HomeHub с помощью Docker Compose.
HomeHub возвращает фиксированные ответы в формате OpenAI. Для примера
не нужны платная модель и ключ API провайдера. Добавьте настройки из файла
`config.yaml` примера в конфигурацию {{< reuse "agw-docs/snippets/agentgateway.md" >}}, чтобы подключить
демонстрационную модель и экспорт трассировок.
В трассировки примера не попадает содержимое промптов и ответов.

> [!NOTE]
> Версии Datadog Agent и HomeHub зафиксированы в файле `versions.env`.
> Файлы примера рассчитаны на запуск {{< reuse "agw-docs/snippets/agentgateway.md" >}} на хосте Docker.
> Если шлюз работает в контейнере или удалённо, измените адреса бэкендов в `config.yaml`
> и конечную точку метрик в `openmetrics.yaml`. Версию {{< reuse "agw-docs/snippets/agentgateway.md" >}},
> на которой проверяли пример, см. в его README.

1. Клонируйте репозиторий {{< reuse "agw-docs/snippets/agentgateway.md" >}} и перейдите в каталог примера.


   ```sh
   git clone https://github.com/agentgateway/agentgateway.git
   cd agentgateway/examples/datadog/standalone
   ```

2. Создайте файл `.env` для учётных данных Datadog. В репозитории он уже
   исключён через `.gitignore`.

   ```dotenv
   DD_API_KEY=replace-with-your-datadog-api-key
   DD_SITE=us3.datadoghq.com
   ```

   > [!NOTE]
   > Ключи API Datadog и ключи приложений различаются. Для приёма телеметрии этому примеру нужен ключ API.


3. Ограничьте доступ к файлу `.env` своим пользователем.

   ```sh
   chmod 600 .env
   ```

4. Запустите Datadog Agent и HomeHub. Проверка в файле `openmetrics.yaml`
   задаёт `use_latest_spec: true`, чтобы агент разбирал данные прокси в формате
   OpenMetrics. Без этого параметра агент отбрасывает все счётчики.

   ```sh
   docker compose --env-file versions.env --env-file .env up -d
   ```

5. Добавьте настройки из файла
   [`config.yaml`](https://github.com/agentgateway/agentgateway/blob/main/examples/datadog/standalone/config.yaml)
   в конфигурацию {{< reuse "agw-docs/snippets/agentgateway.md" >}}. Файл добавляет модель `homehub-support`
   на порту `3000` и экспортирует трассировки агенту на `localhost:4318`.
   Подберите порт и адреса бэкендов под своё развёртывание.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     tracing:
       host: localhost:4318
       protocol: http
       randomSampling: true
       attributes:
         env: '"datadog-dev"'
   llm:
     port: 3000
     models:
     - name: homehub-support
       provider: openAI
       params:
         baseUrl: http://localhost:18080/v1
   ```

   Подробнее см. раздел
   [Обновление конфигурации]({{< link-hextra path="/documentation/setup/update/" >}}).

6. Отправьте запрос к модели HomeHub.

   ```sh
   curl --fail http://127.0.0.1:3000/v1/chat/completions \
     -H 'Content-Type: application/json' \
     -d '{"model":"homehub-support","stream":false,"messages":[{"role":"user","content":"How do I factory-reset my HomeHub X2?"}],"max_tokens":96}'
   ```

   В ответе описан сброс настроек HomeHub X2 и указано число токенов:
   12 входных и 24 выходных.

7. Проверьте метрики запросов и токенов прокси.

   ```sh
   curl --fail http://127.0.0.1:15020/metrics \
     | grep -E '^agentgateway_(requests|gen_ai_client_token_usage)'
   ```

   В выводе показаны значения метрик `agentgateway_requests_total` и
   `agentgateway_gen_ai_client_token_usage` для модели
   `homehub-support`.

8. Выполните проверку OpenMetrics дважды и отправьте ещё один запрос между
   запусками. Скорость изменения счётчиков рассчитывается после двух сборов.

   ```sh
   docker compose --env-file versions.env --env-file .env \
     exec datadog agent check openmetrics --check-rate
   ```

   Проверка выводит значения метрик с тегом `component:proxy`.

9. В Datadog откройте **Metrics > Explorer**, отфильтруйте результаты по `env:datadog-dev`
   и выполните поиск по точному имени метрики.

   - `agentgateway.requests.count`
   - `agentgateway.gen_ai.token.usage.sum`

10. В **Dashboards** импортируйте файл
    [`dashboard.json`](https://github.com/agentgateway/agentgateway/blob/main/examples/datadog/dashboard.json)
    и задайте переменную шаблона `env` равной `datadog-dev`. Перед использованием
    виджетов p95 включите агрегацию перцентилей для распределений задержки в Metrics Summary.
    В автономном режиме виджеты контроллера остаются пустыми. Виджеты
    времени потоковой передачи, MCP и защитных проверок заполняются при появлении
    соответствующего трафика. Для HomeHub нет реального тарифа провайдера, поэтому
    виджеты расчётной стоимости могут оставаться пустыми или показывать **Cost unavailable**.

Перед использованием примера в рабочей среде проверьте маскирование данных, семплирование,
права доступа и кардинальность пользовательских метрик.

## Настройка прямого экспорта трассировок {#configure-direct-trace-export}

Используйте этот небольшой вариант, если нужны только трассировки и вы не хотите запускать Datadog Agent локально. Замените ключ API и при необходимости измените хост для своего сайта Datadog.



{{< tabs >}}
{{% tab name="Исполняемый файл и Docker" %}}

Добавьте эту политику трассировки в `config.yaml`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: otlp.datadoghq.com:443
    protocol: grpc
    randomSampling: true
    policies:
      backendTLS: {}
      requestHeaderModifier:
        set:
          DD-API-KEY: "<your-datadog-api-key>"
```

{{% /tab %}}
{{% tab name="Kubernetes (Helm)" %}}

Добавьте эту политику трассировки в `values.yaml` {{< reuse "agw-docs/snippets/agentgateway.md" >}}.


```yaml
config:
  frontendPolicies:
    tracing:
      host: otlp.datadoghq.com:443
      protocol: grpc
      randomSampling: true
      policies:
        backendTLS: {}
        requestHeaderModifier:
          set:
            DD-API-KEY: "<your-datadog-api-key>"
```

Примените изменение.

{{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

{{% /tab %}}
{{< /tabs >}}

Для региона ЕС используйте `otlp.datadoghq.eu:443`. Этот прямой вариант не настраивает сбор OpenMetrics или панель мониторинга.


> [!NOTE]
> Не храните ключи API в системе контроля версий.

{{< reuse "agw-docs/pages/observability/traces/configs/datadog-verify.md" >}}

## Устранение неполадок {#troubleshooting}

### Контейнер Datadog Agent неработоспособен {#the-datadog-agent-container-is-unhealthy}

Неверный ключ API или неправильный `DD_SITE` может сделать Agent неработоспособным, даже если его проверка OpenMetrics достигает {{< reuse "agw-docs/snippets/agentgateway.md" >}}. Проверьте сайт и ключ API, затем изучите состояние Agent.



```sh
docker compose --env-file versions.env --env-file .env ps
docker compose --env-file versions.env --env-file .env \
  exec datadog agent status
```

Не передавайте другим локальный файл `.env`, вывод `docker compose config`
или результаты проверки контейнера: в них могут быть учётные данные.

### Метрики отсутствуют {#metrics-are-missing}

Успешная проверка `agentgateway.openmetrics.health` означает, что конечная
точка ответила. Доставку значений счётчиков в Datadog
эта проверка не подтверждает.
Отправьте запросы между сборами, повторите проверку с параметром `--check-rate`,
подождите несколько минут до завершения индексации и выполните поиск по точному имени метрики.

### Мгновенные значения поступают, а счётчики отсутствуют {#gauges-appear-but-counters-are-missing}

Убедитесь, что проверка `openmetrics` задаёт `use_latest_spec: true`. Без этого параметра
агент разбирает данные OpenMetrics от прокси как текст классического формата Prometheus.
Он отбрасывает счётчики без сообщений об ошибках, но мгновенные значения и гистограммы поступают.

### Трассировки отсутствуют {#traces-are-missing}

Убедитесь, что Agent Observability включён, агент работоспособен,
а `DD_SITE` указывает на правильную организацию. Ищите по `ml_app:agentgateway`
и подождите несколько минут до завершения обработки. Проверьте, что настройки трассировки
из примера есть в конфигурации {{< reuse "agw-docs/snippets/agentgateway.md" >}}
и что агент доступен через порт `4318` на хосте Docker.

### Виджеты перцентилей панели пусты {#dashboard-percentile-widgets-are-empty}

Включите агрегацию перцентилей для соответствующих метрик распределений в Datadog Metrics Summary, дайте время на обработку и убедитесь, что выполнен более чем один сбор.



## Очистка {#cleanup}

1. Удалите модель HomeHub и настройки трассировки, добавленные в
   конфигурацию {{< reuse "agw-docs/snippets/agentgateway.md" >}}.

2. Остановите Datadog Agent и HomeHub.

   ```sh
   docker compose --env-file versions.env --env-file .env down
   ```

## Дополнительные сведения {#learn-more}

- [Обзор наблюдаемости]({{< link-hextra path="/documentation/observability/" >}})
- [Наблюдение за трафиком LLM]({{< link-hextra path="/documentation/llm/observability/" >}})
- [Интеграции наблюдаемости LLM]({{< link-hextra path="/integrations/llm/observability/" >}})
- [Полный пример Datadog](https://github.com/agentgateway/agentgateway/tree/main/examples/datadog)
- [Datadog OpenMetrics](https://docs.datadoghq.com/integrations/openmetrics/)
- [Agent Observability с OpenTelemetry](https://docs.datadoghq.com/llm_observability/instrument/otel_instrumentation/)
- [Конечная точка OTLP Datadog](https://docs.datadoghq.com/opentelemetry/setup/otlp_ingest_in_the_agent/)
