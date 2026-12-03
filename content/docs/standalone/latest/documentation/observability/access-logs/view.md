---
title: Просмотр и настройка журналов
weight: 10
description: "Настройте структурированные журналы доступа для каждого запроса с фильтрацией CEL, дополнительными полями и экспортом OTLP."
---

Agentgateway записывает в stdout структурированную строку журнала доступа для каждого обработанного запроса. Эти журналы отделены от [отладочных и системных журналов]({{< link-hextra path="/documentation/operations/debug/#debug-logs" >}}), управляющих служебным выводом самого agentgateway.

## Формат журналов доступа {#access-log-format}

По умолчанию используется структурированный формат key=value, как в следующем примере.

```console
2025-12-12T21:56:02.809082Z	info	request gateway=agentgateway listener=http route=openai endpoint=api.openai.com:443
src.addr=127.0.0.1:60862 http.method=POST http.host=localhost http.path=/openai http.version=HTTP/1.1
http.status=200 protocol=llm gen_ai.operation.name=chat gen_ai.provider.name=openai
gen_ai.request.model=gpt-4o gen_ai.response.model=gpt-4o-2024-08-06
gen_ai.usage.input_tokens=68 gen_ai.usage.output_tokens=298 duration=2488ms
```

Строки журналов LLM содержат поля `gen_ai.*`. Тип маршрута определяет `gen_ai.operation.name`, например `chat` для Chat Completions или `embeddings` для Embeddings.

- Маршруты `detect` записывают операцию по пути запроса, например `ocr` для `/v1/ocr`. Для нераспознанного пути записывается `unknown`.
- Маршруты `passthrough` не записывают `gen_ai.operation.name`.

Все значения см. в разделе [Имена операций]({{< link-hextra path="/documentation/observability/traces/attribute-reference/#operation-names" >}}).

Строки журналов MCP содержат поля `mcp.*`.

