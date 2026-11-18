---
title: Панель стоимости
weight: 30
description: "Просмотр расходов LLM, токенов и трафика во встроенном интерфейсе с группировкой по модели, провайдеру и пользователю."
---

Руководство [Стоимость моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}) описывает расчёт стоимости каждого запроса и передачу результата в журналы, метрики и CEL. Встроенный **интерфейс** превращает эти данные в визуальную панель: расходы, токены и вызовы во времени с разбивкой по модели, провайдеру, пользователю, группе или клиентскому приложению. Внешние Prometheus или Grafana не нужны.

Панель заполняется из локальной базы данных, куда agentgateway записывает каждый проходящий через прокси запрос. Учёт выполняется на шлюзе, поэтому приложения не требуют изменений: они обращаются к прокси, и расходы автоматически появляются рядом с токенами.

## Требования {#requirements}

Панель использует два параметра конфигурации:

- `config.database`: база данных, в которой agentgateway создаёт запись для каждого запроса. Она служит хранилищем временных рядов и детализации панели.
- `config.modelCatalog`: [каталог стоимости моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}), переводящий число токенов в доллары. Встроенный каталог задаёт цены распространённых публичных моделей без настройки; задайте поле для других моделей или переопределения тарифов. Запросы к моделям без цены во всех каталогах учитываются в объёме токенов и вызовов, но не добавляют стоимости.

## Включение панели {#enable-the-dashboard}

