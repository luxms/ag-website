---
title: Ограничение частоты запросов
weight: 10
description: "Соблюдайте бюджеты и лимиты расходов для ключей, контролируя число запросов и использование токенов."
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

Ограничивайте частоту запросов для соблюдения бюджетов и расходов ключей: контролируйте число запросов и использование токенов маршрута. Лимиты токенов ограничивают потребление по пользователям, ключам API или временным окнам. Вместе с аутентификацией ключом API и наблюдаемостью это обеспечивает управление виртуальными ключами.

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
Исполняемый пример конфигурации на основе маршрутов см. в [`traffic-ratelimiting-local`](https://github.com/agentgateway/agentgateway/tree/v1.7.0/examples/traffic-ratelimiting-local) репозитория agentgateway.

{{% github-yaml url="https://raw.githubusercontent.com/agentgateway/agentgateway/v1.7.0/examples/traffic-ratelimiting-local/config.yaml" %}}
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

Ниже пример конфигурации, разрешающей 5,000 токенов в час и 60 запросов в секунду.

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
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}

> [!NOTE]
> Термин «токены» имеет два значения. В `maxTokens` и `tokensPerFill` это единицы счётчика корзины. Каждая единица разрешает один токен LLM или один запрос HTTP в зависимости от `type`.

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
       image: redis:7-alpine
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
        type: tokens # or 'requests'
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
        type: tokens # or 'requests'
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

Каждое значение дескриптора — [выражение CEL]({{< link-hextra path="/documentation/configuration/traffic-management/transformations" >}}).

Полную рабочую конфигурацию сервиса ограничений Envoy и команды Docker для запуска с Redis см. в [примере `traffic-ratelimiting-global`](https://github.com/agentgateway/agentgateway/tree/v1.7.0/examples/traffic-ratelimiting-global) репозитория agentgateway.

{{% details title="Конфигурация примера traffic-ratelimiting-global" closed="true" %}}
{{% github-yaml url="https://raw.githubusercontent.com/agentgateway/agentgateway/v1.7.0/examples/traffic-ratelimiting-global/config.yaml" %}}

Пример также задаёт лимиты на стороне сервера:

{{% github-yaml url="https://raw.githubusercontent.com/agentgateway/agentgateway/v1.7.0/examples/traffic-ratelimiting-global/ratelimit-config.yaml" %}}
{{% /details %}}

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
| `policies.http.requestTimeout` | Тайм-аут запроса как строка длительности, например `"5s"`. По умолчанию вызовы сервиса ограничений завершаются по тайм-ауту через 10 секунд. |

## Условное выполнение {#conditional-execution}

Для разных лимитов в зависимости от запроса используйте `conditional`. Например, для записи можно задать более строгие лимиты, чем для чтения. Подробнее см. [Условные политики]({{< link-hextra path="/documentation/configuration/policies/conditional-policies" >}}).
