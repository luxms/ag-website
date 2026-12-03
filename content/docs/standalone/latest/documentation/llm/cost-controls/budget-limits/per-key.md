---
title: Бюджеты в долларах или токенах для отдельных ключей
weight: 10
description: "Ограничьте расходы отдельного ключа API на трафик LLM в долларах США или токенах и задайте доступные ему модели."
---

Ограничьте расходы отдельного ключа API на трафик LLM в долларах США или токенах.

## О бюджетах отдельных ключей {#about-per-key-budgets}

Бюджет ключа — запись `budgets` в ключе API. Он учитывает рассчитанную стоимость или число токенов каждого запроса с этим ключом и отклоняет либо регистрирует запросы после превышения лимита.

Бюджет `USD` ограничивает именно денежные расходы — это основная причина выбрать его вместо [бюджета токенов через ограничение частоты]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/rate-limit/" >}}). Agentgateway оценивает каждый запрос по [каталогу стоимости моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}) и списывает результат, поэтому лимит действует при любом изменении набора моделей.

Бюджет `Tokens` ограничивает число токенов и не требует каталога.

Модель списания и выравнивание окон описаны в разделе [Бюджеты и ограничения расходов]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/" >}}).

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

## Настройка бюджета в долларах {#set-a-dollar-budget}

### Шаг 1. Загрузите каталог стоимости моделей {#step-1-load-a-model-cost-catalog}

Бюджет `USD` списывает рассчитанную стоимость каждого запроса, которую agentgateway вычисляет по каталогу. Создайте каталог с ценой модели, на которую направляете запросы. Тарифы задаются строками как цена за 1 млн токенов. Пример задаёт $10 за 1 млн входных и $30 за 1 млн выходных токенов.

> [!TIP]
> Чтобы сгенерировать каталог с реальными ценами провайдеров вместо ручного написания, используйте [`agctl catalog import`]({{< link-hextra path="/reference/agctl/agctl-catalog-import/" >}}). Полный формат каталога и добавление переопределений описаны в разделе [Стоимость моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}).

```sh
cat <<'EOF' > catalog.json
{
  "providers": {
    "openai": {
      "models": {
        "gpt-5": { "rates": { "input": "10.0", "output": "30.0" } }
      }
    }
  }
}
EOF
```

### Шаг 2. Настройте бюджеты ключей API {#step-2-configure-budgets-on-your-api-keys}

Ключи и бюджеты можно настроить через интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Интерфейс" %}}
1. Запустите agentgateway с базой данных, каталогом и моделью, но без аутентификации по ключу API. Аутентификацию, ключи и бюджеты вы добавите в интерфейсе. Интерфейс не может добавить параметры `config.database` и `config.modelCatalog`.

   ```sh
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   config:
     database:
       url: sqlite://budgets.db
     modelCatalog:
     - file: ./catalog.json
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   EOF
   agentgateway -f config.yaml
   ```

