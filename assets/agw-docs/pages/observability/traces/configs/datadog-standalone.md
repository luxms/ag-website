[Datadog](https://www.datadoghq.com/) собирает метрики и трассировки OpenTelemetry из {{< reuse "agw-docs/snippets/agentgateway.md" >}}. Выберите настройку в зависимости от того, что хотите наблюдать.



| Вариант | Телеметрия | Когда использовать |
| --- | --- | --- |
| Полный пример | Метрики прокси, трассировки LLM и панель мониторинга | Сквозная проверка интеграции или образец для рабочей среды |
| Прямой экспорт трассировок | Трассировки LLM | Добавление трассировки в существующее развёртывание с минимальным числом компонентов |

Рекомендуется начать с полного примера. Он запускает Datadog Agent и OpenTelemetry Collector локально через Docker Compose. Прямая настройка отправляет трассировки из {{< reuse "agw-docs/snippets/agentgateway.md" >}} в размещённую конечную точку OTLP Datadog.




## Перед началом работы {#before-you-begin}

Для полного примера нужны:

- [Docker](https://docs.docker.com/get-started/get-docker/) с
  [Docker Compose](https://docs.docker.com/compose/install/).
- [uv](https://docs.astral.sh/uv/) и `curl`.
- Свободные порты loopback `13000`, `18080` и `18520`.
- Организация Datadog, ключ API и правильный [сайт Datadog](https://docs.datadoghq.com/getting_started/site/) для экспорта телеметрии.


- Включённый Agent Observability в организации Datadog для просмотра трассировок LLM.

Первые три шага примера проверяют шлюз локально и не требуют учётной записи Datadog. Остальные шаги экспортируют телеметрию, поэтому она нужна.


Прямая настройка требует работающей установки {{< reuse "agw-docs/snippets/agentgateway.md" >}} и ключа API Datadog. Если вы ещё не установили {{< reuse "agw-docs/snippets/agentgateway.md" >}} или не настроили провайдера LLM, сначала пройдите [быстрый старт с LLM]({{< link-hextra path="/documentation/quickstart/llm/" >}}).





## Запуск полного примера {#run-the-complete-example}

[Пример Datadog для автономного режима](https://github.com/agentgateway/agentgateway/tree/main/examples/datadog/standalone) поддерживает два режима. Базовый файл `compose.yaml` запускает {{< reuse "agw-docs/snippets/agentgateway.md" >}}, синтетического OpenAI-совместимого провайдера и OpenTelemetry Collector для локальной проверки. Он не отправляет телеметрию в Datadog. Добавление `compose.datadog.yaml` запускает Datadog Agent и экспортирует синтетические метрики и трассировки в вашу организацию Datadog. Оба режима используют синтетического провайдера и не вызывают платную модель.









> [!NOTE]
> Пример фиксирует версии {{< reuse "agw-docs/snippets/agentgateway.md" >}} и Datadog Agent, с которыми он проверялся, а конфигурация OpenTelemetry Collector включает обходные решения для этого выпуска. Перед запуском с более новым выпуском проверьте зафиксированные версии в README примера.




1. Клонируйте репозиторий {{< reuse "agw-docs/snippets/agentgateway.md" >}} и перейдите в каталог примера.


   ```sh
   git clone https://github.com/agentgateway/agentgateway.git
   cd agentgateway/examples/datadog/standalone
   ```

2. Локально проверьте шлюз, синтетического провайдера, метрики и экспорт трассировок.

   ```sh
   docker compose up -d
   uv run ../smoke.py
   ```

3. Изучите исходные метрики Prometheus, предоставляемые прокси.

   ```sh
   curl http://127.0.0.1:18520/metrics
   ```

4. Создайте игнорируемый файл `.env` для учётных данных Datadog.

   ```dotenv
   DD_API_KEY=replace-with-your-datadog-api-key
   DD_SITE=us3.datadoghq.com
   ```

   Защитите файл командой `chmod 600 .env`.

   > [!NOTE]
   > Ключи API Datadog и ключи приложений различаются. Для приёма телеметрии этому примеру нужен ключ API.


5. Запустите те же сервисы с дополнительной конфигурацией экспорта Datadog, сгенерируйте трафик и выполните последовательные проверки OpenMetrics.


   ```sh
   docker compose -f compose.yaml -f compose.datadog.yaml up -d
   uv run ../smoke.py --datadog
   docker compose -f compose.yaml -f compose.datadog.yaml \
     exec datadog agent check openmetrics --check-rate
   ```

   Первый сбор счётчиков устанавливает исходный уровень. При заполнении графиков скорости повторяйте дымовой тест через интервалы сбора.


6. В Datadog откройте **Metrics > Explorer**, отфильтруйте по `env:datadog-dev` и найдите метрику по точному имени.


   - `agentgateway.requests.count`
   - `agentgateway.gen_ai.token.usage.sum`
   - `agentgateway.gen_ai.cost.usd.count`

7. В **Dashboards** импортируйте [`dashboard.json`](https://github.com/agentgateway/agentgateway/blob/main/examples/datadog/dashboard.json) из примера и задайте переменную шаблона `env` равной `datadog-dev`. Перед использованием виджетов p95 включите агрегацию перцентилей в Metrics Summary для распределений задержек. Виджеты контроллера, MCP и защитных проверок остаются пустыми, пока не появятся соответствующие компоненты или трафик.






Пример использует синтетическую модель `datadog-test`, которой нет в каталоге тарифов Datadog, поэтому Datadog показывает **Cost unavailable**. Стоимость, рассчитанная по тарифам синтетического провайдера, всё равно присутствует в атрибутах спана `agw.ai.usage.cost.*` и метрике `agentgateway.gen_ai.cost.usd.count`. [README](https://github.com/agentgateway/agentgateway/blob/main/examples/datadog/standalone/README.md) объясняет, как отправить запрос реальной модели OpenAI и сравнить две оценки, а также как записывать синтетические промпты и ответы.








По умолчанию пример экспортирует трассировки только с метаданными. Перед адаптацией для рабочей среды проверьте скрытие данных, выборку, управление доступом и кардинальность пользовательских метрик.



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
docker compose -f compose.yaml -f compose.datadog.yaml ps
docker compose -f compose.yaml -f compose.datadog.yaml \
  exec datadog agent status
```

Не передавайте другим вывод `docker compose config`, результаты инспекции контейнера или локальный файл `.env`: они могут содержать учётные данные.


### Метрики отсутствуют {#metrics-are-missing}

Успешная проверка сервиса `agentgateway.openmetrics.health` подтверждает, что конечная точка ответила, но не подтверждает поступление значений счётчиков в Datadog. Генерируйте трафик между интервалами сбора, повторите проверку с `--check-rate`, подождите несколько минут для индексации и ищите по точному имени метрики.




### Трассировки отсутствуют {#traces-are-missing}

Убедитесь, что Agent Observability включён, Agent работоспособен и `DD_SITE` выбирает правильную организацию. Ищите `ml_app:agentgateway` и подождите несколько минут для обработки. Стандартная конфигурация Docker Compose экспортирует трассировки в локальную конечную точку сбора синтетического провайдера; добавьте `compose.datadog.yaml` для экспорта в Datadog.





### Виджеты перцентилей панели пусты {#dashboard-percentile-widgets-are-empty}

Включите агрегацию перцентилей для соответствующих метрик распределений в Datadog Metrics Summary, дайте время на обработку и убедитесь, что выполнен более чем один сбор.



## Очистка {#cleanup}

По завершении остановите конфигурацию экспорта Datadog.

```sh
docker compose -f compose.yaml -f compose.datadog.yaml down
```

Чтобы вернуться к локальному сбору трассировок, запустите стандартную конфигурацию Docker Compose без дополнительной конфигурации Datadog.


## Дополнительные сведения {#learn-more}

- [Обзор наблюдаемости]({{< link-hextra path="/documentation/observability/" >}})
- [Наблюдение за трафиком LLM]({{< link-hextra path="/documentation/llm/observability/" >}})
- [Интеграции наблюдаемости LLM]({{< link-hextra path="/integrations/llm/observability/" >}})
- [Полный пример Datadog](https://github.com/agentgateway/agentgateway/tree/main/examples/datadog)
- [Datadog OpenMetrics](https://docs.datadoghq.com/integrations/openmetrics/)
- [Agent Observability с OpenTelemetry](https://docs.datadoghq.com/llm_observability/instrument/otel_instrumentation/)
- [Конечная точка OTLP Datadog](https://docs.datadoghq.com/opentelemetry/setup/otlp_ingest_in_the_agent/)