Каждая строка журнала также содержит поля `agentgateway.user`, `agentgateway.group` и `agentgateway.session` при наличии значений. Например, строка запроса пользователя, выполнившего вход, заканчивается на `agentgateway.user=alice@example.com`. См. [«Выбор способа идентификации пользователей»]({{< link-hextra path="/documentation/setup/ui/secure-ui/#signed-in-user" >}}) и [«Исключение идентификаторов из экспортируемых журналов»](#identity-in-logs).

Для запросов конфигурации `llm.models` или виртуальной модели `agw.ai.original_model` содержит имя модели от клиента, а `gen_ai.request.model` — модель после маршрутизации, например цель, выбранную виртуальной моделью.

Измените формат на JSON через `config.logging.format`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  logging:
    format: json
```

### Имена полей OpenTelemetry {#preset}

Имена предыдущего примера краткие и удобны для чтения. Для переименования встроенных полей HTTP по [семантическим соглашениям OpenTelemetry](https://opentelemetry.io/docs/specs/semconv/http/http-spans/), например `url.path` вместо `http.path`, задайте `preset: otel` в политике журналов доступа.

Предустановку можно задать через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="UI" %}}
Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).

1. Откройте **Settings** > **Observability**, например [http://localhost:15000/ui/settings/observability](http://localhost:15000/ui/settings/observability).
2. Нажмите карточку **Access logs**.
3. В **Log fields** выберите **OpenTelemetry** в списке **Stdout preset**.

   {{< reuse-image src="img/ui-access-logs-preset.png" srcDark="img/ui-access-logs-preset-dark.png" alt="Панель журналов доступа с выбранной предустановкой stdout OpenTelemetry" >}}

4. Нажмите **Save policy**. Карточка **Access logs** показывает **enabled**.

Веб-интерфейс сохраняет политику в `frontendPolicies.accessLog` конфигурации.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    preset: otel
```
{{% /tab %}}
{{< /tabs >}}

Используйте предустановку при отправке stdout в конвейер, ожидающий имена атрибутов семантических соглашений, чтобы не переименовывать поля далее.

Предустановка переименовывает следующие встроенные поля.

| Поле по умолчанию | Поле с `preset: otel` |
| -- | -- |
| `src.addr` | `client.address`. Значение — IP-адрес клиента без порта. |
| `http.method` | `http.request.method` |
| `http.host` | `server.address` |
| `http.path` | `url.path`. Значение содержит только путь. Строка запроса переносится в отдельное поле `url.query`. |
| `http.version` | `network.protocol.version`. Значение — только версия, например `1.1` вместо `HTTP/1.1`. |
| `http.status` | `http.response.status_code` |

Также добавляется `url.scheme`, а при наличии данных в запросе — `server.port` и `url.query`. Эти поля помещаются в конец строки после `duration`, а не рядом с остальными полями HTTP. С предустановкой предыдущий пример записывается так.

```console
2025-12-12T21:56:02.809082Z	info	request gateway=agentgateway listener=http route=openai endpoint=api.openai.com:443
client.address=127.0.0.1 http.request.method=POST server.address=localhost url.path=/openai
network.protocol.version=1.1 http.response.status_code=200 protocol=llm
gen_ai.operation.name=chat gen_ai.provider.name=openai gen_ai.request.model=gpt-4o
gen_ai.response.model=gpt-4o-2024-08-06 gen_ai.usage.input_tokens=68
gen_ai.usage.output_tokens=298 duration=2488ms url.scheme=http
```

Переименовывается только встроенный набор HTTP. Поля `gen_ai.*` и `mcp.*` уже соответствуют соглашениям. Остальные, например `gateway`, `route` и `duration`, сохраняют имена. [Добавленные вами поля](#add-custom-fields-to-logs) не переименовываются: выбирайте имена соглашений для согласованности всей строки.

> [!NOTE]
> Предустановка меняет только журнал stdout и только для HTTP. У TCP-слушателя нет набора HTTP-полей, поэтому она не действует. Экспорт OTLP уже использует имена соглашений и не меняется. Подробнее см. [Экспорт журналов по OTLP]({{< link-hextra path="/documentation/observability/access-logs/export/" >}}).

## Просмотр журналов доступа в веб-интерфейсе {#view-access-logs-in-the-ui}

Веб-интерфейс agentgateway содержит страницу **Logs** для просмотра журналов доступа прокси.

Для просмотра журналов доступа в веб-интерфейсе:

1. Откройте [веб-интерфейс agentgateway](http://localhost:15000/ui). Это копия на административном интерфейсе, доступная с хоста прокси. Если веб-интерфейс предоставляется шлюзом, используйте его порт.
2. Перейдите в **Logs** и просмотрите журнал предыдущих запросов, записанных agentgateway. Запросы обнаружения моделей отображаются как записи **Model discovery** с путём запроса, например `GET /v1/models`. Используйте фильтры, чтобы сократить число строк, например по модели, провайдеру или пользователю. Фильтрация по пользователю требует настройки аутентификации в agentgateway. Каждый фильтр перечисляет значения из записанного трафика. Чтобы найти значение в длинном списке, нажмите на фильтр и введите часть значения в его поле. В списке останутся совпадения, а пункт **All** останется сверху. Выберите значение для применения фильтра. Сам по себе ввод текста не меняет список записей.

   <!-- TODO: recapture after Playwright antd port (Q14) -->

   {{< reuse-image src="img/agentgateway-ui-logs.png" srcDark="img/agentgateway-ui-logs-dark.png" >}}

3. Необязательно: для подробного журналирования запросов LLM и MCP откройте **Settings** журналов и включите **Include prompts and completions in logs**. Для запросов через agentgateway записываются дополнительные сведения:
   - **Trajectory**: этапы запроса, включая вызовы инструментов, и расход токенов на каждом. Каждый этап — линия: чем она длиннее, тем больше токенов использовано.
   - **Conversation view**: подробности разговора с провайдером LLM, например отправленный промпт и полученный ответ.

4. Выберите запись для просмотра этапов и разговора.

   {{< reuse-image src="img/agentgateway-ui-log-detail.png" srcDark="img/agentgateway-ui-log-detail-dark.png" >}}

## Просмотр журналов запросов LLM через agctl {#cli}

Используйте `agctl standalone logs` для просмотра записанных запросов LLM без веб-интерфейса или клиента базы. Перед началом [установите agctl и подключите к шлюзу]({{< link-hextra path="/documentation/operations/config-resources/#connect" >}}), затем [настройте базу журналов запросов]({{< link-hextra path="/documentation/observability/access-logs/database/" >}}).

Команда читает записи базы, а не вывод процесса шлюза. В базу записываются только запросы LLM. Ошибки запуска, перезагрузки конфигурации и журналы HTTP или MCP смотрите в выводе процесса или контейнера шлюза. Для изменения уровня журналирования используйте `agctl proxy log`.

1. Получите последние запросы. По умолчанию команда показывает 20 последних записей от старых к новым: статус, длительность, провайдер, модель, токены, стоимость и идентификатор запроса.

   ```sh
   agctl standalone logs --limit 10
   ```

   Пример вывода:

   ```text
   TIME                 STATUS  DURATION  PROVIDER  MODEL        TOKENS(IN/OUT)  COST       ID
   2026-10-20 15:58:05  200     2ms       openai    gpt-4o-mini  1/250           $0.000150  01a15ae4-7924-7147-89b4-8dde2ae7404b
   2026-10-20 15:58:05  200     0ms       openai    gpt-4o-mini  1/120           $0.000072  01a15ae4-792f-75d8-a1ec-598d1614d6ad
   2026-10-20 15:58:05  200     0ms       openai    gpt-4o       1/300           $0.003002  01a15ae4-7939-72dd-b477-2f5648b31f3a
   ```

2. Отфильтруйте запросы по времени, HTTP-статусу, провайдеру или запрошенной модели. Первый пример показывает ответы `429` и `500`.

   ```sh
   agctl standalone logs --since 1h --status 429 --status 500
   agctl standalone logs --provider openai --model gpt-4o
   ```

   Для модели ответа провайдера используйте `--response-model`, для запросов записанной трассировки — `--trace-id`. Флаг `--since` принимает длительности, например `5m` и `24h`.

3. Отслеживайте новые запросы по мере завершения. Для остановки нажмите `Ctrl+C`.

   ```sh
   agctl standalone logs -f --model gpt-4o
   ```

4. Просмотрите запрос по идентификатору из списка. По умолчанию подробности выводятся в YAML. Для JSON добавьте `-o json`.

   ```sh
   agctl standalone logs <request-id>
   ```

   Пример вывода (сокращённый):

   ```yaml
   attributes:
     agentgateway.user: alice
     agw.ai.usage.cost.total: 0.003002
     gen_ai.provider.name: openai
     gen_ai.request.model: gpt-4o
     http.path: /v1/chat/completions
     http.status: 200
     # ...
   cost: 0.003002
   durationMs: 0
   hasPayload: false
   httpStatus: 200
   id: 01a15ae4-7939-72dd-b477-2f5648b31f3a
   payload:
     requestPrompt: null
     responseCompletion: null
   usage:
     inputTokens: 1
     outputTokens: 300
     totalTokens: 301
   ```

   Поля `payload` содержат промпт и ответ только при включённой записи содержимого. Для последующих запросов задайте `frontendPolicies.accessLog.database.llm` равным `full`, как описано в разделе [Сохраняемые данные журналов доступа]({{< link-hextra path="/documentation/observability/access-logs/database/#access-log-data-storage" >}}). Включение записи не добавляет содержимое старым записям.

5. Включите пользовательские атрибуты базы в структурированный вывод.

   ```sh
   agctl standalone logs --since 1h --attributes -o json
   ```

   Настройте атрибуты в `frontendPolicies.accessLog.database.add`. Поля, добавленные только в stdout через `accessLog.add`, в этих записях отсутствуют.

Флаг `--limit` принимает до 500 записей. JSON-список содержит массив `logs`, а `logs -f -o json` выводит по одной JSON-записи на строку. Для числа запросов, токенов и стоимости используйте [аналитику CLI]({{< link-hextra path="/documentation/llm/cost-controls/dashboard/#cli" >}}). Все флаги см. в [справочнике `logs`]({{< link-hextra path="/reference/agctl/agctl-standalone-logs/" >}}).

## Фильтрация запросов {#filter-requests}

Используйте выражение [CEL]({{< link-hextra path="/reference/cel/" >}}) для записи части запросов. Запросы, не удовлетворяющие выражению, не записываются. Следующий пример создаёт записи только для кодов ответа от 400.

{{< tabs >}}
{{% tab name="UI" %}}
1. Откройте **Settings** > **Observability** и нажмите карточку **Access logs**.
2. В разделе **Log fields** введите `response.code >= 400` в **Filter**.
3. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    filter: 'response.code >= 400'
```
{{% /tab %}}
{{< /tabs >}}

## Добавление пользовательских полей {#add-custom-fields-to-logs}

Добавляйте поля в каждую строку журнала выражениями CEL, вычисляемыми в контексте запроса и ответа.

Следующий пример добавляет три поля к каждой записи:
- `user_id`: Извлекает значение заголовка запроса `x-user-id`.
- `env`: Добавляет статическую строку `production`.
- `cost`: Преобразует стоимость запроса LLM в строку и записывает её.

{{< tabs >}}
{{% tab name="UI" %}}
1. Откройте **Settings** > **Observability** и нажмите карточку **Access logs**.
2. В разделе **Log fields** добавьте поля в **Add fields**. Для каждого введите имя и выражение CEL, затем нажмите **Add**.
   1. `user_id` со значением `request.headers["x-user-id"]`
   2. `env` со значением `"production"`. Сохраните двойные кавычки: значение является строкой CEL.
   3. `cost` со значением `string(llm.cost)`

   {{< reuse-image src="img/ui-access-logs-add-fields.png" srcDark="img/ui-access-logs-add-fields-dark.png" alt="Панель журналов доступа с добавленными user_id, env и cost" >}}

3. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    add:
      user_id: 'request.headers["x-user-id"]'
      env: '"production"'
      cost: 'string(llm.cost)'
```
{{% /tab %}}
{{< /tabs >}}

Полный список полей см. в [справочнике переменных CEL]({{< link-hextra path="/reference/cel/variables/" >}}).

### Запись сеанса агента {#agent-session}

Agentgateway записывает сеанс агента для каждого запроса в поле `agentgateway.session`, чтобы можно было сопоставлять запросы одного сеанса. Поле получает значение `request.agent.session` и отсутствует у запросов без сеанса.

Agentgateway обнаруживает сеансы по известным заголовкам агентов. Для переопределения используйте `config.standardAttributes.session`. Подробнее см. [Сеансы агентов]({{< link-hextra path="/reference/cel/variables/#agent-sessions" >}}).

### Запись выбранной конечной точки бэкенда {#backend-endpoint}

Используйте `backend.endpoint` для записи определённого адреса назначения бэкенда с прямой адресацией, например статическим именем хоста, включая порт сетевой конечной точки. Это дополняет `backend.name`, определяющее настроенный бэкенд. Бэкенды Service не задают `backend.endpoint`: их конечные точки рабочих нагрузок выбираются отдельно. Значение доступно только после определения цели, поэтому проверяйте его наличие для Service и запросов, отклонённых ранее.

{{< tabs >}}
{{% tab name="UI" %}}
1. Откройте **Settings** > **Observability** и нажмите карточку **Access logs**.
2. В **Add fields** введите имя `backend_endpoint` и значение `has(backend.endpoint) ? backend.endpoint : ""`, затем нажмите **Add**.
3. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    add:
      backend_endpoint: 'has(backend.endpoint) ? backend.endpoint : ""'
```
{{% /tab %}}
{{< /tabs >}}

### Запись результатов защитных правил {#guardrails}

Проверки промптов сохраняют результаты в `guardrails`, включая `allow` для разрешённого содержимого. Добавьте переменную в поле журнала для записи выполненных проверок и результатов.

При отклонении запроса LLM до вызова провайдера журнал всё равно содержит метаданные запроса LLM и `guardrails`. Поля ответа провайдера отсутствуют, поскольку запрос до него не дошёл.

Следующий фильтр включает все запросы с результатами защитных правил, даже если все проверки разрешили содержимое.

{{< tabs >}}
{{% tab name="UI" %}}
1. Откройте **Settings** > **Observability** и нажмите карточку **Access logs**.
2. В разделе **Log fields** введите `guardrails.size() > 0` в **Filter**.
3. В **Add fields** добавьте каждое поле, нажимая **Add** после каждого.
   1. `guardrails` со значением `guardrails`
   2. `guardrail_action` со значением `guardrails[0].action`

   {{< reuse-image src="img/ui-access-logs-guardrails.png" srcDark="img/ui-access-logs-guardrails-dark.png" alt="Панель журналов доступа с фильтром guardrails.size() > 0 и полями guardrails и guardrail_action" >}}

4. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    filter: guardrails.size() > 0
    add:
      guardrails: 'guardrails'
      guardrail_action: 'guardrails[0].action'
```
{{% /tab %}}
{{< /tabs >}}

Поле `frontendPolicies.accessLog.filter` принимает логическое выражение CEL для выбора запросов. В примере `guardrails.size() > 0` подсчитывает результаты и записывает запросы хотя бы с одним результатом. Выражения `frontendPolicies.accessLog.add` отдельно выбирают значения полей журнала.

Для записи только запросов с вмешательством задайте `frontendPolicies.accessLog.filter` равным `guardrails.exists(g, g.action != "allow")`. Макрос `exists` проверяет каждый результат, обозначенный `g`, и возвращает `true`, если хотя бы одно действие отличается от `allow`. `exists` и `size()` — операции CEL над списком, а не свойства результата.

Каждая запись содержит `phase` (`request` или `response`), `guard` (тип проверки, например `regex` или `bedrockGuardrails`), `action` (`allow`, `mask`, `reject`, `audit` или `failOpen`), `guardrailId`, `guardrailVersion`, `actionReason` и `assessments`. Поле `assessments` содержит только метаданные провайдера, поэтому совпавшее с правилом содержимое не записывается.

> [!NOTE]
> Переменная `guardrails` доступна только CEL после завершения запроса, например полям журналов или метрик. Выражения авторизации и преобразования во время запроса её не видят.

### Запись метаданных защитных правил MCP {#mcp-guardrails}

Защитное правило ExtMCP на этапе запроса может вернуть динамические метаданные с `Pass` или изменённым результатом. После завершения запроса CEL журналов доступа читает их из `mcpGuardrails`, в том числе для запросов, возобновляющих сеанс MCP с состоянием. Используйте переменную для записи решений сервера политик вне стандартных полей MCP.

Ключи метаданных зависят от ответа сервера ExtMCP. Следующий пример записывает `decision`, когда сервер возвращает метаданные вроде `{"decision":"allow"}`.

{{< tabs >}}
{{% tab name="UI" %}}
1. Откройте **Settings** > **Observability** и нажмите карточку **Access logs**.
2. В **Add fields** введите имя `mcp_guardrail_decision` и значение `mcpGuardrails != null ? string(mcpGuardrails.decision) : ""`, затем нажмите **Add**.
3. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    add:
      mcp_guardrail_decision: 'mcpGuardrails != null ? string(mcpGuardrails.decision) : ""'
```
{{% /tab %}}
{{< /tabs >}}

## Удаление полей из журналов {#remove-fields-from-logs}

Удаляйте поля из строк журнала доступа. Следующий пример удаляет исходный адрес и HTTP-путь, включённые по умолчанию.

{{< tabs >}}
{{% tab name="UI" %}}
1. Откройте **Settings** > **Observability** и нажмите карточку **Access logs**.
2. В разделе **Log fields** добавьте поля в **Remove fields**.
   1. Введите `src.addr` и нажмите **Add**.
   2. Введите `http.path` и нажмите **Add**.
3. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    remove:
      - src.addr
      - http.path
```
{{% /tab %}}
{{< /tabs >}}

### Исключение идентификаторов из экспортируемых журналов {#identity-in-logs}

Agentgateway добавляет `agentgateway.user`, `agentgateway.group` и `agentgateway.session` к каждой строке журнала доступа, даже если не задано [`config.standardAttributes`]({{< link-hextra path="/documentation/setup/ui/secure-ui/#signed-in-user" >}}). Поля записываются в каждую строку stdout и каждую запись, экспортируемую по OTLP. Те же значения попадают в интервалы трассировки. Если выражение поля не возвращает значение, поле отсутствует. Чтобы не передавать идентификаторы в журналах и трассировках другой системе, удалите нужные поля.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте **Settings** > **Observability** и нажмите **Tracing**.
2. В разделе **Attributes** добавьте `agentgateway.user`, `agentgateway.group` и `agentgateway.session` в **Remove attributes**.
3. Нажмите **Save policy**.

В веб-интерфейсе нет редактора набора полей журнала OTLP. Чтобы удалить поля из записей OTLP, используйте вкладку **Файл конфигурации**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    otlp:
      host: localhost:4317
      fields:
        remove:
          - agentgateway.user
          - agentgateway.group
          - agentgateway.session
  tracing:
    host: localhost:4317
    remove:
      - agentgateway.user
      - agentgateway.group
      - agentgateway.session
```
{{% /tab %}}
{{< /tabs >}}

| Поле | Описание |
|-------|-------------|
| `accessLog.otlp.fields.remove` | Имена полей, удаляемых только из записей OTLP. Строки stdout и база журналов веб-интерфейса сохраняют эти поля. |
| `tracing.remove` | Имена атрибутов, удаляемых из интервалов трассировки. |

> [!WARNING]
> Не удаляйте эти поля через список верхнего уровня `frontendPolicies.accessLog.remove`, если пользуетесь страницей **Logs**. При записи журналов в базу agentgateway копирует поля после применения `remove`. Новые запросы теряют пользователя и группу, поэтому фильтры **Logs** по пользователю и группе и аналитика по пользователям для них перестают работать. Используйте список верхнего уровня `remove`, только если нужно убрать поля из stdout и такие последствия допустимы. Кроме того, список верхнего уровня `remove` не применяется к записям OTLP, когда задано `accessLog.otlp.fields`.
