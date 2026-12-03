---
title: Ограничение частоты запросов
weight: 10
description: "Соблюдайте бюджеты и лимиты расходов для ключей, контролируя число запросов и использование токенов."
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

Ограничивайте частоту запросов для соблюдения бюджетов и расходов ключей: контролируйте число запросов и использование токенов маршрута. Лимиты токенов ограничивают потребление по пользователям, ключам API или временным окнам. Вместе с аутентификацией ключом API и наблюдаемостью это обеспечивает управление виртуальными ключами.

Ограничения частоты учитывают запросы или токены за определённый период. Чтобы ограничить число запросов и соединений, обрабатываемых одновременно, используйте [«Ограничения соединений»]({{< link-hextra path="/documentation/configuration/resiliency/connection-limits/" >}}).

## Типы ограничений {#rate-limit-types}

Agentgateway предоставляет два типа ограничений:

**Локальные ограничения** работают в памяти: счётчики не разделяются между репликами agentgateway и не сохраняются при перезапуске. Накладные расходы минимальны, но этот вариант не подходит для точных глобальных счётчиков или длинных окон, например месячных.

**Удалённые ограничения** хранят счётчики во внешнем подключаемом хранилище, обеспечивая общее состояние реплик agentgateway. Управление через [Envoy Rate Limit gRPC service](https://www.envoyproxy.io/docs/envoy/latest/api-v3/service/ratelimit/v3/rls.proto) позволяет использовать существующие сервисы для Envoy. Проект Envoy предоставляет пример [сервиса ограничений](https://github.com/envoyproxy/ratelimit).

## Режимы ограничения {#rate-limit-modes}

Помимо простого ограничения числа запросов, agentgateway ограничивает *токены* при [работе с LLM]({{< link-hextra path="/documentation/llm/" >}}).

### Ограничение числа запросов {#request-based-rate-limits}

По умолчанию agentgateway ограничивает запросы: каждый расходует одну единицу ёмкости.

Для явного ограничения числа запросов задайте тип `requests`, как в следующем примере.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Следующие действия добавляют политику `localRateLimit` из примера **Упрощённая конфигурация (LLM)** вкладки **Файл конфигурации**.

1. Создайте конфигурацию с моделью LLM без политики ограничения частоты. Политику вы добавите через веб-интерфейс.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   ```
2. Запустите agentgateway с этой конфигурацией.
3. Откройте [http://localhost:15000/ui/llm/policies](http://localhost:15000/ui/llm/policies) (**LLM** > **Policies**) и нажмите **Local rate limit**.
4. Заполните форму.
   1. **Limit type**: оставьте **Requests**.
   2. **Fill interval**: `60s`
   3. **Max tokens**: `10`
   4. **Tokens per fill**: `1`

   {{< reuse-image src="img/ui-llm-policy-local-rate-limit.png" srcDark="img/ui-llm-policy-local-rate-limit-dark.png" alt="Панель Local rate limit с типом Requests, интервалом 60s, максимумом 10 токенов и пополнением по 1 токену" >}}

5. Нажмите **Save policy**.

Веб-интерфейс не записывает `type: requests`, поскольку это тип по умолчанию. Форма редактирует одно правило без `key`. Для дополнительных правил или лимитов ключей используйте **Raw** (`<>`) в заголовке панели либо вкладку **Файл конфигурации**.

Локальную политику также можно добавить в **MCP** > **Policies** или **Route policies** именованного маршрута в **Traffic** > **Routes**.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    localRateLimit:
    - maxTokens: 10
      tokensPerFill: 1
      fillInterval: 60s
      type: requests
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```
{{< /tab >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    localRateLimit:
    - maxTokens: 10
      tokensPerFill: 1
      fillInterval: 60s
      type: requests
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{< /tab >}}
{{< tab name="На основе маршрутов" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- policies:
    localRateLimit:
    - maxTokens: 10
      tokensPerFill: 1
      fillInterval: 60s
      type: requests
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< tab name="Пример traffic-ratelimiting-local" >}}
Исполняемый пример конфигурации на основе маршрутов см. в [`traffic-ratelimiting-local`](https://github.com/agentgateway/agentgateway/tree/v1.8.0/examples/traffic-ratelimiting-local) репозитория agentgateway.

{{% github-yaml url="https://raw.githubusercontent.com/agentgateway/agentgateway/v1.8.0/examples/traffic-ratelimiting-local/config.yaml" %}}
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

### Ограничение токенов {#token-based-rate-limits}

При ограничении токенов каждый токен промпта или генерации расходует одну единицу ёмкости. Число токенов генерации неизвестно при отправке запроса, что усложняет расчёт. Поэтому agentgateway проверяет лимиты в два этапа: при запросе и при ответе.

Для ограничения токенов задайте тип `tokens`. Здесь показана только политика `localRateLimit`; привяжите её к маршруту по полным примерам раздела [Конфигурация](#configuration).

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте панель **Local rate limit**, например в **LLM** > **Policies**.
2. Выберите **Tokens** в **Limit type**.
3. Заполните остальные поля.
   1. **Fill interval**: `60s`
   2. **Max tokens**: `10`
   3. **Tokens per fill**: `1`
4. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
localRateLimit:
- maxTokens: 10
  tokensPerFill: 1
  fillInterval: 60s
  type: tokens
```
{{% /tab %}}
{{< /tabs >}}

#### При запросе {#at-request-time}

{{< reuse "agw-docs/snippets/ratelimit-requesttime.md" >}}

#### При ответе {#at-response-time}

{{< reuse "agw-docs/snippets/ratelimit-responsetime.md" >}}

Входной счётчик, списываемый с лимита, включает чтение и запись кэша промптов провайдера. Провайдеры по-разному учитывают кэш, поэтому agentgateway сначала нормализует число. У провайдеров, исключающих кэш, например Anthropic и Amazon Bedrock, запрос с большой долей кэша расходует больше ёмкости, чем их исходный счётчик. Подробнее см. [Поля использования токенов]({{< link-hextra path="/documentation/llm/observability/#token-usage-fields" >}}).

## Конфигурация {#configuration}

### Локальные ограничения {#local}

Локальное ограничение использует алгоритм [корзины токенов](https://en.wikipedia.org/wiki/Token_bucket).

|Поле|Значение|
|-|-|
|`maxTokens`|Максимальная и начальная ёмкость корзины|
|`fillInterval`|Частота пополнения корзины|
|`tokensPerFill`|Количество токенов за одно пополнение|
|`type`|Тип ограничения: `requests` для запросов или `tokens` для токенов. |
|`key`|Необязательное выражение CEL, выбирающее корзину запроса, например `jwt.sub` для лимита пользователя. Каждое уникальное значение получает отдельную корзину с заданными лимитами. Без поля все запросы правила используют одну корзину. См. [Лимиты ключей](#per-key).|

В следующем примере разрешены 5000 токенов LLM в час и 60 запросов в секунду. Лимит `tokens` учитывает и отклоняет запросы только на маршруте с бэкендом провайдера LLM, поэтому в примерах для MCP и конфигурации маршрутов есть только лимит `requests`. См. [«Несколько лимитов»](#multiple-limits).

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    localRateLimit:
    - maxTokens: 5000
      # Every hour, refill 5000 tokens
      tokensPerFill: 5000
      fillInterval: 1h
      type: tokens
    - maxTokens: 60
      # Every second, refill 1 token
      tokensPerFill: 1
      fillInterval: 1s
      type: requests
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```
{{< /tab >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    localRateLimit:
    - maxTokens: 60
      # Every second, refill 1 token
      tokensPerFill: 1
      fillInterval: 1s
      type: requests
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{< /tab >}}
{{< tab name="На основе маршрутов" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- policies:
    localRateLimit:
    - maxTokens: 60
      # Every second, refill 1 token
      tokensPerFill: 1
      fillInterval: 1s
      type: requests
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}

> [!NOTE]
> Термин «токены» имеет два значения. В `maxTokens` и `tokensPerFill` это единицы счётчика корзины. Каждая единица разрешает один токен LLM или один запрос HTTP в зависимости от `type`.

#### Несколько лимитов {#multiple-limits}

Поле `localRateLimit` принимает список, поэтому на одном маршруте можно задать несколько лимитов, например `requests` и `tokens`. У каждого лимита своя корзина. Agentgateway разрешает запрос, только если во всех применимых корзинах достаточно токенов. Если хотя бы одна корзина пуста, шлюз отклоняет запрос с ответом `429`.

Применимые лимиты зависят от бэкенда маршрута.

* Лимиты `requests` действуют для всех запросов.
* Лимиты `tokens` действуют только для запросов на маршруте с бэкендом провайдера LLM. Только у таких запросов есть количество токенов LLM. На маршруте к бэкенду HTTP или MCP agentgateway пропускает лимиты `tokens`, поэтому они не учитывают и не отклоняют запросы. Используйте для таких маршрутов `type: requests`.

Agentgateway проверяет лимиты в следующем порядке.

1. Когда приходит запрос, agentgateway берёт один токен из корзины каждого лимита `requests`. Если какая-либо корзина пуста, agentgateway отклоняет запрос и возвращает токены в корзины, из которых уже взял их. Отклонённый запрос не расходует ни один лимит `requests`.
2. На маршруте LLM agentgateway затем проверяет каждый лимит `tokens`.
   * Без `tokenize` лимит `tokens` отклоняет запрос, только если корзина пуста. После завершения ответа agentgateway списывает число токенов, сообщённое моделью.
   * При `tokenize` agentgateway списывает расчётное число входных токенов. Если в корзине осталось меньше токенов, чем рассчитано, лимит отклоняет запрос.

   Если лимит `tokens` отклоняет запрос, agentgateway возвращает токены в корзины остальных лимитов `tokens`, из которых они уже были взяты. Токены первого шага не возвращаются. Отклонённый запрос расходует каждый лимит `requests`.

Например, упрощённая конфигурация LLM в разделе [«Локальные ограничения»](#local) задаёт лимит `tokens` в 5000 токенов LLM в час и лимит `requests` в 60 запросов. Когда 5000 токенов LLM исчерпаны, agentgateway отклоняет последующие запросы до следующего пополнения через час. Каждый отклонённый запрос всё равно расходует один токен из корзины `requests`.

#### Лимиты ключей {#per-key}

По умолчанию все запросы правила используют одну корзину, и самый активный клиент может исчерпать общий лимит. Для отдельных лимитов задайте `key` выражением CEL. Каждое уникальное значение получает свою корзину с лимитами правила. Так можно ограничивать пользователей, команды или модели без внешнего сервера.

Следующий пример основан на [аутентификации ключом API]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}) и даёт каждому виртуальному ключу бюджет 1,000 токенов LLM в час и лимит 60 запросов в минуту.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    apiKey:
      mode: strict
      keys:
      - key: sk-alice-abc123def456
        metadata:
          user: alice
      - key: sk-bob-xyz789uvw012
        metadata:
          user: bob
    localRateLimit:
    # Each API key gets its own budget of 1000 tokens per hour.
    - maxTokens: 1000
      tokensPerFill: 1000
      fillInterval: 1h
      type: tokens
      key: apiKey.user
    # Each API key also gets its own limit of 60 requests per minute.
    - maxTokens: 60
      tokensPerFill: 60
      fillInterval: 60s
      type: requests
      key: apiKey.user
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```

Выражение читает любые данные контекста запроса. Типичные ключи: `jwt.sub` для пользователя, `jwt.team` для команды, `jwt.sub + "/" + llm.requestModel` для отдельного лимита пользователя на каждую модель.

Перед заданием ключа учитывайте следующее.

* **Доступные данные**: в запросах LLM ключи `requests` и `tokens` читают `llm.requestModel` и `llmRequest` (разобранное тело). Для подсчёта по моделям используйте `llm.requestModel`. См. [Переменные и функции]({{< link-hextra path="/reference/cel/variables/" >}}).
* **Запросы без значения**: пустой ключ или ошибка выражения направляют запросы в одну общую корзину. Пустой ключ не освобождает от лимита. Для ограничения части запросов используйте [условные политики]({{< link-hextra path="/documentation/configuration/policies/conditional-policies/" >}}).
* **Число и расположение корзин**: {{< reuse "agw-docs/snippets/ratelimit-key-buckets.md" >}} Для общей квоты нескольких экземпляров используйте [удалённые ограничения](#remote).

#### Ограничения MCP по клиентам и инструментам {#per-key-mcp}

Чтобы задать для каждого клиента отдельный лимит на каждый инструмент MCP, объедините условное правило с ключом. В примере учитываются только запросы `tools/call`: после исчерпания лимита клиенты по-прежнему могут инициализировать сеанс и перечислять инструменты. Ключ объединяет клиента из метаданных ключа API с целью и именем инструмента. Для каждого значения создаётся корзина на два вызова в минуту.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  prefixMode: always
  policies:
    apiKey:
      mode: strict
      keys:
      - key: alice-key
        metadata:
          client: alice
      - key: bob-key
        metadata:
          client: bob
    localRateLimit:
      conditional:
      - condition: 'mcp.methodName == "tools/call"'
        type: requests
        maxTokens: 2
        tokensPerFill: 2
        fillInterval: 60s
        key: 'apiKey.client + "/" + mcp.tool.target + "/" + mcp.tool.name'
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["-y", "@modelcontextprotocol/server-everything"]
```

Когда Alice вызывает `everything_echo` третий раз за минуту, шлюз возвращает результат инструмента с `isError: true`. Вызовы Bob и вызовы других инструментов Alice продолжают работать. Два ключа API с одинаковыми метаданными `client` используют один лимит.

```json
{"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"rate limit exceeded (retry after 59s; limit 2, remaining 0)"}],"isError":true}}
```

Если ключ вызова не вычисляется, например при вызове неизвестного инструмента, используется одна корзина для всех клиентов.

| Поле | Описание |
|-------|-------------|
| `prefixMode` | Способ включения имени цели в имена инструментов при объединении целей. В режиме `always` agentgateway добавляет имя цели к каждому инструменту, например `everything_echo`, даже при одной цели. |
| `apiKey.mode` | Обработка запросов без действительного ключа API. В режиме `strict` они отклоняются. |
| `apiKey.keys[].key` | Ключ API, отправляемый клиентом как bearer-токен. |
| `apiKey.keys[].metadata` | Значения, которые agentgateway добавляет к запросам с ключом. Выражения CEL читают их как `apiKey.<name>`, например `apiKey.client`. |
| `localRateLimit.conditional[].condition` | Выражение CEL, выбирающее учитываемые запросы. Здесь учитываются только `tools/call`. |
| `localRateLimit.conditional[].type` | Что учитывает корзина. Для вызовов MCP используйте `requests`. |
| `localRateLimit.conditional[].maxTokens` | Ёмкость корзины: число вызовов, которое клиент может выполнить подряд, пока корзина полна. |
| `localRateLimit.conditional[].tokensPerFill` | Число вызовов, добавляемых в корзину за каждый интервал `fillInterval`. |
| `localRateLimit.conditional[].fillInterval` | Интервал пополнения корзины. |
| `localRateLimit.conditional[].key` | Выражение CEL. У каждого уникального значения своя корзина. Здесь ключ состоит из клиента, цели инструмента и имени инструмента. |

### Удалённые ограничения {#remote}

Удалённые ограничения не задаются непосредственно в agentgateway. В нём настраиваются подключение к внешнему серверу и отправляемые дескрипторы. Сервер определяет и применяет соответствующие дескрипторам лимиты.

#### Развёртывание сервера ограничений {#deploy-a-rate-limit-server}

Agentgateway подключается к любому серверу с [Envoy Rate Limit gRPC service](https://www.envoyproxy.io/docs/envoy/latest/api-v3/service/ratelimit/v3/rls.proto). Проект Envoy предоставляет эталонный сервер [`ratelimit`](https://github.com/envoyproxy/ratelimit) со счётчиками в Redis. Если совместимый сервис уже работает, перейдите к [Подключению agentgateway](#connect-agentgateway-to-the-rate-limit-server) и укажите его в `host`.

Следующий пример запускает сервер `ratelimit` и хранилище Redis локально через Docker Compose.

1. Создайте конфигурацию сервера ограничений. `domain` и каждый `key` дескриптора должны совпадать с отправляемыми agentgateway значениями из следующего раздела. Пример ограничивает каждую `organization` значением 5,000 запросов в час.

   ```yaml
   # ratelimit-config/config.yaml
   domain: example.com
   descriptors:
     - key: organization
       rate_limit:
         unit: hour
         requests_per_unit: 5000
   ```

2. Создайте Docker Compose для сервера ограничений и Redis. Сервер загружает все `*.yaml` в смонтированном каталоге конфигурации и обслуживает gRPC API на порту `8081`.

   ```yaml
   # docker-compose.yaml
   services:
     redis:
       image: redis:8-alpine
       ports: ["6379:6379"]

     ratelimit:
       image: envoyproxy/ratelimit:master
       depends_on: [redis]
       ports:
         - "8081:8081"   # gRPC port that agentgateway connects to
       environment:
         USE_STATSD: "false"
         LOG_LEVEL: debug
         REDIS_SOCKET_TYPE: tcp
         REDIS_URL: redis:6379
         RUNTIME_ROOT: /data
         RUNTIME_SUBDIRECTORY: ratelimit
         RUNTIME_WATCH_ROOT: "false"
       volumes:
         - ./ratelimit-config:/data/ratelimit/config
   ```

3. Запустите сервер.

   ```sh
   docker compose up -d
   ```

4. Убедитесь, что сервер работает. Контейнер `ratelimit` записывает загруженные дескрипторы в журнал.

   ```sh
   docker compose logs ratelimit
   ```

> [!NOTE]
> При `LOG_LEVEL: debug` сервер записывает каждый дескриптор от agentgateway во время запроса. Это самый быстрый способ проверить совпадение `domain` и ключей с обеих сторон.

#### Подключение agentgateway к серверу ограничений {#connect-agentgateway-to-the-rate-limit-server}

После запуска сервера настройте подключение agentgateway и отправляемые дескрипторы. Каждое значение дескриптора — [выражение CEL]({{< link-hextra path="/documentation/configuration/traffic-management/transformations" >}}). Подключение настраивается через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Следующие действия добавляют политику `remoteRateLimit` из примера **Упрощённая конфигурация (LLM)** вкладки **Файл конфигурации**.

1. Создайте конфигурацию с моделью LLM без ограничений частоты и запустите с ней agentgateway.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   ```
2. Откройте [http://localhost:15000/ui/llm/policies](http://localhost:15000/ui/llm/policies) (**LLM** > **Policies**) и нажмите **Remote rate limit**.
3. Заполните поля раздела **Service**.
   1. **Domain**: `example.com`. Домен должен совпадать с доменом сервера ограничений.
   2. **Failure mode**: оставьте **Fail closed**.
   3. **Host**: замените стандартный хост на `localhost:8081`, адрес сервера ограничений.
4. В **Descriptors** настройте **Descriptor 1**.
   1. Выберите **Tokens** в **Type**.
   2. Дважды нажмите **Add entry**, чтобы в дескрипторе было три записи.
   3. Введите следующие ключи и выражения CEL в **Entries**, заменив пример первой строки.

      | Ключ | Выражение |
      |-----|------------|
      | `some-static-value` | `"something"` |
      | `organization` | `request.headers["x-organization"]` |
      | `authenticated` | `has(jwt.sub)` |

5. Нажмите **Save policy**.

Удалённую политику также можно добавить в **MCP** > **Policies** или **Route policies** именованного маршрута в **Traffic** > **Routes**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    remoteRateLimit:
      # The address to access the rate limit server
      host: localhost:8081
      # Arbitrary 'domain' to match limits on the rate limit server
      domain: example.com
      descriptors:
      # Rate limit requests based on a header, whether the user is authenticated, and a static value (used to match a specific rate limit rule on the rate limit server)
      - entries:
        - key: some-static-value
          value: '"something"'
        - key: organization
          value: 'request.headers["x-organization"]'
        - key: authenticated
          value: 'has(jwt.sub)'
        type: tokens # or 'requests'
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```
{{< /tab >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    remoteRateLimit:
      # The address to access the rate limit server
      host: localhost:8081
      # Arbitrary 'domain' to match limits on the rate limit server
      domain: example.com
      descriptors:
      # Rate limit requests based on a header, whether the user is authenticated, and a static value (used to match a specific rate limit rule on the rate limit server)
      - entries:
        - key: some-static-value
          value: '"something"'
        - key: organization
          value: 'request.headers["x-organization"]'
        - key: authenticated
          value: 'has(jwt.sub)'
        type: requests
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{< /tab >}}
{{< tab name="На основе маршрутов" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- policies:
    remoteRateLimit:
      # The address to access the rate limit server
      host: localhost:8081
      # Arbitrary 'domain' to match limits on the rate limit server
      domain: example.com
      descriptors:
      # Rate limit requests based on a header, whether the user is authenticated, and a static value (used to match a specific rate limit rule on the rate limit server)
      - entries:
        - key: some-static-value
          value: '"something"'
        - key: organization
          value: 'request.headers["x-organization"]'
        - key: authenticated
          value: 'has(jwt.sub)'
        type: requests
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

Каждое значение дескриптора — [выражение CEL]({{< link-hextra path="/documentation/configuration/traffic-management/transformations" >}}).

Agentgateway отправляет дескриптор `tokens` серверу ограничений только для запросов на маршруте с бэкендом провайдера LLM. Только у таких запросов есть число токенов LLM. На маршруте к бэкенду HTTP или MCP agentgateway не отправляет дескриптор `tokens`, поэтому сервер не учитывает и не отклоняет такие запросы по нему. Используйте `type: requests` для этих маршрутов.

Полный запускаемый пример с конфигурацией сервиса ограничений Envoy и командами Docker для его запуска с Redis приведён в [примере `traffic-ratelimiting-global`](https://github.com/agentgateway/agentgateway/tree/v1.8.0/examples/traffic-ratelimiting-global) репозитория agentgateway.

{{% details title="Конфигурация примера traffic-ratelimiting-global" closed="true" %}}
{{% github-yaml url="https://raw.githubusercontent.com/agentgateway/agentgateway/v1.8.0/examples/traffic-ratelimiting-global/config.yaml" %}}

Пример также задаёт лимиты на стороне сервера:

{{% github-yaml url="https://raw.githubusercontent.com/agentgateway/agentgateway/v1.8.0/examples/traffic-ratelimiting-global/ratelimit-config.yaml" %}}
{{% /details %}}

#### Учёт запросов без поля {#descriptor-fallbacks}

Agentgateway отправляет дескриптор, только если все его записи вычисляются. Если запись читает отсутствующий в запросе заголовок, утверждение или поле метаданных, agentgateway пропускает весь дескриптор. Если не осталось ни одного дескриптора, agentgateway не вызывает сервер ограничений и запрос не ограничивается. Ключ `key` локального ограничения работает иначе: такие запросы расходуют одну общую корзину.

Чтобы учитывать все запросы, задайте для каждой записи резервное значение на случай отсутствия поля. В следующем примере запросы без заголовка `x-organization` учитываются для одной общей организации `unknown`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- policies:
    remoteRateLimit:
      host: localhost:8081
      domain: example.com
      descriptors:
      - entries:
        - key: organization
          # Requests without the header count against one shared "unknown" organization.
          value: '"x-organization" in request.headers ? request.headers["x-organization"] : "unknown"'
        type: requests
  backends:
  - host: localhost:8080
```

| Поле | Описание |
|-------|-------------|
| `remoteRateLimit.host` | Адрес сервера ограничений. |
| `remoteRateLimit.domain` | Домен ограничений на сервере. Значение должно совпадать с `domain` в конфигурации сервера ограничений. |
| `remoteRateLimit.descriptors[].entries[].key` | Ключ дескриптора для сопоставления на сервере, здесь `organization`. |
| `remoteRateLimit.descriptors[].entries[].value` | Выражение CEL для значения дескриптора. Проверка `in` возвращает значение заголовка `x-organization`, если он есть, и резервное значение `unknown`, если его нет. |
| `remoteRateLimit.descriptors[].type` | Что учитывает дескриптор. Для запросов HTTP используйте `requests`. |

#### Расчёт лимита для каждого запроса {#limit-override}

Сервер ограничений по умолчанию хранит лимит каждого дескриптора в блоке `rate_limit` собственной конфигурации. Чтобы передавать лимит в запросе, задайте `limitOverride` в дескрипторе. Agentgateway вычисляет выражение CEL для каждого запроса и передаёт результат вместе с дескриптором. Сервер использует полученный лимит вместо значения `rate_limit` для этого дескриптора. Поле подходит для лимита, зависящего от клиента, например тарифа в заголовке или утверждении JWT.

Выражение должно вернуть объект с полями `unit` и `requestsPerUnit`. В примере организациям на тарифе gold разрешены три запроса в минуту, а остальным — один. Собственный лимит сервера для `organization` не действует.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- policies:
    remoteRateLimit:
      host: localhost:8081
      domain: example.com
      descriptors:
      - entries:
        - key: organization
          value: '"x-organization" in request.headers ? request.headers["x-organization"] : "unknown"'
        # Organizations on the gold plan get 3 requests per minute, every other organization 1.
        limitOverride: '"x-plan" in request.headers && request.headers["x-plan"] == "gold" ? {"unit": "minute", "requestsPerUnit": 3} : {"unit": "minute", "requestsPerUnit": 1}'
        type: requests
  backends:
  - host: localhost:8080
```

| Поле | Описание |
|-------|-------------|
| `remoteRateLimit.descriptors[].limitOverride` | Необязательное выражение CEL, возвращающее лимит дескриптора как объект с `unit` и `requestsPerUnit`, например `{"unit": "minute", "requestsPerUnit": 5}`. Допустимые значения `unit`: `second`, `minute`, `hour`, `day`, `month` и `year`. Сервер ограничений применяет этот лимит вместо собственного для дескриптора. Поле задаёт лимит. Чтобы задать расход на запрос, используйте `cost`. |

Сервер ограничений применяет переопределение, даже если ни одно его правило не совпадает с дескриптором. Однако домен должен быть задан в конфигурации сервера. Эталонный сервер Envoy `ratelimit` [игнорирует дескрипторы для неизвестных доменов](https://github.com/envoyproxy/ratelimit/blob/0060f4cc34b16e5f7d7669b0885e29b293dd9d85/src/config/config_impl.go#L463-L469), поэтому переопределение не действует. Пример конфигурации сервера с доменом `example.com` см. в разделе [«Развёртывание сервера ограничений»](#deploy-a-rate-limit-server).

Если выражение `limitOverride` не возвращает допустимый лимит, agentgateway пропускает весь дескриптор. Запрос не ограничивается по этому дескриптору даже собственным правилом сервера. Ошибка проявляется в разные моменты в зависимости от причины.

* **Недопустимое выражение CEL**: agentgateway отклоняет конфигурацию при загрузке.
* **Отсутствующее в запросе поле**, например заголовок: agentgateway пропускает дескриптор только для этого запроса. Проверяйте наличие необязательных значений, как в примере с `in`.
* **Допустимое выражение с недопустимым лимитом**, например ошибочным `unit`: agentgateway не обнаруживает ошибку при загрузке и пропускает дескриптор для каждого запроса.

#### Ограничение вызовов инструментов MCP {#mcp-tools}

Каждое сообщение MCP, например `initialize`, `tools/list` или `tools/call`, передаётся отдельным запросом HTTP. Лимит на маршруте MCP учитывает каждое сообщение. Чтобы ограничивать только вызовы инструментов, отдельно для каждого инструмента, добавьте в дескриптор цель и имя инструмента. Цель нужна, чтобы различать одноимённые инструменты у разных целей. На маршруте MCP дескриптор может читать разобранный запрос через переменную `mcp`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- policies:
    remoteRateLimit:
      host: localhost:8081
      domain: mcp-tools
      descriptors:
      - entries:
        # "<target>/<tool>" for a tools/call request, and "none" for other MCP methods.
        - key: tool
          value: 'mcp.methodName == "tools/call" ? mcp.tool.target + "/" + mcp.tool.name : "none"'
        type: requests
  backends:
  - mcp:
      targets:
      - name: everything
        stdio:
          cmd: npx
          args: ["@modelcontextprotocol/server-everything"]
```

| Поле | Описание |
|-------|-------------|
| `remoteRateLimit.host` | Адрес сервера ограничений. |
| `remoteRateLimit.domain` | Домен ограничений на сервере, здесь `mcp-tools`. |
| `remoteRateLimit.descriptors[].entries[].key` | Ключ дескриптора для сопоставления на сервере, здесь `tool`. |
| `remoteRateLimit.descriptors[].entries[].value` | Выражение CEL для значения дескриптора. Для запроса `tools/call` значение состоит из цели и имени инструмента, например `everything/echo`. Для других методов MCP значение равно `none`. |
| `remoteRateLimit.descriptors[].type` | Что учитывает дескриптор. Для вызовов MCP используйте `requests`. |
| `backends[].mcp.targets` | Серверы MCP на маршруте. Здесь одна цель `stdio` с именем `everything`. |

На сервере ограничений задайте лимит для каждого инструмента, который нужно ограничить. В следующем примере разрешён один вызов инструмента `echo` цели `everything` в минуту. Другие инструменты и запросы со значением `none` не соответствуют ни одному правилу и не ограничиваются. Если agentgateway не может разобрать запрос как сообщение MCP или инструмент не существует, дескриптор не отправляется и запрос также не ограничивается.

```yaml
# ratelimit-config/mcp-tools.yaml
domain: mcp-tools
descriptors:
  - key: tool
    value: everything/echo
    rate_limit:
      unit: minute
      requests_per_unit: 1
```

При втором вызове инструмента `echo` за минуту клиент получает результат с `isError: true`. См. [«Ответы при превышении лимита»](#limited-responses).

Локальный вариант с отдельным лимитом для каждого клиента и инструмента описан в разделе [«Ограничения MCP по клиентам и инструментам»](#per-key-mcp).

#### Поведение при ошибках {#failure-behavior}

По умолчанию при недоступности или ошибке удалённого сервиса agentgateway **запрещает доступ**: запрос отклоняется с `500 Internal Server Error`. Это предотвращает неучтённый трафик при сбое сервиса.

Чтобы пропускать запросы при недоступности сервиса, задайте `failureMode: failOpen`:

```yaml
remoteRateLimit:
  host: localhost:8081
  domain: example.com
  failureMode: failOpen
  descriptors:
  - entries:
    - key: organization
      value: 'request.headers["x-organization"]'
    type: requests
```

| Значение | Поведение |
|-------|----------|
| `failClosed` (по умолчанию) | Отклонять запросы с `500` при недоступности сервиса ограничений |
| `failOpen` | Пропускать запросы при недоступности сервиса ограничений |

> [!WARNING]
> Осторожно используйте `failOpen`. Он предотвращает перерывы обслуживания при недоступном сервере, но до восстановления сервера ограничения маршрутов не применяются.

#### Политики соединения с бэкендом {#backend-connection-policies}

Настройте политики подключения в `remoteRateLimit` для защиты и настройки соединения с сервисом: TLS, аутентификацию и тайм-ауты.

По умолчанию agentgateway ждёт ответ сервиса 10 секунд. При истечении вызов завершается ошибкой, а судьбу запроса определяет `failureMode`. Для другого тайм-аута задайте `policies.http.requestTimeout`.

Параметр маршрута `timeout.requestTimeout` не ограничивает ожидание ответа сервера ограничений. Если сервер принимает соединение, но не отвечает, запрос задерживается на всё время ожидания перед применением `failureMode`. Чтобы ограничить задержку, задайте `policies.http.requestTimeout` меньше тайм-аута запроса на маршруте.

```yaml
remoteRateLimit:
  host: ratelimit-service:8081
  domain: my-api
  policies:
    backendAuth:
      key:
        file: /secrets/api-key
    backendTLS:
      root: /certs/ca.pem
      insecure: false
    tcp:
      connectTimeout: 3s
  descriptors:
    - entries:
        - key: service
          value: '"my-service"'
  failureMode: failOpen
```

| Поле | Описание |
|-------|-------------|
| `policies.backendAuth` | Учётные данные сервиса ограничений. Поддерживаются `key` (ключ API в файле или конфигурации), `gcp`, `aws` и `azure`. |
| `policies.backendTLS` | Настройки TLS соединения с сервисом. `root` задаёт сертификат CA, `insecure: true` отключает проверку сертификатов (не рекомендуется для промышленной среды). |
| `policies.tcp.connectTimeout` | Тайм-аут соединения как строка длительности, например `3s`. |
| `policies.http.requestTimeout` | Тайм-аут каждого вызова сервера ограничений как строка длительности, например `"1s"`. Если не задан, используется 10 секунд. Параметр маршрута `timeout.requestTimeout` не ограничивает это ожидание. |

## Ответы при превышении лимита {#limited-responses}

При отклонении запроса по лимиту agentgateway возвращает `429 Too Many Requests`. Ответ также содержит заголовки с применённым лимитом, чтобы клиент мог снизить частоту до отклонения запросов. Локальное ограничение всегда добавляет эти заголовки. Удалённое добавляет их, только если сервер возвращает текущий лимит дескриптора, как эталонный сервер Envoy `ratelimit`.

| Заголовок | Описание |
|--------|-------------|
| `x-ratelimit-limit` | Применённый лимит корзины или дескриптора. Если применимо несколько лимитов, заголовки описывают тот, у которого осталось меньше всего запросов. |
| `x-ratelimit-remaining` | Остаток этого лимита. |
| `x-ratelimit-reset` | Число секунд до сброса лимита. |
| `retry-after` | Только для ответа `429`. Число секунд до повторной попытки клиента. |

При удалённом ограничении `retry-after` показывает наибольшее время ожидания среди дескрипторов с превышенным лимитом. Заголовки `x-ratelimit-*` описывают только дескриптор с наименьшим остатком запросов. Поэтому, если лимит превышен для нескольких дескрипторов, `retry-after` может быть больше `x-ratelimit-reset`.

Локальный лимит возвращает тело `rate limit exceeded`. Удалённый возвращает тело сервера ограничений. У эталонного сервера Envoy `ratelimit` оно пустое.

Для запросов MCP отклонение возвращается в формате, который ожидает клиент MCP.

* При отклонении `tools/call` возвращается результат инструмента с `isError: true` и текстом наподобие `rate limit exceeded (retry after 12s; limit 1, remaining 0)`.
* На другие запросы с JSON-RPC `id`, например `initialize`, возвращается HTTP `200` с ошибкой JSON-RPC с кодом `-32003`.
* На уведомление без `id` возвращается обычный ответ `429`.
* На запрос по устаревшему транспорту SSE (`/sse`) возвращается обычный ответ `429`.

При удалённом ограничении непустое тело сервера заменяет `rate limit exceeded` в результате инструмента и сообщении об ошибке JSON-RPC. Эталонный сервер Envoy `ratelimit` отправляет пустое тело, поэтому текст остаётся `rate limit exceeded`. Другие серверы могут возвращать собственный текст.

См. [«Ошибки вызовов инструментов»]({{< link-hextra path="/documentation/mcp/spec-compatibility/#tool-call-error-results" >}}).

## Условное выполнение {#conditional-execution}

Для разных лимитов в зависимости от запроса используйте `conditional`. Например, для записи можно задать более строгие лимиты, чем для чтения. Подробнее см. [Условные политики]({{< link-hextra path="/documentation/configuration/policies/conditional-policies" >}}).