1. Добавьте `database` и `modelCatalog` в раздел `config` файла конфигурации. Поле `adminAddr` определяет место размещения интерфейса (по умолчанию `localhost:15000`).

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   config:
     adminAddr: localhost:15000
     database:
       url: "sqlite://./data.db?mode=rwc"
     modelCatalog:
     - file: ./costs/catalog.json
   llm:
     port: 4000
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   ```

2. Запустите agentgateway.

   ```sh
   agentgateway -f config.yaml
   ```

   Пример вывода:

   ```
   INFO app  serving UI at http://localhost:15000/ui
   ```

## Открытие панели {#open-the-dashboard}

Панель находится на странице **LLM > Analytics**. Откройте [http://localhost:15000/ui/llm/analytics](http://localhost:15000/ui/llm/analytics). Она показывает трафик во времени с текущими итогами стоимости, токенов и вызовов, а под диаграммой — детализацию.

{{< reuse-image-light src="img/ui-cost-dashboard-tokens.png" alt="Панель Analytics agentgateway с трафиком токенов во времени и элементами выбора группировки и показателя" >}}
{{< reuse-image-dark srcDark="img/ui-cost-dashboard-tokens-dark.png" alt="Панель Analytics agentgateway с трафиком токенов во времени и элементами выбора группировки и показателя" >}}

> [!NOTE]
> Отдельная страница **LLM > Costs** ([http://localhost:15000/ui/llm/costs](http://localhost:15000/ui/llm/costs)) предназначена для *управления каталогом стоимости* (импорта и переопределения цен), а не просмотра расходов. О настройке каталога см. [Стоимость моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}).

### Группировка и показатель {#group-by-and-measure}

Элемент **Group by** позволяет разбить один и тот же трафик по следующим измерениям:

- **Model**: какие модели формируют расходы (`gen_ai_request_model` / `gen_ai_response_model`).
- **Provider**: расходы по бэкендам, например OpenAI, Anthropic, Google или Bedrock (`gen_ai_provider_name`).
- **User**: учёт по пользователям для определения источников расходов (`agentgateway_user`).
- **Group**: расходы по командам или группам (`agentgateway_group`).
- **User agent**: расходы по клиентам, например Cursor, Claude Code или `openai-python` (`user_agent_name`).

Переключайте **Measure** между токенами, стоимостью и запросами для просмотра той же детализации по разным показателям. Выберите **Cost**, чтобы увидеть рассчитанные расходы в долларах.

{{< reuse-image-light src="img/ui-cost-dashboard-cost.png" alt="Панель Analytics agentgateway с рассчитанными расходами в долларах во времени" >}}
{{< reuse-image-dark srcDark="img/ui-cost-dashboard-cost-dark.png" alt="Панель Analytics agentgateway с рассчитанными расходами в долларах во времени" >}}

Используйте **Export** для выгрузки исходных чисел в отчётность.

Чтобы ограничить панель определёнными моделями, пользователями, группами, провайдерами или клиентскими приложениями, используйте раскрывающиеся фильтры. Они перечисляют значения из сохранённого трафика. Для поиска в длинном списке введите часть значения в поле поиска вверху фильтра, затем выберите значение. Сам ввод текста не меняет панель.

{{< reuse-image-light src="img/ui-cost-dashboard-filter-search.png" alt="Фильтры Analytics с раскрытым списком Models и поиском claude, ограничивающим список двумя моделями Claude" >}}
{{< reuse-image-dark srcDark="img/ui-cost-dashboard-filter-search-dark.png" alt="Фильтры Analytics с раскрытым списком Models и поиском claude, ограничивающим список двумя моделями Claude" >}}

## Отправка трафика и проверка расчёта стоимости {#send-traffic-and-watch-it-get-priced}

При работающем шлюзе отправьте запрос к модели из каталога:

```sh
curl -s http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-4o-mini","messages":[{"role":"user","content":"Hello from agentgateway!"}]}'
```

Обновите страницу **Analytics**: появится запрос с подсчитанными токенами и стоимостью по каталогу, отнесённый к модели, провайдеру и пользователю, если он указан. Рассчитанная `cost` записывается рядом с числом токенов, поэтому те же поля из [журналов и метрик]({{< link-hextra path="/documentation/llm/observability/" >}}) используются в панели.

## Запрос аналитики через agctl {#cli}

Используйте `agctl standalone analytics` для запросов к той же базе журналов, которую использует панель. Перед запуском команд [установите agctl и подключите его к шлюзу]({{< link-hextra path="/documentation/operations/config-resources/#connect" >}}). База должна содержать запросы LLM: настроенная модель без трафика не имеет данных для аналитики.

1. Получите сводку за последние 24 часа. Таблица показывает запросы, ошибки, токены, рассчитанную стоимость, среднее время до первого токена (TTFT), генерируемые токены в секунду и долю входных токенов, прочитанных провайдером из кеша промптов.

   ```sh
   agctl standalone analytics
   ```

   Пример вывода:

   ```text
   REQUESTS  ERRORS  TOKENS  COST       AVG TTFT  TOK/S  CACHE HIT
   5         0       905     $0.004775  -         -      0.0%
   ```

   Для запросов без потокового ответа столбцы TTFT и токенов в секунду пусты.

2. Сгруппируйте результаты по провайдеру и запрошенной модели. Флаг `--since` принимает длительности вида `30m` и `24h`, но не дни. Для семи дней используйте `168h`.

   ```sh
   agctl standalone analytics --by provider,model --since 168h
   ```

   Пример вывода:

   ```text
   PROVIDER  MODEL        REQUESTS  ERRORS  TOKENS  COST       AVG TTFT  TOK/S  CACHE HIT
   openai    gpt-4o       2         0       452     $0.004505  -         -      0.0%
   openai    gpt-4o-mini  3         0       453     $0.000270  -         -      0.0%
   TOTAL                  5         0       905     $0.004775  -         -      0.0%
   ```

3. Сравните расходы пользователей или групп. Группировки используют сохранённые атрибуты, включая стандартные сопоставления удостоверений шлюза.

   ```sh
   agctl standalone analytics --by agentgateway.user --since 24h
   agctl standalone analytics --by agentgateway.group --since 24h
   ```

   Пример вывода первой команды:

   ```text
   AGENTGATEWAY.USER  REQUESTS  ERRORS  TOKENS  COST       AVG TTFT  TOK/S  CACHE HIT
   alice              3         0       673     $0.003225  -         -      0.0%
   bob                2         0       232     $0.001551  -         -      0.0%
   TOTAL              5         0       905     $0.004775  -         -      0.0%
   ```

4. Разбейте результаты по часам и отфильтруйте провайдера.

   ```sh
   agctl standalone analytics --by model --provider openai --since 6h --interval 1h
   ```

   Пример вывода:

   ```text
   TIME              MODEL        REQUESTS  ERRORS  TOKENS  COST       AVG TTFT  TOK/S  CACHE HIT
   2026-10-20 14:58  gpt-4o       2         0       452     $0.004505  -         -      0.0%
   2026-10-20 14:58  gpt-4o-mini  3         0       453     $0.000270  -         -      0.0%
   TOTAL                          5         0       905     $0.004775  -         -      0.0%
   ```

5. Экспортируйте сводку в JSON для дальнейшей обработки.

   ```sh
   agctl standalone analytics --by provider,model --since 24h -o json > analytics.json
   ```

Для группировки по модели из ответа провайдера используйте `--by response-model`. Для интервалов гистограммы TTFT по запрошенной модели используйте `--by model,ttft`. Можно также группировать по собственному атрибуту, например `--by team`, если он [сохраняется в журналах базы данных]({{< link-hextra path="/documentation/observability/access-logs/database/#add-custom-fields-to-database-logs" >}}).

Аналитика описывает сохранённый трафик. Она не показывает применение бюджетных ограничений или счёт провайдера. Запросы, исключённые фильтром журналирования, не учитываются, а запросы без цены не добавляют стоимости. Использование бюджета каждого ключа показывает [`agctl standalone budgets`]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/per-key/#step-6-check-budget-usage" >}}). Все фильтры и форматы описаны в [справочнике `analytics`]({{< link-hextra path="/reference/agctl/agctl-standalone-analytics/" >}}).

## Сохранность данных и масштабирование {#persistence-and-scaling}

Панель читает базу данных по адресу `config.database.url`. Agentgateway поддерживает SQLite (по умолчанию, для одного экземпляра) и PostgreSQL. Полная настройка, включая формат строки подключения, учётные данные и справочник схемы, описана в разделе [Журнал запросов]({{< link-hextra path="/documentation/observability/access-logs/database/" >}}).