2. Откройте **LLM** > **Virtual API Keys** в [интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), например [http://localhost:15000/ui/llm/keys](http://localhost:15000/ui/llm/keys).
3. Нажмите **Enable API key auth**. В списке **Validation mode** выберите **Strict** и снова нажмите **Enable API key auth**.
4. Нажмите **New key** и создайте ключ `team-a`.
   1. Введите `team-a` в **Name**. Интерфейс записывает имя в `metadata.name`.
   2. В списке **Key value** выберите **Use custom key** и введите `sk-team-a-abc123def456`.
   3. Раскройте **Budgets** и нажмите **Add budget**. Введите `daily-spend` в **Name**, `24h` в **Rolling window** и `0.008` в **Limit amount**. Выберите **USD** в **Limit unit** и **Block requests** в **When limit is reached**.

      {{< reuse-image src="img/ui-llm-key-budget.png" srcDark="img/ui-llm-key-budget-dark.png" alt="Панель создания виртуального ключа team-a с суточным бюджетом 0.008 USD каждые 24h и блокировкой запросов" >}}

   4. Раскройте **Model access** и выберите **Selected models**. Введите `gpt-5*` в **Allowed model patterns** и нажмите **Add**.
   5. Нажмите **Save key**.
5. В диалоге **Copy your new API key** нажмите **Done**.
6. Нажмите **New key** и аналогично создайте ключ `team-b` со следующими значениями. Оставьте **Model access** равным **Unrestricted**.
   * **Name**: `team-b`
   * **Key value**: `sk-team-b-xyz789uvw012`
   * **Budget**: `daily-tokens`, `24h`, `250`, **Tokens**, **Audit only**

Интерфейс записывает ту же политику `apiKey`, что и вкладка **Файл конфигурации**, с двумя отличиями. Он сохраняет хеш ключа (`keyHash`) вместо исходного значения, если не выбрано **Store raw key**, и добавляет записи `agentgateway.dev/` в метаданные каждого ключа, например подсказку и время создания. Если в конфигурации нет `config.database`, раздел **Budgets** показывает предупреждение **Database required**.

Возможность сохранения зависит от режима хранения. Подробнее см. [Сохранение изменений из интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Создайте конфигурацию с базой данных, каталогом, аутентификацией по ключу API и бюджетом каждого ключа.

```yaml
cat <<'EOF' > config.yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  database:
    url: sqlite://budgets.db
  modelCatalog:
  - file: ./catalog.json
llm:
  policies:
    apiKey:
      mode: strict
      keys:
      - key: sk-team-a-abc123def456
        metadata:
          name: team-a
        allowedModels:
        - "gpt-5*"
        budgets:
        - name: daily-spend
          limit:
            unit: USD
            amount: 0.008
          window:
            rolling: 24h
          onBudgetExceeded: Block
      - key: sk-team-b-xyz789uvw012
        metadata:
          name: team-b
        budgets:
        - name: lifetime-tokens
          limit:
            unit: Tokens
            amount: 250
          onBudgetExceeded: Audit
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
EOF
```
{{% /tab %}}
{{< /tabs >}}

У ключа `team-a` бюджет в долларах, блокирующий запросы после исчерпания. У ключа `team-b` не задан `window`, поэтому его бюджет токенов никогда не сбрасывается и только регистрирует превышение. Настройки описаны в таблице. Оба лимита малы, чтобы достичь их за несколько запросов. В рабочей среде используйте реалистичные ограничения.

| Параметр | Описание |
| -- | -- |
| `config.database.url` | Строка подключения к базе, хранящей состояние бюджетов. Agentgateway поддерживает SQLite и PostgreSQL. Для бюджета необходимо именно это поле. Без него agentgateway не запускается. Поле `config.logging.database.url` настраивает только журнал запросов. Agentgateway читает `config.database` только при запуске. Если добавить базу и первый бюджет к работающему шлюзу, перечитывание завершится ошибкой `API key budgets require config.database to be configured`. Шлюз продолжит обслуживать запросы с прежней конфигурацией. Перезапустите agentgateway, чтобы применить обе настройки. См. [«Хранение конфигурации»]({{< link-hextra path="/documentation/setup/storage/" >}}). |
| `config.modelCatalog` | Источники каталога для расчёта стоимости запросов. Бюджету `USD` нужна запись для каждой используемой ключом модели. Бюджету `Tokens` каталог не нужен. |
| `key` | Значение ключа API. Задайте разные значения для записей `apiKey.keys`. Для двух записей с одинаковым значением agentgateway оставляет только последнюю с её метаданными и бюджетами. Конфигурация загружается без ошибки и сообщения в журнале. |
| `metadata.name` | Идентифицирует ключ в счётчиках бюджета, журналах и административном API. Обязателен для ключа с бюджетом. |
| `budgets` | Список независимо учитываемых бюджетов. У ключа может быть несколько бюджетов, например часовой и месячный лимиты в долларах. |
| `budgets[].name` | Имя бюджета внутри ключа. Должно быть уникальным среди бюджетов этого ключа. |
| `budgets[].limit.unit` | `USD` для ограничения рассчитанной стоимости или `Tokens` для ограничения токенов. |
| `budgets[].limit.amount` | Максимальное использование бюджета. Сумма `Tokens` должна быть целым числом. Сумма `USD` допускает до девяти знаков после десятичной точки. |
| `budgets[].window` | Необязательный блок окна. Не задавайте его, если использование должно накапливаться без сброса. |
| `budgets[].window.rolling` | Длительность фиксированного окна использования, например `1h`, `24h` или `30d`. Окна отсчитываются от начала эпохи Unix, а не от первого запроса с ключом. Изменение длительности действующего бюджета обнуляет расход. См. [«Как работают окна бюджетов»]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/#how-budget-windows-work" >}}). |
| `budgets[].onBudgetExceeded` | `Block` для отклонения запросов с `429` после превышения лимита или `Audit` для регистрации превышения с пропуском запроса. |
| `allowedModels` | Шаблоны имён моделей для сопоставления с моделью верхнего уровня запроса. Не задавайте поле, чтобы не ограничивать ключ. Подробнее см. [Ограничение доступа к моделям для ключа](#limit-model-access-per-key). |

> [!WARNING]
> Бюджет `USD` ничего не списывает, если каталог не задаёт цены используемых ключом моделей. Agentgateway не сообщает об ошибке. Использование остаётся нулевым, запросы никогда не отклоняются. Перед применением бюджета `USD` убедитесь, что журнал доступа записывает `agw.ai.usage.cost.total` для охватываемого трафика.

### Шаг 3. Запустите agentgateway {#step-3-start-agentgateway}

Если на шаге 2 использован интерфейс, agentgateway уже работает: пропустите этот шаг.

```sh
agentgateway -f config.yaml
```

### Шаг 4. Проверьте доступ к моделям {#step-4-verify-model-access}

1. Отправьте запрос к разрешённой ключу модели и убедитесь в успехе. По тарифам каталога из шага 1 он стоит примерно $0.003 из бюджета ключа $0.008.

   ```sh
   curl -s -o /dev/null -w "%{http_code}\n" http://localhost:4000/v1/chat/completions \
     -H "Authorization: Bearer sk-team-a-abc123def456" \
     -H "Content-Type: application/json" \
     -d '{
       "model": "gpt-5",
       "max_tokens": 100,
       "messages": [{"role": "user", "content": "Hello!"}]
     }'
   ```

   Пример вывода:

   ```
   200
   ```

2. Отправьте запрос к запрещённой ключу модели. Убедитесь, что agentgateway отклоняет его со статусом `403`.

   ```sh
   curl -s http://localhost:4000/v1/chat/completions \
     -H "Authorization: Bearer sk-team-a-abc123def456" \
     -H "Content-Type: application/json" \
     -d '{
       "model": "claude-sonnet-5",
       "max_tokens": 100,
       "messages": [{"role": "user", "content": "Hello!"}]
     }'
   ```

   Пример вывода:

   ```json
   {"error":{"message":"Model is not allowed for this API key","type":"invalid_request_error","code":"model_not_allowed"}}
   ```

   Отклонённый запрос не достигает провайдера, поэтому agentgateway не списывает его из бюджета ключа.

### Шаг 5. Проверьте бюджет в долларах {#step-5-verify-the-dollar-budget}

1. Отправьте ещё три запроса с ключом `team-a`. Каждый стоит примерно $0.003, а на шаге 4 уже потрачено $0.003. Поэтому второй запрос цикла выводит ключ за лимит $0.008.

   ```sh
   for i in 1 2 3; do
     curl -s -o /dev/null -w "request $i: %{http_code}\n" http://localhost:4000/v1/chat/completions \
       -H "Authorization: Bearer sk-team-a-abc123def456" \
       -H "Content-Type: application/json" \
       -d '{
         "model": "gpt-5",
         "max_tokens": 100,
         "messages": [{"role": "user", "content": "Hello!"}]
       }'
   done
   ```

   Второй запрос завершается и доводит итог до $0.00903, поэтому третьим становится первый отклонённый запрос.

   Пример вывода:

   ```
   request 1: 200
   request 2: 200
   request 3: 429
   ```

2. Отправьте ещё один запрос для просмотра тела ошибки.

   ```sh
   curl -s http://localhost:4000/v1/chat/completions \
     -H "Authorization: Bearer sk-team-a-abc123def456" \
     -H "Content-Type: application/json" \
     -d '{
       "model": "gpt-5",
       "max_tokens": 100,
       "messages": [{"role": "user", "content": "Hello!"}]
     }'
   ```

   Пример вывода:

   ```json
   {"error":{"message":"budget exceeded","type":"rate_limit_error","code":"budget_exceeded"}}
   ```

   Ответ также содержит заголовок `retry-after` с числом секунд до окончания текущего окна бюджета. Если у бюджета нет окна, заголовок `retry-after` не отправляется.

   Agentgateway также записывает строку журнала для каждого отклонённого запроса. Бюджет `USD` сообщает суммы в долларах.

   ```
   warn budget API key budget exceeded api_key="team-a" budget="daily-spend" used=0.00903 limit_unit="USD" limit_amount=0.008 exceeded=true
   ```

### Шаг 6. Проверьте использование бюджета {#step-6-check-budget-usage}

1. Проверьте использование бюджета ключа через [agctl]({{< link-hextra path="/documentation/operations/agctl/" >}}). Чтобы перечислить бюджеты всех ключей, не задавайте флаг `--key`.

   ```sh
   agctl standalone budgets --key team-a
   ```

   Значение `USED` выше лимита: запрос, пересёкший лимит, был списан после завершения. Столбец `RESETS` показывает конец текущего окна в местном времени.

   Пример вывода:

   ```text
   KEY     BUDGET       USED      LIMIT   REMAINING  RESETS            STATUS    ACTION
   team-a  daily-spend  $0.00903  $0.008  $0         2026-10-20 20:00  exceeded  block
   ```

2. Для полного состояния бюджета запросите административный API. Ответ добавляет начало и конец окна как временные метки Unix в миллисекундах и время последнего обновления. Чтобы получить все бюджеты, не задавайте параметр `apiKeyName`.

   ```sh
   curl -s "http://localhost:15000/api/budgets/status?apiKeyName=team-a" | jq .
   ```

   Пример вывода:

   ```json
   {
     "observedAt": 1787773624201,
     "budgets": [
       {
         "apiKeyName": "team-a",
         "name": "daily-spend",
         "limit": {
           "unit": "USD",
           "amount": "0.008"
         },
         "usage": {
           "used": "0.00903",
           "remaining": "0",
           "exceeded": true
         },
         "window": {
           "start": 1787702400000,
           "end": 1787788800000,
           "durationMs": 86400000,
           "expired": false
         },
         "onBudgetExceeded": "Block",
         "updatedAt": 1787773623159
       }
     ]
   }
   ```

Команда `agctl standalone budgets` и API только показывают использование. Для изменения бюджета [обновите ключ через agctl]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/#agctl-update" >}}), отредактируйте файл конфигурации или используйте встроенный [интерфейс]({{< link-hextra path="/documentation/setup/ui/" >}}) на той же странице **LLM > Virtual API Keys** со списком ключей.

### Шаг 7. Попробуйте бюджет токенов {#step-7-try-a-token-budget}

Ключ `team-b` из шага 2 ограничивает токены, а не доллары. Бюджет не задаёт `window` и использует действие `Audit`. Без окна использование накапливается и никогда не сбрасывается. Бюджет `Audit` записывает использование и превышение в журнал, но никогда не отклоняет запросы.

1. Отправьте четыре запроса с ключом `team-b`. Каждый использует 101 токен, поэтому четыре запроса превышают лимит 250 токенов.

   ```sh
   for i in 1 2 3 4; do
     curl -s -o /dev/null -w "request $i: %{http_code}\n" http://localhost:4000/v1/chat/completions \
       -H "Authorization: Bearer sk-team-b-xyz789uvw012" \
       -H "Content-Type: application/json" \
       -d '{
         "model": "gpt-5",
         "max_tokens": 100,
         "messages": [{"role": "user", "content": "Hello!"}]
       }'
   done
   ```

   Все запросы успешны, даже после превышения лимита.

   Пример вывода:

   ```
   request 1: 200
   request 2: 200
   request 3: 200
   request 4: 200
   ```

2. Проверьте журналы шлюза. Шлюз записывает каждый запрос, полученный при превышенном бюджете, поэтому в системе журналирования можно настроить уведомления по цели `budget`. Бюджет `Tokens` сообщает суммы в целых токенах. При запросе API для этого бюджета `window.end` и `window.durationMs` равны `null`.

   ```
   warn budget API key budget exceeded api_key="team-b" budget="lifetime-tokens" used=303 limit_unit="Tokens" limit_amount=250 exceeded=true
   ```

## Ограничение доступа к моделям для ключа {#limit-model-access-per-key}

Поле `allowedModels` ограничивает модель верхнего уровня, которую может запросить ключ API. Серверные инструменты провайдера, например инструмент advisor Anthropic, могут использовать модели вне списка. Поле не зависит от бюджетов, не требует базы данных или каталога и может применяться отдельно.

{{< tabs >}}
{{% tab name="Интерфейс" %}}
1. Откройте **LLM** > **Virtual API Keys** и нажмите значок **Edit key** для ключа `team-a`. Для создания ключа нажмите **New key**.
2. Раскройте **Model access** и выберите **Selected models**.
3. Введите `gpt-5*` в **Allowed model patterns** и нажмите **Add**. Так же добавьте `claude-sonnet-5`.

   {{< reuse-image src="img/ui-llm-key-model-access.png" srcDark="img/ui-llm-key-model-access-dark.png" alt="Панель создания виртуального ключа с доступом только к моделям gpt-5* и claude-sonnet-5" >}}

4. Нажмите **Save key**.

Варианты **Access mode** соответствуют значениям следующей таблицы. **Unrestricted** не задаёт поле, **Deny all** записывает пустой список.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
llm:
  policies:
    apiKey:
      mode: strict
      keys:
      - key: sk-team-a-abc123def456
        metadata:
          name: team-a
        allowedModels:
        - "gpt-5*"
        - claude-sonnet-5
```
{{% /tab %}}
{{< /tabs >}}

Каждая запись — точное имя модели или шаблон с одним подстановочным символом `*`, например префикс `gpt-5*` или суффикс `*-mini`. Если модель верхнего уровня не совпадает со списком, agentgateway отклоняет запрос до обращения к провайдеру. Ответ содержит HTTP-статус `403` и код `model_not_allowed`.

О создании ключа с ограничениями моделей и бюджетом из командной строки см. [Настройка виртуальных ключей (agctl)]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/#agctl-create" >}}).

| Значение | Результат |
| -- | -- |
| Поле отсутствует | Ключ может запрашивать любую модель верхнего уровня, доступную через шлюз. Это поведение по умолчанию. |
| Пустой список | Ключ не может запрашивать ни одну модель верхнего уровня. Agentgateway отклоняет все запросы LLM с этим ключом. |
| `["*"]` | Ключ может запрашивать любую модель верхнего уровня. `*` нельзя сочетать с другим шаблоном. |

Поле также фильтрует список моделей, видимый ключу. Запрос к `/v1/models` возвращает только разрешённые модели. Например, шлюз именует три модели отдельно, а не шаблоном `"*"` из шага 2.

```yaml
llm:
  models:
  - name: gpt-5
    # ...
  - name: gpt-5-mini
    # ...
  - name: claude-sonnet-5
    # ...
```

Ключ с `allowedModels: ["gpt-5*"]` видит `gpt-5` и `gpt-5-mini`. Ключ без `allowedModels` видит все три. Ключ с пустым списком не видит ни одной.

Для подстановочных имён, например `"*"`, agentgateway перечисляет соответствующие идентификаторы моделей из каталога и проверяет каждый по `allowedModels`. При `llm.discovery: disabled` он выводит сам шаблон. Подробнее см. [Раскрытие подстановок]({{< link-hextra path="/documentation/llm/api-types/models/#wildcard-expansion" >}}).

<!-- TODO troubleshooting

## Устранение неполадок {#troubleshooting}

### Бюджет в долларах никогда не отклоняет запросы {#a-dollar-budget-never-rejects-a-request}

**Что происходит:**

Бюджет `USD` остаётся на нуле, а запросы продолжают возвращать `200`. Административный API сообщает `"used": "0"` для бюджета.

**Причина:**

Ни один каталог стоимости не задаёт цену используемой ключом модели, поэтому agentgateway нечего списывать. Об ошибке не сообщается.

**Как исправить:**

1. Добавьте запись каталога для каждой доступной ключу модели, как на шаге 1.
2. Убедитесь, что журнал доступа записывает `agw.ai.usage.cost.total`.

Недопустимый файл каталога вызывает только предупреждение при запуске: также проверьте журналы на `model catalog load failed`. Для ограничения использования без каталога применяйте бюджет `Tokens`.

### Agentgateway отказывается запускаться {#agentgateway-refuses-to-start}

**Что происходит:**

Agentgateway завершается при запуске с одной из следующих ошибок.

```
Error: API key budgets require config.database to be configured
```

```
Error: API keys with budgets must have a metadata.name
```

**Причина:**

Бюджет хранит текущий счётчик в базе данных и идентифицирует ключ по имени. Оба обязательны.

**Как исправить:**

1. Добавьте `config.database.url` в конфигурацию.
2. Добавьте `metadata.name` каждому ключу с бюджетом.

### Использование выше лимита {#usage-is-higher-than-the-limit}

**Что происходит:**

Административный API сообщает значение `used` выше `amount` бюджета.

**Причина:**

Agentgateway списывает использование после возврата ответа LLM, поэтому запрос, пересёкший лимит, списывается целиком. Несколько реплик увеличивают превышение: каждая сбрасывает счётчик в базу данных раз в пять секунд, и всплеск запросов может расходовать бюджет по устаревшему счётчику.

**Как исправить:**

Это ожидаемое поведение. Задайте лимит ниже требуемого потолка с запасом на самый большой ожидаемый ответ.

-->

## Очистка {#clean-up}

1. Остановите agentgateway сочетанием `Ctrl+C`.
2. Удалите базу бюджетов, каталог и файл конфигурации.

   ```sh
   rm -f budgets.db catalog.json config.yaml
   ```

## Следующие шаги {#whats-next}

- Вместо этого ограничьте токены корзиной через [бюджеты токенов с ограничением частоты]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/rate-limit/" >}}).
- Оцените стоимость трафика с [каталогом стоимости моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}).
- Изучите поля политики ключей в разделе [Аутентификация по ключу API]({{< link-hextra path="/documentation/configuration/security/authentication/apikey-authn/" >}}).
